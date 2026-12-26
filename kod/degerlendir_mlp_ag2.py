"""Faz 5: Ağ 2 MLP'nin dış test katlarındaki sonucu, baseline'larla yan yana.

Çalıştırma: python kod/degerlendir_mlp_ag2.py          (tam)
            python kod/degerlendir_mlp_ag2.py --hizli  (yalnız kodun çalıştığını dener)

Ayarlar koşudan ÖNCE kilitlendi (5B-5D): Adam, η = 0,01, batch 16, erken
durdurma sabır 50, tanh + Xavier, başka düzenlileştirme yok.
Ana sonuç "mlp": her (dış kat, tohum) için ağ iç eğitimde eğitilir; her dış
katta mimari (8-8 veya 32-32) yalnız o katın iç doğrulama kaybına (tohumlar
üzerinden medyan) bakılarak seçilir. Test katı yalnız tahmin için kullanılır.
Ek satır "mlp_tanh_8_8": her katta sabit 8-8.
Not: MLP dış eğitimin yaklaşık %80'iyle eğitilir (%20 erken durdurma için
ayrılır), baseline'lar tamamıyla.
Baseline'lar aynı ortamda yeniden hesaplanır (baseline_ag2.csv değiştirilmez).

İkinci tur (--donusum): ilk tur görüldükten SONRA, sonuçtan bağımsız raporlanmak
üzere önceden sabitlenen tek deneme. Girdiler [phi, gama, ln B, D/B, L/B];
başka hiçbir ayar değişmez. Aynı girdilerle Ridge, RF ve GB de koşulur
(karşılaştırma adil olsun), satır adları "_don" ile biter. Dosya adlarına
"_tur2" eklenir.
Çalıştırma: python kod/degerlendir_mlp_ag2.py --donusum

Çıktı: sonuclar/mlp_ag2.csv, mlp_ag2_kat.csv, mlp_ag2_tahmin.csv,
       mlp_ag2_dagilim.png, veri/islenmis/kontrol_mlp_ag2.md
"""
import platform
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import sklearn
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent))
from baseline_ag2 import GIRDILER, MODELLER  # noqa: E402
from degerlendirme import (TOHUMLAR, capraz_tahmin, ic_dogrulama_ayir,  # noqa: E402
                           kat_ayir, kaydet, metrikler, sonuc_satirlari)
from formuller import FORMULLER  # noqa: E402
from mlp_numpy import MLP  # noqa: E402

KOK = Path(__file__).resolve().parent.parent
HIZLI = "--hizli" in sys.argv
KOK_CIKTI = Path("/tmp/mlp_hizli") if HIZLI else KOK
DONUSUM = "--donusum" in sys.argv
EK = "_tur2" if DONUSUM else ""
EPOCH, SABIR = (20, 5) if HIZLI else (500, 50)
MIMARILER = {"tanh 8-8": [5, 8, 8, 1], "tanh 32-32": [5, 32, 32, 1]}


def donustur(df):
    """[phi, gama, ln B, D/B, L/B]: satır bazında, veriden öğrenilen bir şey yok."""
    return np.column_stack([df.phi_deg, df.gama_kNm3, np.log(df.B_m), df.D_m / df.B_m, df.L_B])


