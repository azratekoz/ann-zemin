"""Faz 5 (5F): mlp_numpy.MLP üstüne sınıflandırma başları.

Ağ gövdesi ve eğitim döngüsü mlp_numpy'den gelir; yalnız kayıp ve çıkış gradyanı değişir.
Sınıf ağırlığı w[k] verilirse o sınıftaki satırın çapraz entropisi w[k] ile çarpılır
(dengesiz sınıflar için). Y'nin sınıf sütunları 0/1'dir.
"""
import numpy as np

from mlp_numpy import MLP


def sinif_agirligi(sinif, K):
    """Dengeli ağırlık: m / (K * sınıftaki satır). Eğitimde olmayan sınıf 0 alır."""
    n = np.bincount(sinif, minlength=K).astype(float)
    return np.where(n > 0, len(sinif) / (K * np.maximum(n, 1)), 0.0)


def softmax(z):
    e = np.exp(z - z.max(axis=0, keepdims=True))
    return e / e.sum(axis=0, keepdims=True)


class IkiliMLP(MLP):
    """Sigmoid çıkışlı iki sınıflı ağ, sınıf ağırlıklı ikili çapraz entropi."""

    def __init__(self, katmanlar, w=(1.0, 1.0), **ayar):
        super().__init__(katmanlar, cikis="sigmoid", **ayar)
        self.w = np.asarray(w, dtype=float)

    def _agirlik(self, Y):
        return np.where(Y > 0.5, self.w[1], self.w[0])

    def veri_kaybi(self, A, Y):
        a = np.clip(A, 1e-12, 1 - 1e-12)
        ce = Y * np.log(a) + (1 - Y) * np.log(1 - a)
        return float(-np.sum(self._agirlik(Y) * ce) / Y.shape[1])

    def geri(self, onbellek, Y):
        # MLP.geri dZ = A[-1] - Y kullanır; istenen dZ = w (a - y)
        A = list(onbellek["A"])
        A[-1] = Y + self._agirlik(Y) * (A[-1] - Y)
        return super().geri({**onbellek, "A": A}, Y)


class CokGorevliMLP(MLP):
    """Ortak gizli katmanlar, lineer regresyon başı (satır 0) ve softmax başı (satır 1..K).

    Kayıp = 1/(2m) Σ(ŷ - y)² + α · (1/m) Σ w[k] · CE.  Y = [hedef; one-hot sınıf].
    """

    def __init__(self, katmanlar, w, alfa=1.0, **ayar):
        super().__init__(katmanlar, cikis="lineer", **ayar)
        self.w, self.alfa = np.asarray(w, dtype=float), alfa

    def veri_kaybi(self, A, Y):
        m = Y.shape[1]
        p = np.clip(softmax(A[1:]), 1e-12, 1.0)
        ce = -np.sum((self.w @ Y[1:]) * np.sum(Y[1:] * np.log(p), axis=0)) / m
        return float(np.sum((A[0] - Y[0]) ** 2) / (2 * m) + self.alfa * ce)

    def geri(self, onbellek, Y):
        A = list(onbellek["A"])
        cikis = A[-1].copy()
        cikis[1:] = Y[1:] + self.alfa * (self.w @ Y[1:]) * (softmax(A[-1][1:]) - Y[1:])
        A[-1] = cikis
        return super().geri({**onbellek, "A": A}, Y)

    def sinif_tahmini(self, X):
        return np.argmax(self.tahmin(X)[1:], axis=0)
