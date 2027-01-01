"""Faz 6 iş 12: ölçülmüş kil verisiyle (Mbarak vd., 230 satır) yeni kil ağı ve karşılaştırma.

Neden: Ağ 1'in cu etiketleri ölçüm değil, Stroud formülüyle üretildi ve ağ en çok N = 21 gördü.
Bu veri Türkiye'den, ölçülmüş cu içerir (N60 1-53, cu 8-353 kPa, PI 7-80).

Çalıştırma (Colab veya yerel):  python kod/kil_agi.py          (tam, birkaç dakika)
                                 python kod/kil_agi.py --hizli  (yalnız kodun çalıştığını dener)

Yöntem
- 5 katlı çapraz doğrulama. Aynı satır veride iki kez geçiyorsa ikisi aynı kata konur (sızıntı olmasın).
  Katlar sabit tohumla (481) bir kez belirlenir; ağlar ve RF 5 tohumla eğitilir (degerlendirme.TOHUMLAR).
- Ölçekleme ve hedef ortalaması yalnız eğitim katlarından öğrenilir.
- Ağın hedefi ln(cu); metrikler kPa cinsinden cu üzerinde.
- Ağ: projenin kendi NumPy MLP'si, Ağ 1 ile aynı mimari (1 gizli katman, 8 tanh nöron, Adam, L2 = 0,01),
  eğitim katlarının %20'si erken durdurma için ayrılır.
- Girdiler: (N60, PI, w) ve su içeriği olmayan raporlar için (N60, PI).
- Karşılaştırma: Stroud formülü (eğitim gerektirmez), makalenin yayımlanmış doğrusal formülü
  (DİKKAT: makale bu veriyle uydurdu, testte iyimserdir), her katta yeniden uydurulan doğrusal regresyon,
  Random Forest. Ayrıca sert kil alt kümesi (N60 > 21) ayrıca raporlanır: Ağ 1'in görmediği bölge.
- Karar: ağ, her iki formülden (Stroud ve yeniden uydurulan doğrusal) RMSE'de daha iyi değilse
  "ağ formülü geçemedi" yazılır ve sayfada formül kullanılır.

Çıktılar: sonuclar/kil_agi_karsilastirma.csv, sonuclar/kil_agi_ozet.md,
          sonuclar/kil_agi_agirlik.json (kazanan ağ tüm veriyle yeniden eğitilir; sayfa için).
"""
import argparse
import json
import platform
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent))
from degerlendirme import TOHUMLAR, metrikler  # noqa: E402
from korelasyon import cu_stroud  # noqa: E402
from mlp_numpy import MLP  # noqa: E402

KOK = Path(__file__).resolve().parent.parent
VERI = KOK / "veri" / "islenmis" / "kil_mbarak.csv"
SONUC = KOK / "sonuclar"
KAT, KAT_TOHUM = 5, 481
GIZLI, ETA, BATCH, L2 = [8], 1e-2, 16, 1e-2
GIRDILER = {"N60+PI+w": ["n60", "pi", "w_pct"], "N60+PI": ["n60", "pi"]}
SERT = 21  # Ağ 1'in kilde gördüğü en büyük N
MBARAK = (32.639, 2.771)


def katlar(df):
    """Aynı değerli satırlar aynı kata; grup sırası sabit tohumla karıştırılır."""
    anahtar = df[["n60", "w_pct", "ll", "pl", "pi", "cu_kpa"]].astype(str).agg("|".join, axis=1)
    gruplar = anahtar.unique()
    sira = np.random.default_rng(KAT_TOHUM).permutation(len(gruplar))
    kat = dict(zip(gruplar[sira], np.arange(len(gruplar)) % KAT))
    return anahtar.map(kat).to_numpy()


