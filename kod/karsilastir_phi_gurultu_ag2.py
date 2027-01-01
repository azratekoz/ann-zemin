"""Faz 5 Kisi 3 (5G-3): Ag 2, test satirlarinda phi'ye N(0, 1,5 derece) gurultu.

Calistirma: python kod/karsilastir_phi_gurultu_ag2.py            (ilk tur girdileri)
            python kod/karsilastir_phi_gurultu_ag2.py --donusum  (ikinci tur girdileri)
            python kod/karsilastir_phi_gurultu_ag2.py --hizli    (yalniz kod denemesi)

Amac: Ag 2'nin phi girdisi gercekte Ag 1'in tahmininden gelecek ve yaklasik 1,5 derece
hata tasiyabilir. Ag 2 temiz phi ile egitilir (ayarlar, mimariler, tohumlar
kod/degerlendir_mlp_ag2.py ile ayni). Her egitilmis model once temiz, sonra
phi + N(0, 1,5) ile test satirlarinda tahmin yapar. Gurultu yalniz test satirlarina
eklenir, tohum basina bir kez cekilir, tum modeller ayni gurultulu satirlari gorur.
Terzaghi'de gurultulu phi formule girer.
Varsayim: plandaki "+-1,5 derece" sigma = 1,5 olarak alindi (plan metni repoda yok).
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
from degerlendir_mlp_ag2 import (DONUSUM, EK, EPOCH, KOK_CIKTI,  # noqa: E402
                                 MIMARILER, SABIR, donustur)
from degerlendirme import (TOHUMLAR, ic_dogrulama_ayir, kat_ayir,  # noqa: E402
                           kaydet, sonuc_satirlari)
from formuller import FORMULLER  # noqa: E402
from mlp_numpy import MLP  # noqa: E402

KOK = Path(__file__).resolve().parent.parent
SIGMA = 1.5


def girdi(df):
    return donustur(df) if DONUSUM else df[GIRDILER].to_numpy(float)


def mlp_kosu(df, X, Xn, y):
    """Xn[s]: tohum s icin gurultulu girdi. Doner: temiz ve gurultulu tahmin, secim."""
    sekil = (len(TOHUMLAR), len(y))
    tem = {m: np.full(sekil, np.nan) for m in MIMARILER}
    gur = {m: np.full(sekil, np.nan) for m in MIMARILER}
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
                tem[ad][s, test] = np.exp(ag.tahmin(olcek.transform(X[test]).T)[0] * sd + mu)
                gur[ad][s, test] = np.exp(ag.tahmin(olcek.transform(Xn[s][test]).T)[0] * sd + mu)
                ic.append({"kat": kat, "tohum": tohum, "mimari": ad,
                           "ic_dogrulama": min(g["dogrulama"])})
    ic = pd.DataFrame(ic)
    medyan = ic.groupby(["kat", "mimari"])["ic_dogrulama"].median()
    secim = {kat: medyan[kat].idxmin() for kat in medyan.index.levels[0]}
    mlp_t, mlp_g = np.full_like(tem["tanh 8-8"], np.nan), np.full_like(tem["tanh 8-8"], np.nan)
    for kat, _, test in kat_ayir(df["fold"]):
        mlp_t[:, test] = tem[secim[kat]][:, test]
        mlp_g[:, test] = gur[secim[kat]][:, test]
    return mlp_t, mlp_g, tem["tanh 8-8"], gur["tanh 8-8"], secim


def ml_kosu(uret, X, Xn, y, fold):
    """Ridge / RF: her tohum ve katta bir model, temiz ve gurultulu test tahmini."""
    tem = np.full((len(TOHUMLAR), len(y)), np.nan)
    gur = np.full_like(tem, np.nan)
    for s, tohum in enumerate(TOHUMLAR):
        for _, egitim, test in kat_ayir(fold):
            olcek = StandardScaler().fit(X[egitim])
            model = uret(tohum)
            model.fit(olcek.transform(X[egitim]), y[egitim])
            tem[s, test] = np.exp(model.predict(olcek.transform(X[test])))
            gur[s, test] = np.exp(model.predict(olcek.transform(Xn[s][test])))
    return tem, gur


def main():
    (KOK_CIKTI / "sonuclar").mkdir(parents=True, exist_ok=True)
    (KOK_CIKTI / "veri" / "islenmis").mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(KOK / "veri" / "islenmis" / "asama2_sig_temel.csv")
    qu = df["qu_kPa"].to_numpy(float)
    y = np.log(qu)
    X = girdi(df)

    dfn, Xn = [], []
    for tohum in TOHUMLAR:
        d = df.copy()
        d["phi_deg"] = df["phi_deg"] + np.random.default_rng(tohum).normal(0.0, SIGMA, len(df))
        dfn.append(d)
        Xn.append(girdi(d))

    mlp_t, mlp_g, m88_t, m88_g, secim = mlp_kosu(df, X, Xn, y)
    tahminler = {"temiz": {}, "phi_gurultulu": {}}
    tahminler["temiz"]["mlp"], tahminler["phi_gurultulu"]["mlp"] = list(mlp_t), list(mlp_g)
    tahminler["temiz"]["mlp_tanh_8_8"], tahminler["phi_gurultulu"]["mlp_tanh_8_8"] = list(m88_t), list(m88_g)
    for ad in ("ridge", "random_forest"):
        t, g = ml_kosu(MODELLER[ad], X, Xn, y, df["fold"])
        tahminler["temiz"][ad], tahminler["phi_gurultulu"][ad] = list(t), list(g)
    f = FORMULLER["terzaghi"]
    args = (df.B_m.values, df.D_m.values, df.L_B.values, df.gama_kNm3.values)
    tahminler["temiz"]["terzaghi"] = [f(*args, df.phi_deg.values)]
    tahminler["phi_gurultulu"]["terzaghi"] = [f(*args, d.phi_deg.values) for d in dfn]

    satirlar = []
    for veri, modeller in tahminler.items():
        for ad, t in modeller.items():
            satirlar += sonuc_satirlari("ag2", "qu_kPa", veri, ad, qu, t, B=df.B_m)
    tablo = kaydet(satirlar, KOK_CIKTI / "sonuclar" / f"mlp_ag2_phi_gurultu{EK}.csv")

    (KOK_CIKTI / "veri" / "islenmis" / f"kontrol_mlp_ag2_phi_gurultu{EK}.md").write_text(f"""# Kontrol notu: Ağ 2, test φ'sine gürültü (MLP, Ridge, RF, Terzaghi)

