"""mlp_numpy.py testleri: dört ders örneği, gradyan kontrolü, eğitim seçenekleri.

Çalıştırma: python kod/test_mlp_numpy.py
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mlp_numpy import MLP, gradyan_kontrolu  # noqa: E402

XOR_X = np.array([[0, 0, 1, 1], [0, 1, 0, 1]], dtype=float)
XOR_Y = np.array([[0, 1, 1, 0]], dtype=float)


def test_hafta3_ornek():
    ag = MLP([2, 2, 1], gizli="relu", cikis="sigmoid")
    ag.agirlik_ver(W=[[[0.5, -0.6], [-0.2, 0.1]], [[1.5], [-1.0]]],
                   b=[[[0.1], [-0.1]], [[0.4]]])
    x, y = np.array([[1.0], [2.0]]), np.array([[1.0]])
    a = ag.tahmin(x)
    assert abs(a[0, 0] - 0.668) < 5e-4, a
    assert abs(ag.veri_kaybi(a, y) - 0.403) < 5e-4


def test_hafta3_xor_step():
    ag = MLP([2, 2, 1], gizli="step", cikis="step")
    ag.agirlik_ver(W=[[[1, -1], [1, -1]], [[1], [1]]],
                   b=[[[-0.5], [1.5]], [[-1.5]]])
    assert np.array_equal(ag.tahmin(XOR_X), XOR_Y)


def test_hafta4_tek_noron():
    ag = MLP([1, 1], cikis="sigmoid")
    ag.agirlik_ver(W=[[[0.5]]], b=[[[-1.0]]])
    x, y = np.array([[2.0]]), np.array([[1.0]])
    ag.egit(x, y, optimizer="gd", eta=0.1, epoch=1)
    assert abs(ag.W[0][0, 0] - 0.6) < 1e-12
    assert abs(ag.b[0][0, 0] + 0.95) < 1e-12
    assert abs(ag.tahmin(x)[0, 0] - 0.562) < 5e-4


def test_hafta4_xor_egitimi():
    # tanh gizli katman dersteki kodla aynı; η ve tohum ders notunda yok
    for tohum in (42, 43, 44, 45, 46):
        ag = MLP([2, 3, 1], gizli="tanh", cikis="sigmoid", tohum=tohum)
        gecmis = ag.egit(XOR_X, XOR_Y, optimizer="gd", eta=1.0, epoch=1000)
        a = ag.tahmin(XOR_X)[0]
        assert a[1] > 0.9 and a[2] > 0.9 and a[0] < 0.1 and a[3] < 0.1, (tohum, a)
        assert gecmis["egitim"][-1] < gecmis["egitim"][0]


def test_gradyan_kontrolu():
    rng = np.random.default_rng(0)
    X = rng.standard_normal((5, 12))
    for gizli in ("relu", "tanh", "sigmoid"):
        for cikis in ("lineer", "sigmoid"):
            for l2 in (0.0, 0.01):
                Y = rng.standard_normal((1, 12)) if cikis == "lineer" \
                    else (rng.random((1, 12)) > 0.5).astype(float)
                ag = MLP([5, 6, 4, 1], gizli=gizli, cikis=cikis, l2=l2, tohum=1)
                # bias 0 iken ölü bir örnek z = 0 verir: ReLU'nun türevsiz
                # noktasında sayısal gradyan yanıltır, küçük rastgele bias ver
                ag.agirlik_ver(ag.W, [0.1 * rng.standard_normal(b.shape) for b in ag.b])
                fark = gradyan_kontrolu(ag, X, Y)
                assert fark < 1e-6, (gizli, cikis, l2, fark)


def test_dropout_gradyani():
    """Aynı maskeyle sayısal gradyan, geri yayılımla tutmalı."""
    rng = np.random.default_rng(0)
    X, Y = rng.standard_normal((5, 10)), rng.standard_normal((1, 10))
    ag = MLP([5, 8, 8, 1], gizli="tanh", dropout=0.5, tohum=3)

    def kayip():
        ag.rng = np.random.default_rng(7)
        a, onbellek = ag.ileri(X, egitim=True)
        return ag.veri_kaybi(a, Y), onbellek

    dW, _ = ag.geri(kayip()[1], Y)
    h = 1e-5
    for l in range(ag.L):
        for i in np.ndindex(ag.W[l].shape):
            eski = ag.W[l][i]
            ag.W[l][i] = eski + h
            arti = kayip()[0]
            ag.W[l][i] = eski - h
            eksi = kayip()[0]
            ag.W[l][i] = eski
            assert abs((arti - eksi) / (2 * h) - dW[l][i]) < 1e-7


def test_egitim_secenekleri():
    rng = np.random.default_rng(0)
    X = rng.standard_normal((5, 80))
    Y = X[:1] - 0.5 * X[1:2] + 0.1 * rng.standard_normal((1, 80))
    Xe, Ye, Xd, Yd = X[:, :64], Y[:, :64], X[:, 64:], Y[:, 64:]
    for opt, eta in (("gd", 0.05), ("sgd", 0.05), ("momentum", 0.01), ("adam", 0.01)):
        g = MLP([5, 16, 1], tohum=42).egit(Xe, Ye, optimizer=opt, eta=eta,
                                           batch=16, epoch=100)
        assert g["egitim"][-1] < 0.5 * g["egitim"][0], opt

    # aynı tohum aynı sonucu vermeli
    sonuc = []
    for _ in range(2):
        ag = MLP([5, 16, 1], dropout=0.2, tohum=42)
        ag.egit(Xe, Ye, batch=16, epoch=20)
        sonuc.append(ag.tahmin(Xd))
    assert np.array_equal(*sonuc)

    # erken durdurma: en iyi epoch'un ağırlıkları geri yüklenmeli
    ag = MLP([5, 32, 32, 1], tohum=42)
    g = ag.egit(Xe[:, :20], Ye[:, :20], Xd, Yd, eta=0.05, epoch=500, sabir=10)
    assert len(g["egitim"]) < 500
    assert g["en_iyi_epoch"] == int(np.argmin(g["dogrulama"]))
    assert abs(ag.veri_kaybi(ag.tahmin(Xd), Yd) - min(g["dogrulama"])) < 1e-12

    # takvim, kırpma, gürültü
    g = MLP([5, 8, 1]).egit(Xe, Ye, epoch=3, takvim=lambda e, eta: eta / (e + 1),
                            kirpma=1.0, girdi_gurultu=np.full((5, 1), 0.1))
    assert np.allclose(g["eta"], [1e-3, 5e-4, 1e-3 / 3])

    assert MLP([5, 16, 16, 1]).parametre_sayisi() == 385
    assert MLP([5, 32, 32, 1]).parametre_sayisi() == 1281


if __name__ == "__main__":
    for ad, f in list(globals().items()):
        if ad.startswith("test_"):
            f()
            print("GEÇTİ", ad)
