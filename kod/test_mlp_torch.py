"""mlp_torch.py testleri: ders örnekleri, mlp_numpy ile tutarlılık, eğitim seçenekleri.

Çalıştırma: python kod/test_mlp_torch.py  (veya pytest kod/test_mlp_torch.py)
torch kurulu değilse testler atlanır.
"""
import sys
from pathlib import Path

import numpy as np

try:
    import torch
except ImportError:
    if __name__ == "__main__":
        print("torch yok, testler atlandı")
        sys.exit(0)
    import pytest
    pytest.skip("torch yok, testler atlandı", allow_module_level=True)

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mlp_numpy  # noqa: E402
import mlp_torch  # noqa: E402
from mlp_numpy import MLP  # noqa: E402
from mlp_torch import TorchMLP  # noqa: E402


def veri(m=40):
    rng = np.random.default_rng(0)
    X = rng.standard_normal((5, m))
    Y = X[:1] - 0.5 * X[1:2] + 0.1 * rng.standard_normal((1, m))
    return X, Y


def tutarlilik(egit, Y=None, **kurucu):
    """Aynı başlangıç ağırlığıyla iki sınıfı eğitir, geçmiş ve ağırlıkları karşılaştırır."""
    X, Y_reg = veri()
    Y = Y_reg if Y is None else Y
    n = MLP([5, 16, 16, 1], tohum=42, **kurucu)
    t = TorchMLP([5, 16, 16, 1], tohum=42, dtype="float64", **kurucu)
    t.agirlik_ver(n.W, n.b)
    ayar = {"eta": 0.01, "epoch": 10, "karistir": False, **egit}
    gn, gt = n.egit(X, Y, **ayar), t.egit(X, Y, **ayar)
    assert gn.keys() == gt.keys()
    assert len(gn["egitim"]) == len(gt["egitim"]) == ayar["epoch"]
    assert gn["egitim"][-1] < gn["egitim"][0]  # eğitim gerçekten ilerledi
    fark = np.max(np.abs(np.array(gn["egitim"]) - gt["egitim"]))
    assert fark < 1e-5, (egit, kurucu, fark)
    assert np.allclose(gn["grad_norm"], gt["grad_norm"], rtol=0, atol=1e-5)
    W, b = t.agirliklari_al()
    for a, c in zip(n.W + n.b, W + b):
        assert np.max(np.abs(a - c)) < 1e-5, (egit, kurucu)
    return fark


def test_parametre_sayisi():
    for katmanlar, sayi in (([5, 16, 16, 1], 385), ([5, 32, 32, 1], 1281)):
        assert TorchMLP(katmanlar).parametre_sayisi() == sayi
        assert MLP(katmanlar).parametre_sayisi() == sayi


def test_hafta3_ornek():
    ag = TorchMLP([2, 2, 1], gizli="relu", cikis="sigmoid", dtype="float64")
    ag.agirlik_ver(W=[[[0.5, -0.6], [-0.2, 0.1]], [[1.5], [-1.0]]],
                   b=[[[0.1], [-0.1]], [[0.4]]])
    x, y = np.array([[1.0], [2.0]]), np.array([[1.0]])
    a = ag.tahmin(x)
    assert abs(a[0, 0] - 0.668) < 5e-4, a
    assert abs(ag.veri_kaybi(a, y) - 0.403) < 5e-4


def test_hafta4_tek_noron():
    ag = TorchMLP([1, 1], cikis="sigmoid", dtype="float64")
    ag.agirlik_ver(W=[[[0.5]]], b=[[[-1.0]]])
    ag.egit(np.array([[2.0]]), np.array([[1.0]]), optimizer="gd", eta=0.1, epoch=1)
    W, b = ag.agirliklari_al()
    assert abs(W[0][0, 0] - 0.6) < 1e-6
    assert abs(b[0][0, 0] + 0.95) < 1e-6


