"""Faz 5 (5C): Ağ 1 mimari, ilklendirme ve girdi seti deneyleri (Taipei).
deney_5c_ag2.py'nin Ağ 1 karşılığı.

Çalıştırma: python kod/deney_5c_ag1.py --gorev phi_tumu   (tam: 500 epoch, tohum 42-46)
            python kod/deney_5c_ag1.py --gorev cu --motor numpy
            python kod/deney_5c_ag1.py --hizli   (yalnız kodun çalıştığını dener)
Bayraklar deney_5b_ag1.py'den gelir (içe aktarılırken okunur).

1) Mimari: 1-3 gizli katman x genişlik 8/16/32/64 x ReLU+He / tanh+Xavier
   (24 aday). Rastgele arama: 12 aday (tohum 42) ve iki referans mimari
   (seçilenlerde zaten varsa tekrar edilmez). Girdi: ham A seti.
2) Sıfır ilklendirme (simetri örneği): ReLU 16-16.
3) Girdi seti: 16-16 ağında A (ham) ve B (formülün kendi girdileri), ReLU ve tanh.
Optimizer 5B'den: Adam, η = 0,01, batch 16. Erken durdurma yok (5D). Dış test
katı kullanılmaz; bölmeler 5B ile aynıdır.
Seçim ölçütü: son 50 epoch'un ortalama iç doğrulama kaybı, kat ve tohumlar
üzerinden medyan.

Çıktı: sonuclar/mlp_ag1_5c_{gorev}.csv, mlp_ag1_5c_{gorev}_kayip.csv.gz,
       mlp_ag1_5c_{gorev}_{siralama,egriler,girdi_seti}.png,
       veri/islenmis/kontrol_mlp_ag1_5c_{gorev}.md
       --hizli modunda hepsi /tmp/5c_ag1_hizli altına yazılır.
"""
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

sys.path.insert(0, str(Path(__file__).resolve().parent))
from baseline_ag1 import GOREVLER, VERI, formul_tahmini, gorev_verisi  # noqa: E402
from degerlendirme import TOHUMLAR, ic_dogrulama_ayir, kat_ayir  # noqa: E402
from deney_5b_ag1 import AG, DTYPE, GOREV, HEDEF, HIZLI, KOK, MOTOR  # noqa: E402

EPOCH = 20 if HIZLI else 500
SON = 5 if HIZLI else 50
ETA, BATCH = 1e-2, 16
KOK_CIKTI = Path("/tmp/5c_ag1_hizli") if HIZLI else KOK
AD = f"mlp_ag1_5c_{GOREV}"
SETLER = GOREVLER[GOREV]["setler"]
REFERANSLAR = [(2, 16, "relu"), (2, 32, "relu")]
SIFIR = "sifir relu 16-16"


def veri_bolmeleri(sutunlar):
    """deney_5b_ag1.veri_bolmeleri ile aynı bölme ve ölçekleme, girdi sütunları seçilebilir.
    İkinci dönüş: bölme başına boylar ve gürültü tabanı (gürültüsüz formülün iç
    eğitim etiketlerine karşı ölçekli 1/2 MSE'si)."""
    d = gorev_verisi(pd.read_csv(VERI), GOREV)
    X, y = d[sutunlar].to_numpy(float), d[GOREVLER[GOREV]["hedef"]].to_numpy(float)
    formul = np.asarray(formul_tahmini(d, GOREV), dtype=float)
    if GOREV == "cu":
        y, formul = np.log(y), np.log(formul)
    bolmeler, boylar = [], []
    for tohum in TOHUMLAR[:1] if HIZLI else TOHUMLAR:
        for kat, egitim, _ in kat_ayir(d["fold"]):  # dış test indisi atılır
            ie, iv = ic_dogrulama_ayir(d["saha"], egitim, tohum)
            olcek = StandardScaler().fit(X[ie])
            mu, sd = y[ie].mean(), y[ie].std()
            bolmeler.append((kat, tohum, olcek.transform(X[ie]).T, ((y[ie] - mu) / sd)[None],
                             olcek.transform(X[iv]).T, ((y[iv] - mu) / sd)[None]))
            boylar.append({"egitim": len(ie), "dogrulama": len(iv),
                           "saha": d["saha"].iloc[iv].nunique(),
                           "taban": 0.5 * np.mean((formul[ie] - y[ie]) ** 2) / sd ** 2})
    return bolmeler, pd.DataFrame(boylar)