def mlp_egit(X, y, tohum, epoch, sabir):
    """ln(cu) üzerinde eğitir; eğitim satırlarının %20'si erken durdurma için. Dönüş: (tahmin, (olcek, ag, mu, sd))."""
    rng = np.random.default_rng(tohum)
    i = rng.permutation(len(X))
    n_dog = max(1, int(0.2 * len(X)))
    dog, eg = i[:n_dog], i[n_dog:]
    olcek = StandardScaler().fit(X[eg])
    ly = np.log(y)
    mu, sd = ly[eg].mean(), ly[eg].std()
    ag = MLP([X.shape[1], *GIZLI, 1], gizli="tanh", l2=L2, tohum=tohum)
    ag.egit(olcek.transform(X[eg]).T, ((ly[eg] - mu) / sd)[None], olcek.transform(X[dog]).T,
            ((ly[dog] - mu) / sd)[None], optimizer="adam", eta=ETA, batch=BATCH, epoch=epoch, sabir=sabir)
    return (lambda Xg: np.exp(ag.tahmin(olcek.transform(Xg).T)[0] * sd + mu)), (olcek, ag, mu, sd)


def agirlik_sozlugu(olcek, ag, mu, sd):
    """Sayfanın ağ biçimi (demo/index.html, ag()): W[l][j] = j. nöronun girdi ağırlıkları, bütün katmanlar."""
    return {"ort": olcek.mean_.tolist(), "std": olcek.scale_.tolist(), "mu": float(mu), "sd": float(sd),
            "W": [w.T.tolist() for w in ag.W], "b": [b[:, 0].tolist() for b in ag.b]}


def agirliktan_tahmin(p, X):
    """agirlik_sozlugu'ndan cu (kPa); sayfadaki JavaScript hesabının Python karşılığı (tanh gizli, lineer çıkış)."""
    a = (np.asarray(X, float) - p["ort"]) / p["std"]
    for l, (W, b) in enumerate(zip(p["W"], p["b"])):
        a = a @ np.asarray(W).T + b
        if l < len(p["W"]) - 1:
            a = np.tanh(a)
    return np.exp(a[:, 0] * p["sd"] + p["mu"])


def capraz(df, fold, model, girdi, tohum, epoch, sabir):
    """Katların dışarıda kalan tahminleri (cu, kPa)."""
    X, y, t = df[girdi].to_numpy(float), df.cu_kpa.to_numpy(float), np.empty(len(df))
    for k in range(KAT):
        te, tr = fold == k, fold != k
        if model == "MLP":
            t[te] = mlp_egit(X[tr], y[tr], tohum, epoch, sabir)[0](X[te])
        elif model == "Random Forest":
            rf = RandomForestRegressor(n_estimators=300, min_samples_leaf=3, random_state=tohum)
            t[te] = rf.fit(X[tr], y[tr]).predict(X[te])
        elif model == "Doğrusal (yeniden uydurulan)":
            t[te] = LinearRegression().fit(X[tr], y[tr]).predict(X[te])
    return t


def satirlar(ad, girdi_ad, y, tahminler, alt):
    out = []
    for kume, m in (("tümü", np.ones(len(y), bool)), (f"sert kil (N60 > {SERT})", alt)):
        r = [metrikler(y[m], t[m]) for t in tahminler]
        s = {"model": ad, "girdi": girdi_ad, "alt_kume": kume, "n": int(m.sum()), "tohum_sayisi": len(tahminler)}
        for k in ("r2", "rmse", "mdape", "mae"):
            v = np.array([x[k] for x in r])
            s[f"{k}_ort"], s[f"{k}_std"] = v.mean(), (v.std(ddof=1) if len(v) > 1 else 0.0)
        out.append(s)
    return out


