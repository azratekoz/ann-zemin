"""Faz 5 (5B): Ağ 1 optimizasyon deneyleri (Taipei). deney_5b_ag2.py'nin Ağ 1 karşılığı.

Çalıştırma: python kod/deney_5b_ag1.py --gorev phi_tumu   (tam: 500 epoch, tohum 42-46)
            python kod/deney_5b_ag1.py --gorev cu --motor numpy
            python kod/deney_5b_ag1.py --hizli   (yalnız kodun çalıştığını dener)
Görevler baseline_ag1.py ile aynı: phi_tumu, phi_aralik_ici, cu. Girdi: ham A seti.

Ağ 5-16-16-1, ReLU, He. Her deneyde yalnız ilgili ayar değişir; başlangıç
ağırlığı, veri ve satır sırası aynı tohumla aynıdır. Dış test katı HİÇ
kullanılmaz: her dış eğitim katı saha bazlı iç eğitim / iç doğrulama olarak
ayrılır. Erken durdurma yoktur (eğriler aynı uzunlukta karşılaştırılsın).
Girdiler ve hedef (φ veya ln(cu)) iç eğitim satırlarının ortalama/std'siyle
ölçeklenir; kayıplar bu ölçekli birimdedir (1/2 MSE).

Deneylerden önce NumPy ve PyTorch ağları gerçek veride karşılaştırılır; fark
büyükse betik durur. 10 katmanlı gradyan gösterimi Ağ 2'de yapıldı, burada yok.

Çıktı: sonuclar/mlp_ag1_5b_{gorev}.csv            ayar başına özet
       sonuclar/mlp_ag1_5b_{gorev}_kayip.csv.gz   kat, tohum, epoch kayıpları
       sonuclar/mlp_ag1_5b_{gorev}_*.png          grafikler
       veri/islenmis/kontrol_mlp_ag1_5b_{gorev}.md  ortam ve ayarlar
       --hizli modunda hepsi /tmp/5b_ag1_hizli altına yazılır.
"""
import argparse
import platform
import sys
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import sklearn
import torch
from sklearn.preprocessing import StandardScaler

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from baseline_ag1 import GOREVLER, SET_A, VERI, gorev_verisi  # noqa: E402
from degerlendirme import TOHUMLAR, ic_dogrulama_ayir, kat_ayir  # noqa: E402
from mlp_numpy import MLP  # noqa: E402
from mlp_torch import TorchMLP  # noqa: E402

p = argparse.ArgumentParser(description="Ağ 1 optimizasyon deneyleri (5B)")
p.add_argument("--gorev", choices=list(GOREVLER), default="phi_tumu")
p.add_argument("--motor", choices=("torch", "numpy"), default="torch")
p.add_argument("--hizli", action="store_true", help="kısa deneme, çıktı /tmp altına")
SECIM = p.parse_args()

GOREV, MOTOR, HIZLI = SECIM.gorev, SECIM.motor, SECIM.hizli
AG = {"torch": TorchMLP, "numpy": MLP}[MOTOR]
DTYPE = {"torch": "float32", "numpy": "float64"}[MOTOR]
HEDEF = "ln(cu)" if GOREV == "cu" else "φ"
MIMARI = [len(SET_A), 16, 16, 1]
EPOCH = 20 if HIZLI else 500
ARALIK_EPOCH = 20 if HIZLI else 100
ETA_MIN, ETA_MAX = 1e-5, 10.0
SIGRAMA = 1.5  # bir epoch'ta eğitim kaybı bu kattan fazla artarsa "sıçrama"
OPTIMIZERLAR = ("gd", "sgd", "momentum", "adam")
TUTARLILIK_SINIRI = 1e-5
KOK_CIKTI = Path("/tmp/5b_ag1_hizli") if HIZLI else KOK
AD = f"mlp_ag1_5b_{GOREV}"