def adaylar():
    uzay = [(k, g, a) for k in (1, 2, 3) for g in (8, 16, 32, 64) for a in ("relu", "tanh")]
    secim = np.random.default_rng(42).choice(len(uzay), size=12, replace=False)
    secilen = [uzay[i] for i in sorted(secim)]
    return secilen + [r for r in REFERANSLAR if r not in secilen]


def ayar_adi(k, g, a):
    return f"{a} {'-'.join([str(g)] * k)}"


def agirliklar(ag):
    return ag.agirliklari_al()[0] if MOTOR == "torch" else ag.W


def calistir(bolmeler, ayar, girdi_seti, katmanlar, gizli, ilklendirme=None, epoch=EPOCH):
    """Bir ayarı tüm kat ve tohumlarda eğitir: (özet satırı, ham kayıp tablosu)."""
    egriler, ozet = [], []
    for kat, tohum, X, y, Xd, yd in bolmeler:
        ag = AG(katmanlar, gizli=gizli, ilklendirme=ilklendirme, tohum=tohum)
        bas = time.perf_counter()
        g = ag.egit(X, y, Xd, yd, optimizer="adam", eta=ETA, batch=BATCH, epoch=epoch)
        sure = time.perf_counter() - bas
        e, d = np.array(g["egitim"]), np.array(g["dogrulama"])
        egriler.append(pd.DataFrame({"ayar": ayar, "girdi_seti": girdi_seti, "kat": kat,
                                     "tohum": tohum, "epoch": np.arange(1, epoch + 1),
                                     "egitim": e, "dogrulama": d}))
        ozet.append({"egitim_son": e[-SON:].mean(), "dogrulama_son": d[-SON:].mean(),
                     "en_iyi_dogrulama": d.min(), "en_iyi_epoch": d.argmin() + 1,
                     "egitim_satiri": X.shape[1], "sure_s": sure,
                     "maks_agirlik": max(np.abs(W).max() for W in agirliklar(ag))})
    medyan = pd.DataFrame(ozet).median()
    n_par = ag.parametre_sayisi()
    satir = {"ayar": ayar, "girdi_seti": girdi_seti, "gizli_katman": len(katmanlar) - 2,
             "genislik": katmanlar[1], "aktivasyon": gizli,
             "ilklendirme": ilklendirme or ("he" if gizli == "relu" else "xavier"),
             "parametre": n_par, "parametre_orani": n_par / medyan["egitim_satiri"],
             "epoch": epoch, "n_calisma": len(ozet), **medyan.to_dict()}
    print(f"{ayar:18s} {girdi_seti}  parametre {n_par:5d}  eğitim {satir['egitim_son']:.4f}  "
          f"doğrulama {satir['dogrulama_son']:.3f}", flush=True)
    return satir, pd.concat(egriler, ignore_index=True)


def isler():
    """(ayar, girdi seti, katmanlar, aktivasyon, ilklendirme); her ayar + set bir kez."""
    def is_(k, g, a, s="A"):
        return (ayar_adi(k, g, a), s, [len(SETLER[s])] + [g] * k + [1], a, None)
    liste = [is_(*aday) for aday in adaylar()]                                 # bölüm 1
    liste.append((SIFIR, "A", [len(SETLER["A"]), 16, 16, 1], "relu", "sifir"))  # bölüm 2
    for a in ("relu", "tanh"):                                                 # bölüm 3
        liste += [i for i in (is_(2, 16, a, "A"), is_(2, 16, a, "B")) if i not in liste]
    return liste