def main():
    (KOK_CIKTI / "sonuclar").mkdir(parents=True, exist_ok=True)
    (KOK_CIKTI / "veri" / "islenmis").mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(KOK / "veri" / "islenmis" / "asama2_sig_temel.csv")
    X, qu = df[GIRDILER].to_numpy(float), df["qu_kPa"].to_numpy(float)
    y = np.log(qu)
    X_ham = X
    if DONUSUM:
        X = donustur(df)

    tahmin = {m: np.full((len(TOHUMLAR), len(y)), np.nan) for m in MIMARILER}
    ic = []
    for s, tohum in enumerate(TOHUMLAR):
        for kat, egitim, test in kat_ayir(df["fold"]):
            ie, iv = ic_dogrulama_ayir(df["kaynak_yayin"], egitim, tohum)
            olcek = StandardScaler().fit(X[ie])
            mu, sd = y[ie].mean(), y[ie].std()
            for ad, katmanlar in MIMARILER.items():
                ag = MLP(katmanlar, gizli="tanh", tohum=tohum)
                g = ag.egit(olcek.transform(X[ie]).T, ((y[ie] - mu) / sd)[None],
                            olcek.transform(X[iv]).T, ((y[iv] - mu) / sd)[None],
                            optimizer="adam", eta=1e-2, batch=16, epoch=EPOCH, sabir=SABIR)
                tahmin[ad][s, test] = np.exp(ag.tahmin(olcek.transform(X[test]).T)[0] * sd + mu)
                ic.append({"kat": kat, "tohum": tohum, "mimari": ad,
                           "ic_dogrulama": min(g["dogrulama"]),
                           "en_iyi_epoch": g["en_iyi_epoch"] + 1})
    ic = pd.DataFrame(ic)

    # mimari seçimi: kat başına, yalnız iç doğrulama
    medyan = ic.groupby(["kat", "mimari"])["ic_dogrulama"].median()
    secim = {kat: medyan[kat].idxmin() for kat in medyan.index.levels[0]}
    mlp = np.full_like(tahmin["tanh 8-8"], np.nan)
    for kat, _, test in kat_ayir(df["fold"]):
        mlp[:, test] = tahmin[secim[kat]][:, test]

    tahminler = {}
    for ad, f in FORMULLER.items():
        tahminler[ad] = [f(df.B_m.values, df.D_m.values, df.L_B.values,
                           df.gama_kNm3.values, df.phi_deg.values)]
    for ad, uret in MODELLER.items():
        tahminler[ad] = [np.exp(capraz_tahmin(lambda: uret(t), df[GIRDILER], y, df["fold"]))
                         for t in TOHUMLAR]
    if DONUSUM:  # aynı girdilerle makine öğrenmesi baseline'ları
        for ad, uret in MODELLER.items():
            tahminler[ad + "_don"] = [np.exp(capraz_tahmin(lambda: uret(t), X, y, df["fold"]))
                                      for t in TOHUMLAR]
        assert X.shape == X_ham.shape
    tahminler["mlp"] = list(mlp)
    tahminler["mlp_tanh_8_8"] = list(tahmin["tanh 8-8"])

    satirlar = []
    for ad, t in tahminler.items():
        satirlar += sonuc_satirlari("ag2", "qu_kPa", "gercek", ad, qu, t, B=df.B_m)
    tablo = kaydet(satirlar, KOK_CIKTI / "sonuclar" / f"mlp_ag2{EK}.csv")

    # kat başına hata (ortalama tohum) ve seçim
    katlar = []
    for kat, _, test in kat_ayir(df["fold"]):
        for ad in ("terzaghi", "random_forest", "gradient_boosting", "mlp"):
            m = pd.DataFrame([metrikler(qu[test], np.asarray(t)[test]) for t in tahminler[ad]]).mean()
            katlar.append({"kat": kat, "n": len(test), "model": ad,
                           "secilen": secim[kat] if ad == "mlp" else "",
                           "mdape": m.mdape, "rmse": m.rmse, "mae": m.mae})
    katlar = pd.DataFrame(katlar)
    katlar.round(3).to_csv(KOK_CIKTI / "sonuclar" / f"mlp_ag2_kat{EK}.csv", index=False)

    satir = df[["id", "kaynak_yayin", "fold", "B_m", "qu_kPa"]].copy()
    for s, tohum in enumerate(TOHUMLAR):
        satir[f"mlp_{tohum}"] = mlp[s]
    satir.round(3).to_csv(KOK_CIKTI / "sonuclar" / f"mlp_ag2_tahmin{EK}.csv", index=False)

    fig, eksenler = plt.subplots(1, 3, figsize=(13, 4.5), sharex=True, sharey=True)
    for eksen, (ad, baslik) in zip(eksenler, (("terzaghi", "Terzaghi"),
                                              ("random_forest", "Random Forest"), ("mlp", "MLP"))):
        t = tahminler[ad][0]
        eksen.scatter(qu, t, s=16, alpha=0.7)
        sinir = [qu.min() * 0.7, qu.max() * 1.4]
        eksen.plot(sinir, sinir, "k--", lw=1)
        eksen.set(xscale="log", yscale="log", title=baslik, xlabel="ölçülen qu (kPa)")
    eksenler[0].set_ylabel("tahmin qu (kPa), tohum 42")
    fig.tight_layout()
    fig.savefig(KOK_CIKTI / "sonuclar" / f"mlp_ag2_dagilim{EK}.png", dpi=150)
    plt.close(fig)

    (KOK_CIKTI / "veri" / "islenmis" / f"kontrol_mlp_ag2{EK}.md").write_text(f"""# Kontrol notu: Ağ 2 MLP, dış test sonucu

Betik: `kod/degerlendir_mlp_ag2.py`. Ayarlar koşudan önce kilitlendi: Adam, η = 0,01, batch 16,
en çok {EPOCH} epoch, erken durdurma sabır {SABIR}, tanh + Xavier. Tohumlar 42-46, yayın bazlı katlar.
`mlp`: mimari her dış katta yalnız o katın iç doğrulamasıyla seçildi: {secim}.
Girdiler: {"phi, gama, ln B, D/B, L/B (ikinci tur, ilk tur görüldükten sonra)" if DONUSUM else "phi, gama, B, D, L/B (ilk tur)"}.
Medyan iç doğrulama kaybı (seçilen mimariler): {np.median([medyan[k][a] for k, a in secim.items()]):.3f}.
`mlp_tanh_8_8`: sabit 8-8. Medyan en iyi epoch: {ic.en_iyi_epoch.median():.0f}.

Sınırlılıklar: optimizer, η ve aday mimariler tüm katların iç doğrulama sonuçlarıyla seçildi; bir
katın test satırları diğer katların eğitiminde olduğundan seçim tam iç içe (nested) değildir.
MLP dış eğitimin yaklaşık %80'iyle, baseline'lar tamamıyla eğitildi.

Ortam: Python {platform.python_version()}, numpy {np.__version__}, pandas {pd.__version__}, \
scikit-learn {sklearn.__version__}, matplotlib {matplotlib.__version__}, {platform.platform()}.
""", encoding="utf-8")

    print("Seçilen mimari:", secim)
    print("Kat başına iç doğrulama:", {k: round(float(medyan[k][a]), 3) for k, a in secim.items()})
    print(tablo[["model", "alt_kume", "n", "mdape_ort", "mdape_std", "rmse_ort", "r2_ort", "mae_ort"]]
          .to_string(index=False))
    print(f"\nBitti: {KOK_CIKTI}")


if __name__ == "__main__":
    main()