Betik: `kod/karsilastir_phi_gurultu_ag2.py`. Eğitim ayarları `kod/degerlendir_mlp_ag2.py` ile aynı: Adam, η = 0,01,
batch 16, en çok {EPOCH} epoch, erken durdurma sabır {SABIR}, tanh + Xavier, tohumlar 42-46, yayın bazlı katlar.
Girdiler: {"phi, gama, ln B, D/B, L/B (ikinci tur)" if DONUSUM else "phi, gama, B, D, L/B (ilk tur)"}.
Varsayım: plandaki "±1,5°" σ = 1,5° Gauss gürültüsü olarak alındı (plan metni repoda bulunamadı); bu yorum doğrulanmadı.
Yöntem: modeller temiz φ ile eğitildi; her model hem temiz hem φ + N(0, 1,5°) test satırlarında tahmin yaptı.
Gürültü yalnız test satırlarına eklendi, tohum başına bir kez çekildi, tüm modeller aynı gürültülü satırları gördü.
Terzaghi'de gürültülü φ formüle girdi. Ayrı eğitimde gürültü (5D) bu betikte yoktur.
Mimari seçimi (kat: mimari), yalnız iç doğrulama, temiz girdiyle: {secim}.

Ortam: Python {platform.python_version()}, numpy {np.__version__}, pandas {pd.__version__}, \
scikit-learn {sklearn.__version__}, {platform.platform()}.
""", encoding="utf-8")
    print(tablo[["veri", "model", "alt_kume", "n", "mdape_ort", "mdape_std", "rmse_ort", "r2_ort"]]
          .to_string(index=False))
    print("Bitti:", KOK_CIKTI)


if __name__ == "__main__":
    main()