def test_agirlik_ve_aktivasyonlar():
    """Ağırlık gidiş-dönüşü ve her aktivasyonda ileri yayılım NumPy ile aynı."""
    assert mlp_torch.AKTIVASYONLAR.keys() == mlp_numpy.AKTIVASYONLAR.keys()
    X, _ = veri()
    for gizli in mlp_numpy.AKTIVASYONLAR:
        for cikis in ("lineer", "sigmoid", "step"):
            n = MLP([5, 7, 4, 2], gizli=gizli, cikis=cikis)
            t = TorchMLP([5, 7, 4, 2], gizli=gizli, cikis=cikis, dtype="float64")
            t.agirlik_ver(n.W, n.b)
            W, b = t.agirliklari_al()
            assert all(np.array_equal(a, c) for a, c in zip(n.W + n.b, W + b))
            assert t.tahmin(X).shape == (2, 40)
            assert np.allclose(n.tahmin(X), t.tahmin(X), rtol=0, atol=1e-12), (gizli, cikis)


def test_ilklendirme():
    """He: varyans 2/n_in; Xavier: 2/(n_in + n_out); bias 0."""
    for gizli, varyans in (("relu", 2 / 300), ("tanh", 2 / 500)):
        W, b = TorchMLP([300, 200, 1], gizli=gizli, dtype="float64").agirliklari_al()
        assert abs(W[0].var() / varyans - 1) < 0.05, gizli
        assert not b[0].any()


def test_tutarlilik_optimizerlar():
    for opt in ("adam", "momentum", "gd"):
        tutarlilik({"optimizer": opt})


def test_tutarlilik_l2():
    tutarlilik({"optimizer": "adam"}, l2=0.01)


def test_tutarlilik_diger():
    """Mini-batch SGD, takvim, kırpma ve sigmoid çıkış da NumPy ile aynı."""
    tutarlilik({"optimizer": "sgd", "batch": 16})
    tutarlilik({"optimizer": "adam", "takvim": lambda e, eta: eta / (e + 1)})
    tutarlilik({"optimizer": "gd", "kirpma": 0.1})
    X, _ = veri()
    tutarlilik({"optimizer": "adam"}, Y=(X[:1] > 0).astype(float), cikis="sigmoid")


def test_erken_durdurma():
    X, Y = veri(80)
    Xe, Ye, Xd, Yd = X[:, :20], Y[:, :20], X[:, 64:], Y[:, 64:]
    ag = TorchMLP([5, 32, 32, 1], tohum=42, dtype="float64")
    g = ag.egit(Xe, Ye, Xd, Yd, eta=0.05, epoch=500, sabir=10)
    assert len(g["egitim"]) < 500
    assert g["en_iyi_epoch"] == int(np.argmin(g["dogrulama"]))
    assert len(g["dogrulama"]) == g["en_iyi_epoch"] + 1 + 10
    assert abs(ag.veri_kaybi(ag.tahmin(Xd), Yd) - min(g["dogrulama"])) < 1e-12


def test_dropout():
    X, _ = veri()
    ag = TorchMLP([5, 32, 32, 1], dropout=0.5, dtype="float64")
    x = torch.tensor(X.T)
    ag.train()
    with torch.no_grad():
        assert not torch.equal(ag(x), ag(x))  # eğitimde her seferinde farklı maske
    assert np.array_equal(ag.tahmin(X), ag.tahmin(X))  # tahminde kapalı


def test_ayni_tohum():
    X, Y = veri()
    sonuc = []
    for _ in range(2):
        ag = TorchMLP([5, 16, 1], dropout=0.2, tohum=42, dtype="float64")
        ag.egit(X, Y, batch=16, epoch=20, girdi_gurultu=np.full((5, 1), 0.1))
        sonuc.append(ag.tahmin(X))
    assert np.max(np.abs(sonuc[0] - sonuc[1])) < 1e-12
    baska = TorchMLP([5, 16, 1], dropout=0.2, tohum=43, dtype="float64")
    assert not np.allclose(baska.tahmin(X), sonuc[0])


if __name__ == "__main__":
    for ad, f in list(globals().items()):
        if ad.startswith("test_"):
            f()
            print("GEÇTİ", ad)
