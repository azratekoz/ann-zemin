"""Faz 6 iş 12, B7: kil ağına sentetik satır eklemenin etkisi (ablasyon).

Çalıştırma (Colab): python kod/kil_agi_sentetik.py   |  kod denemesi: python kod/kil_agi_sentetik.py --hizli
Aynı 5 kat ve 5 tohum (kil_agi.py). Ağ: N60, PI, w girdili, kil_agi ile aynı mimari.
Sentetik satırlar YALNIZ eğitim katlarından üretilir ve yalnız eğitime girer: ne teste ne de erken durdurma
için ayrılan doğrulama satırlarına girer. Test hep gerçek satırlardır.
Üç durum:
  gercek   : yalnız gerçek satırlar (kil_agi.py'deki MLP ile aynı kurulum)
  gurultu  : her eğitim satırının 2 gürültülü kopyası (N60 × (1 ± %10), PI ± 2, w ± 2, normal dağılım;
             cu değişmez). Ölçüm belirsizliğini taklit eder.
  formul   : sert kil bölgesinde (N60 21-50, düzgün) 100 satır; PI ve w eğitim satırlarından rastgele,
             cu = Stroud f1(PI) × N60. Faz 5'teki "sentetik sert kil" denemesinin bu veriyle tekrarı.
Çıktılar: sonuclar/kil_agi_sentetik.csv, sonuclar/kil_agi_sentetik.md
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent))
from degerlendirme import TOHUMLAR, metrikler  # noqa: E402
from kil_agi import BATCH, ETA, GIZLI, KAT, L2, SERT, VERI, katlar  # noqa: E402
from korelasyon import cu_stroud  # noqa: E402
from mlp_numpy import MLP  # noqa: E402

SONUC = Path(__file__).resolve().parent.parent / "sonuclar"
GIRDI = ["n60", "pi", "w_pct"]
DURUMLAR = ("gercek", "gurultu", "formul")


def sentetik(X, y, durum, rng):
    """Eğitim satırlarından sentetik (X, y). X sütunları: N60, PI, w."""
    if durum == "gercek":
        return np.empty((0, 3)), np.empty(0)
    if durum == "gurultu":
        Xs = np.repeat(X, 2, axis=0)
        Xs = Xs + rng.normal(0, 1, Xs.shape) * np.column_stack([0.1 * Xs[:, 0], np.full(len(Xs), 2.0),
                                                                np.full(len(Xs), 2.0)])
        Xs[:, 0] = np.clip(Xs[:, 0], 1, 50)
        Xs[:, 1:] = np.clip(Xs[:, 1:], 1, None)
        return Xs, np.repeat(y, 2)
    if durum == "formul":
        n = rng.uniform(SERT, 50, 100)
        k = rng.integers(0, len(X), 100)
        Xs = np.column_stack([n, X[k, 1], X[k, 2]])
        return Xs, np.asarray(cu_stroud(n, X[k, 1]))
    raise ValueError(durum)


def egit_tahmin(Xtr, ytr, Xte, durum, tohum, epoch, sabir):
    """Doğrulama yalnız gerçek eğitim satırlarından; sentetik satırlar yalnız eğitim kısmına eklenir."""
    rng = np.random.default_rng(tohum)
    i = rng.permutation(len(Xtr))
    n_dog = max(1, int(0.2 * len(Xtr)))
    dog, eg = i[:n_dog], i[n_dog:]
    Xs, ys = sentetik(Xtr[eg], ytr[eg], durum, rng)
    Xe, ye = np.vstack([Xtr[eg], Xs]), np.concatenate([ytr[eg], ys])
    olcek = StandardScaler().fit(Xe)
    ly = np.log(ye)
    mu, sd = ly.mean(), ly.std()
    ag = MLP([3, *GIZLI, 1], gizli="tanh", l2=L2, tohum=tohum)
    ag.egit(olcek.transform(Xe).T, ((ly - mu) / sd)[None], olcek.transform(Xtr[dog]).T,
            ((np.log(ytr[dog]) - mu) / sd)[None], optimizer="adam", eta=ETA, batch=BATCH, epoch=epoch, sabir=sabir)
    return np.exp(ag.tahmin(olcek.transform(Xte).T)[0] * sd + mu), len(ys)


def main(hizli=False):
    df = pd.read_csv(VERI)
    fold = katlar(df)
    X, y = df[GIRDI].to_numpy(float), df.cu_kpa.to_numpy(float)
    X[:, 0] = np.minimum(X[:, 0], 50)
    sert = (df.n60 > SERT).to_numpy()
    tohumlar = TOHUMLAR[:2] if hizli else TOHUMLAR
    epoch, sabir = (30, 5) if hizli else (1000, 100)
    rows = []
    for durum in DURUMLAR:
        tahmin, n_sent = [], []
        for s in tohumlar:
            t = np.empty(len(y))
            for k in range(KAT):
                te = fold == k
                t[te], ns = egit_tahmin(X[~te], y[~te], X[te], durum, s, epoch, sabir)
                n_sent.append(ns)
            tahmin.append(t)
        for kume, m in (("tümü", np.ones(len(y), bool)), (f"sert kil (N60 > {SERT})", sert)):
            r = [metrikler(y[m], t[m]) for t in tahmin]
            row = {"durum": durum, "alt_kume": kume, "n_test": int(m.sum()),
                   "sentetik_satir_kat_basi": float(np.mean(n_sent))}
            for key in ("r2", "rmse", "mdape"):
                v = np.array([x[key] for x in r])
                row[f"{key}_ort"], row[f"{key}_std"] = v.mean(), (v.std(ddof=1) if len(v) > 1 else 0.0)
            rows.append(row)
        print("bitti:", durum, flush=True)
    t = pd.DataFrame(rows)
    SONUC.mkdir(exist_ok=True)
    t.round(3).to_csv(SONUC / "kil_agi_sentetik.csv", index=False)
    g = t.set_index(["durum", "alt_kume"])
    k = t.copy()
    for key, f in (("r2", "{:.2f} ± {:.2f}"), ("rmse", "{:.1f} ± {:.1f}"), ("mdape", "{:.1f} ± {:.1f}")):
        k[key] = [f.format(a, b) for a, b in zip(k[f"{key}_ort"], k[f"{key}_std"])]
    fark = {d: g.loc[(d, "tümü"), "rmse_ort"] - g.loc[("gercek", "tümü"), "rmse_ort"] for d in DURUMLAR[1:]}
    md = ["# Kil ağı: sentetik satır ablasyonu", "",
          "Test hep gerçek satırlar; sentetik satır yalnız eğitimde. RMSE kPa, ± 5 tohum std.", "",
          k[["durum", "alt_kume", "n_test", "sentetik_satir_kat_basi", "r2", "rmse", "mdape"]].to_markdown(index=False), "",
          "RMSE farkı (tümü, sentetik - gerçek): " + ", ".join(f"{d} {v:+.1f} kPa" for d, v in fark.items()) + ".",
          "Negatif fark iyileşme demektir; tohumlar arası std'den küçük farklar anlamlı sayılmamalıdır.", "",
          "HIZLI DENEME, sonuçlar geçerli değil." if hizli else ""]
    (SONUC / "kil_agi_sentetik.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--hizli", action="store_true")
    main(p.parse_args().hizli)