def veri_bolmeleri():
    """(kat, tohum, X_eg, y_eg, X_dog, y_dog) listesi, ağ biçiminde (özellik, m);
    ikinci dönüş: bölme başına iç eğitim/doğrulama satırı ve doğrulama sahası sayısı."""
    d = gorev_verisi(pd.read_csv(VERI), GOREV)
    X, y = d[SET_A].to_numpy(float), d[GOREVLER[GOREV]["hedef"]].to_numpy(float)
    if GOREV == "cu":
        y = np.log(y)
    bolmeler, boylar = [], []
    for tohum in TOHUMLAR[:1] if HIZLI else TOHUMLAR:
        for kat, egitim, _ in kat_ayir(d["fold"]):  # dış test indisi atılır
            ie, iv = ic_dogrulama_ayir(d["saha"], egitim, tohum)
            olcek = StandardScaler().fit(X[ie])
            mu, sd = y[ie].mean(), y[ie].std()
            bolmeler.append((kat, tohum, olcek.transform(X[ie]).T, ((y[ie] - mu) / sd)[None],
                             olcek.transform(X[iv]).T, ((y[iv] - mu) / sd)[None]))
            boylar.append({"egitim": len(ie), "dogrulama": len(iv),
                           "saha": d["saha"].iloc[iv].nunique()})
    return bolmeler, pd.DataFrame(boylar)


def tutarlilik(bolme):
    """Aynı başlangıçtan NumPy ve PyTorch (float64): epoch başına en büyük kayıp farkı."""
    _, tohum, X, y, _, _ = bolme
    n = MLP(MIMARI, tohum=tohum)
    t = TorchMLP(MIMARI, tohum=tohum, dtype="float64")
    t.agirlik_ver(n.W, n.b)
    ayar = dict(optimizer="adam", eta=0.01, epoch=10, karistir=False)
    fark = np.abs(np.array(n.egit(X, y, **ayar)["egitim"]) - t.egit(X, y, **ayar)["egitim"]).max()
    if not fark <= TUTARLILIK_SINIRI:  # NaN da durdurur
        raise SystemExit(f"DUR: NumPy/PyTorch kayıp farkı {fark:.3g} > {TUTARLILIK_SINIRI:g}")
    return fark


def calistir(bolmeler, deney, ayar, optimizer, eta, batch=16, takvim=None, epoch=EPOCH):
    """Bir ayarı tüm kat ve tohumlarda eğitir: (özet satırı, ham kayıp tablosu)."""
    egriler, ozet = [], []
    for kat, tohum, X, y, Xd, yd in bolmeler:
        ag = AG(MIMARI, tohum=tohum)
        bas = time.perf_counter()
        with np.errstate(over="ignore", invalid="ignore"):  # büyük η'da ıraksama
            g = ag.egit(X, y, Xd, yd, optimizer=optimizer, eta=eta, batch=batch,
                        epoch=epoch, takvim=takvim)
        sure = time.perf_counter() - bas
        e = np.nan_to_num(np.array(g["egitim"]), nan=np.inf)
        d = np.nan_to_num(np.array(g["dogrulama"]), nan=np.inf)
        normlar = np.array(g["grad_norm"])
        egriler.append(pd.DataFrame({
            "deney": deney, "ayar": ayar, "kat": kat, "tohum": tohum,
            "epoch": np.arange(1, epoch + 1), "eta": g["eta"],
            "egitim": e, "dogrulama": d}))
        ozet.append({"son_egitim": e[-1], "son_dogrulama": d[-1],
                     "en_iyi_dogrulama": d.min(), "en_iyi_epoch": d.argmin() + 1,
                     "sicrama_sayisi": int(np.sum(e[1:] / SIGRAMA > e[:-1])),
                     "grad_norm_maks": normlar.max(), "sure_s": sure})
    m = pd.DataFrame(ozet)
    # medyan: tek bir ıraksayan çalıştırma ortalamayı anlamsızlaştırmasın
    satir = {"deney": deney, "ayar": ayar, "optimizer": optimizer, "eta": eta,
             "batch": batch or "tam", "epoch": epoch, "n_calisma": len(m),
             **{k: m[k].median() for k in m.columns},
             "iraksayan": int((~np.isfinite(m["son_egitim"])).sum())}
    print(f"{deney:12s} {ayar:22s} doğrulama(en iyi) {satir['en_iyi_dogrulama']:.3f}", flush=True)
    return satir, pd.concat(egriler, ignore_index=True)


