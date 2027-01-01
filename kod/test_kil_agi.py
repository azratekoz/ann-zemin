"""kil_agi testleri (yalnız veri ve katlar; eğitim Colab'da). Çalıştırma: python kod/test_kil_agi.py"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402

from kil_agi_sentetik import egit_tahmin, sentetik  # noqa: E402
from kil_agi import KAT, VERI, agirlik_sozlugu, agirliktan_tahmin, katlar, mlp_egit  # noqa: E402


def test_veri():
    d = pd.read_csv(VERI)
    assert len(d) == 230 and d.id.is_unique and (d.ll - d.pl == d.pi).all()
    assert d.n60.between(1, 53).all() and d.cu_kpa.between(8, 353).all() and d.pi.between(7, 80).all()
    assert d.groupby("pdf_sayfa").size().tolist() == [43, 44, 44, 44, 44, 11]


def test_katlar():
    d = pd.read_csv(VERI)
    f = katlar(d)
    assert set(f) == set(range(KAT)) and (f == katlar(d)).all()          # sabit tohum
    ayni = d.duplicated(["n60", "w_pct", "ll", "pl", "pi", "cu_kpa"], keep=False)
    assert ayni.sum() >= 2
    for _, g in d[ayni].groupby(["n60", "w_pct", "ll", "pl", "pi", "cu_kpa"]):
        assert len(set(f[g.index])) == 1                                    # aynı satırlar aynı katta
    assert pd.Series(f).value_counts().between(40, 52).all()


def test_agirlik_dosyasi():
    # kaydedilen ağırlıklar eğitilen ağla aynı tahmini vermeli (bütün katmanlar kaydedilmeli)
    d = pd.read_csv(VERI)
    X, y = d[["n60", "pi", "w_pct"]].to_numpy(float), d.cu_kpa.to_numpy(float)
    tahmin, (olcek, ag, mu, sd) = mlp_egit(X, y, 42, epoch=5, sabir=None)
    p = agirlik_sozlugu(olcek, ag, mu, sd)
    assert [np.shape(w) for w in p["W"]] == [(8, 3), (1, 8)]
    assert np.allclose(agirliktan_tahmin(p, X), tahmin(X))


def test_sentetik():
    d = pd.read_csv(VERI)
    X, y = d[["n60", "pi", "w_pct"]].to_numpy(float)[:50], d.cu_kpa.to_numpy(float)[:50]
    rng = np.random.default_rng(0)
    assert sentetik(X, y, "gercek", rng)[0].shape == (0, 3)
    Xs, ys = sentetik(X, y, "gurultu", rng)
    assert Xs.shape == (100, 3) and (ys == np.repeat(y, 2)).all() and Xs[:, 0].max() <= 50
    Xs, ys = sentetik(X, y, "formul", rng)
    assert Xs.shape == (100, 3) and Xs[:, 0].min() >= 21 and (ys > 0).all()
    # test satırları sentetik üretimden etkilenmez: tahmin boyu test boyu kadar
    t, n = egit_tahmin(X[:40], y[:40], X[40:], "formul", 42, epoch=3, sabir=None)
    assert t.shape == (10,) and n == 100


if __name__ == "__main__":
    for ad, fn in list(globals().items()):
        if ad.startswith("test_"):
            fn()
            print("OK", ad)
