"""Faz 5 Kisi 3 (5G-2): Ag 2, gercek vs gercek + sentetik egitim (MLP, Ridge, RF).

Calistirma: python kod/karsilastir_sentetik_ag2.py            (ilk tur girdileri)
            python kod/karsilastir_sentetik_ag2.py --donusum  (ikinci tur girdileri)
            python kod/karsilastir_sentetik_ag2.py --hizli    (yalniz kod denemesi)

Ayarlar, mimariler, tohumlar ve girdi donusumu kod/degerlendir_mlp_ag2.py ile ayni.
Her iki kosul ayni betikte kosulur; tek fark sentetik satirlardir.
Sentetik satirlar: sentetik_temel.csv icinde iri, phi_aralik_disi = 0 (phi dolu).
Sentetik satirlar yalniz ic egitim kumesine eklenir; ic dogrulama ve dis test yalniz
gercek satirlardir. Olcekleyici ve mu/sd egitim kumesinden (gercek + sentetik) ogrenilir.
"""
import platform
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent))
from baseline_ag2 import GIRDILER, MODELLER  # noqa: E402
from degerlendir_mlp_ag2 import (DONUSUM, EK, EPOCH, HIZLI, KOK_CIKTI,  # noqa: E402
                                 MIMARILER, SABIR, donustur)
from degerlendirme import (TOHUMLAR, capraz_tahmin, ic_dogrulama_ayir,  # noqa: E402
                           kat_ayir, kaydet, sonuc_satirlari)
from mlp_numpy import MLP  # noqa: E402

KOK = Path(__file__).resolve().parent.parent


def sentetik_sec():
    s = pd.read_csv(KOK / "veri" / "islenmis" / "sentetik_temel.csv")
    s = s[(s.iri_ince == "iri") & (s.phi_aralik_disi == 0)
          & (s.sentetik == 1) & (s.test_mi == 0)]
    return s.dropna(subset=GIRDILER + ["qu_kPa"]).reset_index(drop=True)


def mlp_kosu(df, X, y, Xs, ys):
    """Xs, ys None ise yalniz gercek. Doner: (secilen mimari tahmini, sabit 8-8 tahmini, secim)."""
    tahmin = {m: np.full((len(TOHUMLAR), len(y)), np.nan) for m in MIMARILER}
    ic = []
    for s, tohum in enumerate(TOHUMLAR):
        for kat, egitim, test in kat_ayir(df["fold"]):
            ie, iv = ic_dogrulama_ayir(df["kaynak_yayin"], egitim, tohum)
            Xe, ye = X[ie], y[ie]
            if Xs is not None:
                Xe, ye = np.vstack([Xe, Xs]), np.concatenate([ye, ys])
            olcek = StandardScaler().fit(Xe)
            mu, sd = ye.mean(), ye.std()
            for ad, katmanlar in MIMARILER.items():
                ag = MLP(katmanlar, gizli="tanh", tohum=tohum)
                g = ag.egit(olcek.transform(Xe).T, ((ye - mu) / sd)[None],
                            olcek.transform(X[iv]).T, ((y[iv] - mu) / sd)[None],
                            optimizer="adam", eta=1e-2, batch=16, epoch=EPOCH, sabir=SABIR)
                tahmin[ad][s, test] = np.exp(ag.tahmin(olcek.transform(X[test]).T)[0] * sd + mu)
                ic.append({"kat": kat, "tohum": tohum, "mimari": ad,
                           "ic_dogrulama": min(g["dogrulama"])})
    ic = pd.DataFrame(ic)
    medyan = ic.groupby(["kat", "mimari"])["ic_dogrulama"].median()
    secim = {kat: medyan[kat].idxmin() for kat in medyan.index.levels[0]}
    mlp = np.full_like(tahmin["tanh 8-8"], np.nan)
    for kat, _, test in kat_ayir(df["fold"]):
        mlp[:, test] = tahmin[secim[kat]][:, test]
    return mlp, tahmin["tanh 8-8"], secim


def main():
    (KOK_CIKTI / "sonuclar").mkdir(parents=True, exist_ok=True)
    (KOK_CIKTI / "veri" / "islenmis").mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(KOK / "veri" / "islenmis" / "asama2_sig_temel.csv")
    s = sentetik_sec()
    print("kullanilan sentetik satir:", len(s))
    X = donustur(df) if DONUSUM else df[GIRDILER].to_numpy(float)
    Xs = donustur(s) if DONUSUM else s[GIRDILER].to_numpy(float)
    qu = df["qu_kPa"].to_numpy(float)
    y, ys = np.log(qu), np.log(s["qu_kPa"].to_numpy(float))

    satirlar, secimler = [], {}
    for veri, ek in (("gercek", None), ("gercek+sentetik", (Xs, ys))):
        mlp, mlp88, secim = mlp_kosu(df, X, y, *(ek or (None, None)))
        secimler[veri] = secim
        tahminler = {"mlp": list(mlp), "mlp_tanh_8_8": list(mlp88)}
        for ad in ("ridge", "random_forest"):
            uret = MODELLER[ad]
            tahminler[ad] = [np.exp(capraz_tahmin(lambda: uret(t), X, y, df["fold"], ek=ek))
                             for t in TOHUMLAR]
        for ad, t in tahminler.items():
            satirlar += sonuc_satirlari("ag2", "qu_kPa", veri, ad, qu, t, B=df.B_m)

    tablo = kaydet(satirlar, KOK_CIKTI / "sonuclar" / f"mlp_ag2_sentetik{EK}.csv")
    (KOK_CIKTI / "veri" / "islenmis" / f"kontrol_mlp_ag2_sentetik{EK}.md").write_text(f"""# Kontrol notu: Ağ 2, gerçek ve gerçek + sentetik eğitim (MLP, Ridge, RF)

Betik: `kod/karsilastir_sentetik_ag2.py`. Ayarlar `kod/degerlendir_mlp_ag2.py` ile aynı: Adam, η = 0,01,
batch 16, en çok {EPOCH} epoch, erken durdurma sabır {SABIR}, tanh + Xavier, tohumlar 42-46, yayın bazlı katlar.
Girdiler: {"phi, gama, ln B, D/B, L/B (ikinci tur)" if DONUSUM else "phi, gama, B, D, L/B (ilk tur)"}.
Eklenen sentetik satırlar: {len(s)} (sentetik_temel.csv, iri, phi_aralik_disi = 0). Yalnız iç eğitim kümesine
eklendi; iç doğrulama ve dış test yalnız gerçek satırlar. Ölçekleyici eğitim kümesinden öğrenildi.
Mimari seçimi (kat: mimari), gerçek: {secimler["gercek"]}; gerçek + sentetik: {secimler["gercek+sentetik"]}.

Ortam: Python {platform.python_version()}, numpy {np.__version__}, pandas {pd.__version__}, \
scikit-learn {sklearn.__version__}, {platform.platform()}.
""", encoding="utf-8")
    print(tablo[["veri", "model", "alt_kume", "n", "mdape_ort", "mdape_std", "rmse_ort", "r2_ort"]]
          .to_string(index=False))
    print("Bitti:", KOK_CIKTI)


if __name__ == "__main__":
    main()