def ciz(kayip, deney, ayarlar, ad, baslik):
    """Solda eğitim, sağda doğrulama: kat ve tohumlar üzerinden medyan eğri."""
    fig, eksenler = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
    for ayar in ayarlar:
        t = kayip[(kayip.deney == deney) & (kayip.ayar == ayar)]
        med = t.groupby("epoch")[["egitim", "dogrulama"]].median()
        for eksen, sutun in zip(eksenler, ("egitim", "dogrulama")):
            eksen.plot(med.index, med[sutun], label=ayar)
    for eksen, isim in zip(eksenler, ("iç eğitim", "iç doğrulama")):
        eksen.set(title=isim, xlabel="epoch", yscale="log")
    eksenler[0].set_ylabel("kayıp (ölçekli, 1/2 MSE)")
    eksenler[0].legend()
    fig.suptitle(f"Ağ 1, {GOREV}: {baslik}")
    fig.tight_layout()
    fig.savefig(KOK_CIKTI / "sonuclar" / f"{AD}_{ad}.png", dpi=150)
    plt.close(fig)


def main():
    (KOK_CIKTI / "sonuclar").mkdir(parents=True, exist_ok=True)
    (KOK_CIKTI / "veri" / "islenmis").mkdir(parents=True, exist_ok=True)
    basla = time.perf_counter()
    b, boylar = veri_bolmeleri()
    print(f"{GOREV}, motor {MOTOR} ({DTYPE}), {len(b)} bölme, {EPOCH} epoch")
    fark = tutarlilik(b[0])
    print(f"NumPy/PyTorch tutarlılık: en büyük kayıp farkı {fark:.2e}")
    satirlar, kayiplar = [], []

    def ekle(*a, **k):
        s, t = calistir(b, *a, **k)
        satirlar.append(s)
        kayiplar.append(t)

    # 1) dört optimizer, dört öğrenme oranı
    for opt in OPTIMIZERLAR:
        for eta in (1e-4, 1e-3, 1e-2, 1e-1):
            ekle("optimizer", f"{opt} eta={eta:g}", opt, eta,
                 batch=None if opt == "gd" else 16)
    # 2) aralık testi: η her epoch'ta üstel artar
    artan = lambda e, eta: ETA_MIN * (ETA_MAX / ETA_MIN) ** (e / (ARALIK_EPOCH - 1))  # noqa: E731
    for opt in OPTIMIZERLAR:
        ekle("aralik", opt, opt, ETA_MIN, batch=None if opt == "gd" else 16,
             takvim=artan, epoch=ARALIK_EPOCH)
    # 3) takvim (Adam, başlangıç η = 1e-2 ki takvimin etkisi görülsün)
    takvimler = {"sabit": None,
                 "adim (her 1/3'te /10)": lambda e, eta: eta * 0.1 ** (e // (EPOCH // 3 + 1)),
                 "cosine": lambda e, eta: 0.5 * eta * (1 + np.cos(np.pi * e / EPOCH))}
    for ad, f in takvimler.items():
        ekle("takvim", ad, "adam", 1e-2, takvim=f)
    # 4) batch boyu (Adam, 1e-3)
    for batch in (8, 16, 32, None):
        ekle("batch", f"batch={batch or 'tam'}", "adam", 1e-3, batch=batch)

    ozet = pd.DataFrame(satirlar)
    kayip = pd.concat(kayiplar, ignore_index=True)
    ozet.round(5).to_csv(KOK_CIKTI / "sonuclar" / f"{AD}.csv", index=False)
    kayip.to_csv(KOK_CIKTI / "sonuclar" / f"{AD}_kayip.csv.gz", index=False,
                 float_format="%.5g")

    # grafikler: her optimizer kendi en iyi η'sıyla
    opt_ozet = ozet[ozet.deney == "optimizer"]
    en_iyi = opt_ozet.loc[opt_ozet.groupby("optimizer")["en_iyi_dogrulama"].idxmin()]
    ciz(kayip, "optimizer", en_iyi["ayar"], "optimizer", "optimizer karşılaştırması (her biri en iyi η)")
    ciz(kayip, "optimizer", [f"{o} eta=0.001" for o in OPTIMIZERLAR], "optimizer_ayni_eta", "aynı η = 1e-3")
    ciz(kayip, "takvim", list(takvimler), "takvim", "öğrenme oranı takvimi (Adam)")
    ciz(kayip, "batch", ozet[ozet.deney == "batch"]["ayar"], "batch", "batch boyu (Adam, η = 1e-3)")

    fig, eksen = plt.subplots(figsize=(7, 4))
    for opt in OPTIMIZERLAR:
        t = kayip[(kayip.deney == "aralik") & (kayip.ayar == opt)]
        med = t.groupby("eta")["egitim"].median()
        eksen.plot(med.index, med.replace(np.inf, np.nan), label=opt)
    eksen.set(xscale="log", yscale="log", xlabel="öğrenme oranı", ylabel="eğitim kaybı",
              title=f"Ağ 1, {GOREV}: aralık testi", ylim=(5e-3, 10))
    eksen.legend()
    fig.tight_layout()
    fig.savefig(KOK_CIKTI / "sonuclar" / f"{AD}_aralik.png", dpi=150)
    plt.close(fig)

    aralik = {k: "–".join(str(v) for v in sorted({boylar[k].min(), boylar[k].max()})) for k in boylar}
    sure = time.perf_counter() - basla
    (KOK_CIKTI / "veri" / "islenmis" / f"kontrol_{AD}.md").write_text(f"""# Kontrol notu: Ağ 1 MLP, 5B optimizasyon ({GOREV})

Betik: `kod/deney_5b_ag1.py --gorev {GOREV} --motor {MOTOR}{' --hizli' if HIZLI else ''}`. Ağ {MIMARI}, ReLU, He. Tohumlar {sorted({x[1] for x in b})}, 5 dış kat,
her dış eğitim katından saha bazlı yaklaşık %20 iç doğrulama. Dış test katı kullanılmadı.
Girdiler (A seti: {', '.join(SET_A)}) ve hedef {HEDEF} iç eğitim satırlarından ölçeklendi; kayıplar ölçekli birimdedir.
Özet değerler kat ve tohumlar üzerinden medyandır. Epoch: {EPOCH}. Gradyan kırpma uygulanmadı.
10 katmanlı sigmoid/ReLU gradyan gösterimi Ağ 2'de yapıldı (`kontrol_mlp_ag2_5b.md`), burada tekrarlanmadı.

Ağ 1'in φ ve cu etiketleri ölçüm değil, korelasyonla üretilmiş zayıf etiketlerdir; sonuçlar formülün yeniden öğrenilmesini gösterir.
Ağ 1 ve Ağ 2 kayıpları farklı ölçekli/farklı görevlerdir, karşılaştırılamaz.
İç doğrulama yaklaşık 2 sahadan oluşur; doğrulama kaybı gürültülüdür.
Bölme başına ölçülen: iç eğitim {aralik['egitim']} satır, iç doğrulama {aralik['dogrulama']} satır ve {aralik['saha']} saha (medyan {boylar['saha'].median():g}).

NumPy/PyTorch tutarlılığı (gerçek veri, kat {b[0][0]}, tohum {b[0][1]}, aynı başlangıç ağırlığı, float64, Adam η = 0,01, tam batch, 10 epoch):
epoch başına eğitim kaybında en büyük fark {fark:.2e} (sınır {TUTARLILIK_SINIRI:g}).

Motor: {MOTOR}, {DTYPE}.
Ortam: Python {platform.python_version()}, numpy {np.__version__}, pandas {pd.__version__}, \
scikit-learn {sklearn.__version__}, matplotlib {matplotlib.__version__}, torch {torch.__version__}, {platform.platform()}.
Toplam süre: {sure:.0f} s.
""", encoding="utf-8")
    print(f"\nBitti: {KOK_CIKTI}  ({sure:.0f} s)")


if __name__ == "__main__":
    main()