def main(hizli=False):
    df = pd.read_csv(VERI)
    assert len(df) == 230 and (df.ll - df.pl == df.pi).all()
    fold = katlar(df)
    y, alt = df.cu_kpa.to_numpy(float), (df.n60 > SERT).to_numpy()
    n = np.minimum(df.n60.to_numpy(float), 50)
    tohumlar = TOHUMLAR[:2] if hizli else TOHUMLAR
    epoch, sabir = (30, 5) if hizli else (1000, 100)

    tablo = []
    tablo += satirlar("Stroud (formül)", "N60+PI", y, [np.asarray(cu_stroud(n, df.pi))], alt)
    tablo += satirlar("Mbarak doğrusal (yayımlanmış, iyimser)", "N60", y, [MBARAK[0] + MBARAK[1] * n], alt)
    tablo += satirlar("Doğrusal (yeniden uydurulan)", "N60", y,
                      [capraz(df, fold, "Doğrusal (yeniden uydurulan)", ["n60"], 0, 0, 0)], alt)
    for gad, g in GIRDILER.items():
        for model in ("Random Forest", "MLP"):
            t = [capraz(df, fold, model, g, s, epoch, sabir) for s in tohumlar]
            tablo += satirlar(model, gad, y, t, alt)
            print("bitti:", model, gad, flush=True)
    tablo = pd.DataFrame(tablo)
    SONUC.mkdir(exist_ok=True)
    tablo.round(3).to_csv(SONUC / "kil_agi_karsilastirma.csv", index=False)

    tum = tablo[tablo.alt_kume == "tümü"].set_index(["model", "girdi"])
    mlp = tum.loc["MLP"].rmse_ort.idxmin()
    formul = min(tum.loc[("Stroud (formül)", "N60+PI"), "rmse_ort"],
                 tum.loc[("Doğrusal (yeniden uydurulan)", "N60"), "rmse_ort"])
    gecti = tum.loc[("MLP", mlp), "rmse_ort"] < formul

    # Kazanan girdi setiyle ağ tüm veride yeniden eğitilir (sayfa için); 5 tohum, ortalama alınır
    agirlik = []
    X = df[GIRDILER[mlp]].to_numpy(float)
    for s in tohumlar:
        _, (olcek, ag, mu, sd) = mlp_egit(X, y, s, epoch, sabir)
        agirlik.append(agirlik_sozlugu(olcek, ag, mu, sd))
    json.dump({"girdi": GIRDILER[mlp], "hedef": "ln(cu_kPa)", "gizli": "tanh", "gecti": bool(gecti),
               "aralik": {c: [float(df[c].min()), float(df[c].max())] for c in GIRDILER[mlp]},
               "tohumlar": agirlik}, open(SONUC / "kil_agi_agirlik.json", "w"))

    kisa = tablo.copy()
    for k in ("r2", "rmse", "mdape"):
        kisa[k] = [f"{a:.2f} ± {b:.2f}" if k == "r2" else f"{a:.1f} ± {b:.1f}"
                   for a, b in zip(kisa[f"{k}_ort"], kisa[f"{k}_std"])]
    md = ["# Kil ağı: ölçülmüş veriyle karşılaştırma (Mbarak vd., 230 satır)", "",
          "5 katlı çapraz doğrulama, kat dışı tahminler. RMSE ve MdAPE kPa / % cinsinden, ± tohumlar arası std.",
          "Mbarak'ın yayımlanmış formülü bu veriyle uydurulduğu için testte iyimserdir.", "",
          kisa[["model", "girdi", "alt_kume", "n", "r2", "rmse", "mdape"]].to_markdown(index=False), "",
          f"**Sonuç:** en iyi ağ ({mlp}) RMSE {tum.loc[('MLP', mlp), 'rmse_ort']:.1f} kPa; en iyi formül "
          f"{formul:.1f} kPa. " + ("Ağ formülü geçti." if gecti else
                                   "**Ağ formülü geçemedi; sayfada formül kullanılmalı.**"),
          "", "Makaledeki test R² değerleri (kendi bölmeleriyle): basit doğrusal 0,55; en iyi model 0,73.",
          "", f"{'HIZLI DENEME, sonuçlar geçerli değil. ' if hizli else ''}Python {platform.python_version()}, "
          f"numpy {np.__version__}, pandas {pd.__version__}, scikit-learn {sklearn.__version__}."]
    (SONUC / "kil_agi_ozet.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--hizli", action="store_true")
    main(p.parse_args().hizli)