def egri_ciz(kayip, secim, ad, baslik, taban):
    """Solda eğitim, sağda doğrulama medyan eğrisi. secim: (ayar, girdi seti, etiket, stil)."""
    fig, eksenler = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
    for ayar, girdi, etiket, stil in secim:
        t = kayip[(kayip.ayar == ayar) & (kayip.girdi_seti == girdi)]
        med = t.groupby("epoch")[["egitim", "dogrulama"]].median()
        for eksen, sutun in zip(eksenler, ("egitim", "dogrulama")):
            eksen.plot(med.index, med[sutun], label=etiket, **stil)
    for eksen, isim in zip(eksenler, ("iç eğitim", "iç doğrulama")):
        eksen.set(title=isim, xlabel="epoch", yscale="log")
    eksenler[0].axhline(taban, color="gray", ls=":", label="gürültü tabanı")
    eksenler[0].set_ylabel("kayıp (ölçekli, 1/2 MSE)")
    eksenler[0].legend(fontsize=8)
    fig.suptitle(f"Ağ 1, {GOREV}: {baslik}")
    fig.tight_layout()
    fig.savefig(KOK_CIKTI / "sonuclar" / f"{AD}_{ad}.png", dpi=150)
    plt.close(fig)


def main():
    (KOK_CIKTI / "sonuclar").mkdir(parents=True, exist_ok=True)
    (KOK_CIKTI / "veri" / "islenmis").mkdir(parents=True, exist_ok=True)
    basla = time.perf_counter()
    bolmeler = {}
    for s, sutunlar in SETLER.items():
        bolmeler[s], boylar = veri_bolmeleri(sutunlar)  # boylar iki sette aynı
    b = bolmeler["A"]
    taban = boylar["taban"].median()
    print(f"{GOREV}, motor {MOTOR} ({DTYPE}), {len(b)} bölme, {EPOCH} epoch, "
          f"gürültü tabanı {taban:.4f}")

    satirlar, kayiplar = [], []
    for ayar, s, katmanlar, gizli, ilk in isler():
        satir, t = calistir(bolmeler[s], ayar, s, katmanlar, gizli, ilk)
        satirlar.append(satir)
        kayiplar.append(t)
    ozet = pd.DataFrame(satirlar)
    kayip = pd.concat(kayiplar, ignore_index=True)
    ozet.round(5).to_csv(KOK_CIKTI / "sonuclar" / f"{AD}.csv", index=False)
    kayip.to_csv(KOK_CIKTI / "sonuclar" / f"{AD}_kayip.csv.gz", index=False,
                 float_format="%.5g")

    # sıralama yalnız arama adayları; girdi seti deneyinin ek ağları ve sıfır ilklendirme hariç
    aday_adlari = [ayar_adi(*a) for a in adaylar()]
    arama = ozet[(ozet.girdi_seti == "A") & ozet.ayar.isin(aday_adlari)].sort_values("dogrulama_son")
    renkler = {"relu": "tab:blue", "tanh": "tab:orange"}
    fig, eksen = plt.subplots(figsize=(9, 6))
    eksen.barh(arama.ayar, arama.dogrulama_son, color=arama.aktivasyon.map(renkler))
    eksen.invert_yaxis()
    eksen.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=r, label=a) for a, r in renkler.items()])
    eksen.set(xlabel=f"iç doğrulama kaybı (son {SON} epoch ort., medyan)",
              title=f"Ağ 1, {GOREV}: mimari araması (üstteki en iyi)")
    fig.tight_layout()
    fig.savefig(KOK_CIKTI / "sonuclar" / f"{AD}_siralama.png", dpi=150)
    plt.close(fig)

    secilen = list(arama.ayar[:3]) + [arama.ayar.iloc[-1], SIFIR]
    egri_ciz(kayip, [(a, "A", a, {}) for a in secilen], "egriler",
             "en iyi üç, en kötü ve sıfır ilklendirme", taban)
    egri_ciz(kayip, [(ayar_adi(2, 16, a), s, f"{a} 16-16, {s} seti",
                      {"color": renkler[a], "ls": "-" if s == "A" else "--"})
                     for a in ("relu", "tanh") for s in ("A", "B")],
             "girdi_seti", "girdi seti A (ham) ve B (formül girdileri)", taban)

    aralik = {k: "–".join(str(v) for v in sorted({boylar[k].min(), boylar[k].max()}))
              for k in ("egitim", "dogrulama", "saha")}
    sure = time.perf_counter() - basla
    (KOK_CIKTI / "veri" / "islenmis" / f"kontrol_{AD}.md").write_text(f"""# Kontrol notu: Ağ 1 MLP, 5C mimari, ilklendirme ve girdi seti ({GOREV})

Betik: `kod/deney_5c_ag1.py --gorev {GOREV} --motor {MOTOR}{' --hizli' if HIZLI else ''}`. Adam, η = {ETA}, batch {BATCH}, {EPOCH} epoch; erken durdurma, dropout, L2 ve kırpma yok.
Rastgele arama: 24 adaydan 12'si (tohum 42) ve iki referans mimari (seçilenlerde varsa tekrar edilmedi), toplam {len(aday_adlari)} aday; ayrıca sıfır ilklendirme.
Girdi seti deneyi: 16-16 ağı, ReLU ve tanh. A: {', '.join(SETLER['A'])}. B: {', '.join(SETLER['B'])}.
Tohumlar {sorted({x[1] for x in b})}, 5 dış kat, saha bazlı iç doğrulama (bölmeler 5B ile aynı). Dış test katı kullanılmadı.
Girdiler ve hedef {HEDEF} iç eğitim satırlarından ölçeklendi; kayıplar ölçekli birimdedir (1/2 MSE).
Ölçüt: son {SON} epoch'un ortalama iç doğrulama kaybı, kat ve tohumlar üzerinden medyan.
`parametre_orani` = parametre sayısı / iç eğitim satırı (medyan).

Ağ 1'in φ ve cu etiketleri ölçüm değil, korelasyonla üretilmiş zayıf etiketlerdir; sonuçlar formülün yeniden öğrenilmesini gösterir.
B seti formülün kendi girdileridir; A seti ham ölçümlerdir; B sonucu üst sınır referansıdır, gerçek bir tahmin başarısı değildir.
İç doğrulama küçük ve gürültülüdür (1-5 saha).
Eğitim kaybı gürültü tabanının (≈0,038 φ, ≈0,017 ln cu) altına inerse ağ etiket gürültüsünü ezberliyor demektir.
Bu görevde ölçülen taban: {taban:.4f} (bölmelerde {boylar['taban'].min():.4f}–{boylar['taban'].max():.4f}); gürültüsüz formülün iç eğitim etiketlerine karşı ölçekli kaybı, medyan. Taban etiketin std'sine bağlıdır, bu yüzden görevden göreve değişir; yorumda bu değer kullanılmalı.
Bölme başına ölçülen: iç eğitim {aralik['egitim']} satır, iç doğrulama {aralik['dogrulama']} satır ve {aralik['saha']} saha.

NumPy/PyTorch tutarlılık kontrolü 5B'de yapıldı, burada tekrarlanmadı.
Motor: {MOTOR}, {DTYPE}.
Ortam: Python {platform.python_version()}, numpy {np.__version__}, pandas {pd.__version__}, \
scikit-learn {sklearn.__version__}, matplotlib {matplotlib.__version__}, torch {torch.__version__}, {platform.platform()}.
Toplam süre: {sure:.0f} s.
""", encoding="utf-8")
    print(f"\nBitti: {KOK_CIKTI}  ({sure:.0f} s)")


if __name__ == "__main__":
    main()
