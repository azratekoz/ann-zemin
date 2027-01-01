"""Faz 5 (5D): Ağ 2 düzenlileştirme deneyleri, tanh 8-8 ve tanh 32-32.

Çalıştırma: python kod/deney_5d_ag2.py          (tam: 500 epoch, tohum 42-46)
            python kod/deney_5d_ag2.py --hizli  (yalnız kodun çalıştığını dener)

Her ayarda yalnız bir düzenlileştirme açılır (Adam, η = 0,01, batch 16):
yok, erken durdurma (sabır 20 / 50), L2 (1e-4, 1e-3, 1e-2), dropout (0,2 / 0,5),
φ girdisine Gauss gürültüsü (std 1,5°), 5 ilklendirmenin topluluğu.
Dış test katı kullanılmaz; bölmeler 5B ve 5C ile aynıdır.

Ölçütler (kat ve tohumlar üzerinden medyan):
  dogrulama          erken durdurmada geri yüklenen ağırlıkların kaybı, diğerlerinde
                     son 50 epoch ortalaması
  model_dogrulama    eğitim sonunda eldeki ağırlıkların kaybı (topluluk bununla kıyaslanır)
  gurultulu_dogrulama  aynı ağırlıklar, doğrulama φ'sine 1,5° gürültü (sağlamlık)
DİKKAT: erken durdurma, durma anını bu doğrulama kümesinden seçtiği için kendi
doğrulama kaybı iyimserdir.

Çıktı: sonuclar/mlp_ag2_5d.csv, mlp_ag2_5d_kayip.csv.gz, mlp_ag2_5d_*.png,
       veri/islenmis/kontrol_mlp_ag2_5d.md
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

sys.path.insert(0, str(Path(__file__).resolve().parent))
from degerlendirme import TOHUMLAR, ic_dogrulama_ayir, kat_ayir  # noqa: E402
from deney_5b_ag2 import HIZLI, KOK, veri_bolmeleri  # noqa: E402
from mlp_numpy import MLP  # noqa: E402

EPOCH = 20 if HIZLI else 500
SON = 5 if HIZLI else 50
ETA, BATCH, PHI_STD = 1e-2, 16, 1.5
KOK_CIKTI = Path("/tmp/5d_hizli") if HIZLI else KOK
MIMARILER = {"tanh 8-8": [5, 8, 8, 1], "tanh 32-32": [5, 32, 32, 1]}
AYARLAR = {  # ad -> (MLP ayarı, egit ayarı)
    "yok": ({}, {}),
    "erken durdurma s=20": ({}, {"sabir": 20}),
    "erken durdurma s=50": ({}, {"sabir": 50}),
    "L2 1e-4": ({"l2": 1e-4}, {}),
    "L2 1e-3": ({"l2": 1e-3}, {}),
    "L2 1e-2": ({"l2": 1e-2}, {}),
    "dropout 0.2": ({"dropout": 0.2}, {}),
    "dropout 0.5": ({"dropout": 0.5}, {}),
    "phi gurultusu": ({}, {"gurultu": True}),
}


def phi_stdleri():
    """(kat, tohum) -> iç eğitimde φ standart sapması (1,5°'yi ölçeklemek için)."""
    df = pd.read_csv(KOK / "veri" / "islenmis" / "asama2_sig_temel.csv")
    phi = df["phi_deg"].to_numpy(float)
    return {(kat, t): phi[ic_dogrulama_ayir(df["kaynak_yayin"], egitim, t)[0]].std()
            for t in TOHUMLAR for kat, egitim, _ in kat_ayir(df["fold"])}


def gurultulu_kayip(ag, Xd, yd, std):
    """φ'ye (ilk girdi) gürültü eklenmiş doğrulama kaybı, 50 çekilişin ortalaması."""
    rng = np.random.default_rng(0)
    kayiplar = []
    for _ in range(50):
        X = Xd.copy()
        X[0] += rng.standard_normal(X.shape[1]) * std
        kayiplar.append(ag.veri_kaybi(ag.tahmin(X), yd))
    return float(np.mean(kayiplar))


def calistir(bolmeler, stdler, mimari, ayar):
    mlp_ayar, egit_ayar = AYARLAR[ayar]
    egit_ayar = dict(egit_ayar)
    gurultu = egit_ayar.pop("gurultu", False)
    egriler, ozet = [], []
    for kat, tohum, X, y, Xd, yd in bolmeler:
        std = PHI_STD / stdler[(kat, tohum)]
        if gurultu:
            egit_ayar["girdi_gurultu"] = np.array([[std], [0], [0], [0], [0]])
        ag = MLP(MIMARILER[mimari], gizli="tanh", tohum=tohum, **mlp_ayar)
        g = ag.egit(X, y, Xd, yd, optimizer="adam", eta=ETA, batch=BATCH,
                    epoch=EPOCH, **egit_ayar)
        e, d = np.array(g["egitim"]), np.array(g["dogrulama"])
        egriler.append(pd.DataFrame({"mimari": mimari, "ayar": ayar, "kat": kat,
                                     "tohum": tohum, "epoch": np.arange(1, len(e) + 1),
                                     "egitim": e, "dogrulama": d}))
        son = ag.veri_kaybi(ag.tahmin(Xd), yd)
        durdu = "sabir" in egit_ayar
        ozet.append({"egitim": ag.veri_kaybi(ag.tahmin(X), y),
                     "dogrulama": son if durdu else d[-SON:].mean(),
                     "model_dogrulama": son,
                     "gurultulu_dogrulama": gurultulu_kayip(ag, Xd, yd, std),
                     "kullanilan_epoch": g["en_iyi_epoch"] + 1 if durdu else len(e)})
    return ozet, pd.concat(egriler, ignore_index=True)


def topluluk(bolmeler, stdler, mimari):
    """Her bölmede 5 ilklendirme (42-46) eğitilir, tahminlerin ortalaması alınır."""
    ozet = []
    for kat, tohum, X, y, Xd, yd in bolmeler:
        aglar = []
        for ilk in TOHUMLAR[:2] if HIZLI else TOHUMLAR:
            ag = MLP(MIMARILER[mimari], gizli="tanh", tohum=ilk)
            ag.egit(X, y, optimizer="adam", eta=ETA, batch=BATCH, epoch=EPOCH)
            aglar.append(ag)

        def ort(Xg):
            return np.mean([a.tahmin(Xg) for a in aglar], axis=0)

        rng = np.random.default_rng(0)
        std = PHI_STD / stdler[(kat, tohum)]
        gurultulu = []
        for _ in range(50):
            Xg = Xd.copy()
            Xg[0] += rng.standard_normal(Xg.shape[1]) * std
            gurultulu.append(aglar[0].veri_kaybi(ort(Xg), yd))
        kayip = aglar[0].veri_kaybi(ort(Xd), yd)
        ozet.append({"egitim": aglar[0].veri_kaybi(ort(X), y), "dogrulama": kayip,
                     "model_dogrulama": kayip, "gurultulu_dogrulama": np.mean(gurultulu),
                     "kullanilan_epoch": EPOCH})
    return ozet


def main():
    (KOK_CIKTI / "sonuclar").mkdir(parents=True, exist_ok=True)
    (KOK_CIKTI / "veri" / "islenmis").mkdir(parents=True, exist_ok=True)
    basla = time.perf_counter()
    b, stdler = veri_bolmeleri(), phi_stdleri()
    satirlar, kayiplar = [], []

    def ekle(mimari, ayar, ozet):
        m = pd.DataFrame(ozet).median()
        satirlar.append({"mimari": mimari, "ayar": ayar, "n_calisma": len(ozet), **m.to_dict()})
        print(f"{mimari:11s} {ayar:20s} eğitim {m.egitim:.4f}  doğrulama {m.dogrulama:.3f}  "
              f"gürültülü {m.gurultulu_dogrulama:.3f}", flush=True)

    for mimari in MIMARILER:
        for ayar in AYARLAR:
            ozet, egri = calistir(b, stdler, mimari, ayar)
            ekle(mimari, ayar, ozet)
            kayiplar.append(egri)
        ekle(mimari, "topluluk (5)", topluluk(b, stdler, mimari))

    ozet = pd.DataFrame(satirlar)
    kayip = pd.concat(kayiplar, ignore_index=True)
    ozet.round(5).to_csv(KOK_CIKTI / "sonuclar" / "mlp_ag2_5d.csv", index=False)
    kayip.to_csv(KOK_CIKTI / "sonuclar" / "mlp_ag2_5d_kayip.csv.gz", index=False,
                 float_format="%.5g")

    fig, eksenler = plt.subplots(1, 2, figsize=(12, 5), sharey=True, sharex=True)
    for eksen, mimari in zip(eksenler, MIMARILER):
        t = ozet[ozet.mimari == mimari]
        y = np.arange(len(t))
        eksen.barh(y - 0.2, t.model_dogrulama, 0.4, label="doğrulama")
        eksen.barh(y + 0.2, t.gurultulu_dogrulama, 0.4, label="φ gürültülü doğrulama")
        eksen.set_yticks(y, t.ayar)
        eksen.set(title=mimari, xlabel="kayıp (eğitim sonundaki model)")
    eksenler[0].invert_yaxis()
    eksenler[0].legend()
    fig.tight_layout()
    fig.savefig(KOK_CIKTI / "sonuclar" / "mlp_ag2_5d_ozet.png", dpi=150)
    plt.close(fig)

    fig, eksenler = plt.subplots(1, 2, figsize=(12, 4), sharey=True)
    for eksen, mimari in zip(eksenler, MIMARILER):
        for ayar in ("yok", "L2 1e-2", "dropout 0.2", "phi gurultusu"):
            t = kayip[(kayip.mimari == mimari) & (kayip.ayar == ayar)]
            med = t.groupby("epoch")["dogrulama"].median()
            eksen.plot(med.index, med, label=ayar)
        eksen.set(title=f"{mimari}: iç doğrulama", xlabel="epoch", yscale="log")
    eksenler[0].legend()
    fig.tight_layout()
    fig.savefig(KOK_CIKTI / "sonuclar" / "mlp_ag2_5d_egriler.png", dpi=150)
    plt.close(fig)

    (KOK_CIKTI / "veri" / "islenmis" / "kontrol_mlp_ag2_5d.md").write_text(f"""# Kontrol notu: Ağ 2 MLP, 5D düzenlileştirme

Betik: `kod/deney_5d_ag2.py`. tanh 8-8 ve tanh 32-32, Adam, η = {ETA}, batch {BATCH}, en çok {EPOCH} epoch.
Her ayarda tek düzenlileştirme. φ gürültüsü: Gauss, std {PHI_STD}°. Tohumlar {sorted({x[1] for x in b})},
5 dış kat, yayın bazlı iç doğrulama. Dış test katı kullanılmadı. Değerler medyandır.
Erken durdurmanın doğrulama kaybı, durma anı aynı kümeden seçildiği için iyimserdir.
Batch normalization kullanılmadı (sığ ağ, küçük batch).

Ortam: Python {platform.python_version()}, numpy {np.__version__}, pandas {pd.__version__}, \
scikit-learn {sklearn.__version__}, matplotlib {matplotlib.__version__}, {platform.platform()}.
Toplam süre: {time.perf_counter() - basla:.0f} s.
""", encoding="utf-8")
    print(f"\nBitti: {KOK_CIKTI}  ({time.perf_counter() - basla:.0f} s)")


if __name__ == "__main__":
    main()
