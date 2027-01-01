"""Faz 5 (5A): sıfırdan NumPy ile MLP. Ders gösterimi (Hafta 3-6).

Gösterim:
    X    : (n[0], m)        örnekler SÜTUN
    Y    : (n[L], m)
    W[l] : (n[l-1], n[l])   b[l] : (n[l], 1)
    Z[l] = W[l].T @ A[l-1] + b[l],   A[l] = g[l](Z[l])
    pandas tablosu (m, n) biçimindedir; ağa X.T verilir.

Çıkış ve kayıp çiftleri (ikisinde de dZ[L] = A[L] - Y):
    cikis="lineer"  : L = 1/(2m) * toplam (ŷ - y)^2          (regresyon)
    cikis="sigmoid" : L = -1/m * toplam [y ln ŷ + (1-y) ln(1-ŷ)]
    cikis="step"    : yalnız ileri yayılım (Hafta 3 XOR örneği)
Dikkat: PyTorch nn.MSELoss'ta 1/2 yoktur; karşılaştırırken 0,5 ile çarpılır.

Kullanım (Ağ 2):
    ag = MLP([5, 16, 16, 1], tohum=42)
    gecmis = ag.egit(X_eg.T, y_eg[None, :], X_dog.T, y_dog[None, :],
                     optimizer="adam", eta=1e-3, batch=16, epoch=500, sabir=50)
    tahmin = ag.tahmin(X_test.T)[0]

Ölçekleme burada yapılmaz: StandardScaler yalnız eğitim satırlarında fit edilip
ağa ölçeklenmiş veri verilmelidir (veri sızıntısı olmaması için).
"""
import numpy as np


def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-np.clip(z, -500, 500)))


# ad -> (g(z), g'(z, a))
AKTIVASYONLAR = {
    "relu": (lambda z: np.maximum(0.0, z), lambda z, a: (z > 0).astype(float)),
    "tanh": (np.tanh, lambda z, a: 1.0 - a ** 2),
    "sigmoid": (sigmoid, lambda z, a: a * (1.0 - a)),
    "step": (lambda z: (z > 0).astype(float), None),  # türevi yok, eğitilemez
    "lineer": (lambda z: z, lambda z, a: np.ones_like(z)),
}
OPTIMIZERLAR = ("gd", "sgd", "momentum", "adam")


class MLP:
    def __init__(self, katmanlar, gizli="relu", cikis="lineer", ilklendirme=None,
                 dropout=0.0, l2=0.0, tohum=42):
        """katmanlar   : [n[0], n[1], ..., n[L]], örn. [5, 16, 16, 1]
        ilklendirme : "he", "xavier", "sifir"; None ise ReLU için He, diğerleri Xavier
        dropout     : gizli nöronun eğitimde kapatılma olasılığı p
        l2          : λ; kayba (λ/2) * toplam W^2 eklenir, bias cezalanmaz
        """
        if len(katmanlar) < 2:
            raise ValueError("en az giriş ve çıkış katmanı gerekli")
        if cikis not in ("lineer", "sigmoid", "step"):
            raise ValueError("cikis: lineer, sigmoid veya step")
        if gizli not in AKTIVASYONLAR:
            raise ValueError(f"bilinmeyen aktivasyon: {gizli}")
        if not 0.0 <= dropout < 1.0:
            raise ValueError("dropout [0, 1) aralığında olmalı")
        self.katmanlar = list(katmanlar)
        self.L = len(katmanlar) - 1
        self.gizli, self.cikis = gizli, cikis
        self.dropout, self.l2 = dropout, l2
        self.rng = np.random.default_rng(tohum)
        ilklendirme = ilklendirme or ("he" if gizli == "relu" else "xavier")
        self.W, self.b = [], []
        for n_once, n in zip(katmanlar[:-1], katmanlar[1:]):
            if ilklendirme == "he":
                W = self.rng.standard_normal((n_once, n)) * np.sqrt(2.0 / n_once)
            elif ilklendirme == "xavier":
                W = self.rng.standard_normal((n_once, n)) * np.sqrt(2.0 / (n_once + n))
            elif ilklendirme == "sifir":
                W = np.zeros((n_once, n))
            else:
                raise ValueError("ilklendirme: he, xavier veya sifir")
            self.W.append(W)
            self.b.append(np.zeros((n, 1)))

    def parametre_sayisi(self):
        return sum(p.size for p in self.W + self.b)

    def agirlik_ver(self, W, b):
        """Ağırlıkları elle yükler (ders örnekleri, PyTorch ile aynı başlangıç)."""
        for l in range(self.L):
            Wl, bl = np.array(W[l], dtype=float), np.array(b[l], dtype=float)
            assert Wl.shape == self.W[l].shape, f"W[{l + 1}] şekli {Wl.shape}"
            assert bl.shape == self.b[l].shape, f"b[{l + 1}] şekli {bl.shape}"
            self.W[l], self.b[l] = Wl, bl

    def ileri(self, X, egitim=False):
        """Ŷ ve geri yayılım için ara değerleri döndürür."""
        A = np.asarray(X, dtype=float)
        assert A.ndim == 2 and A.shape[0] == self.katmanlar[0], \
            f"X şekli (n[0]={self.katmanlar[0]}, m) olmalı, gelen {A.shape}"
        m = A.shape[1]
        onbellek = {"A": [A], "Z": [], "maske": []}
        for l in range(self.L):
            son = l == self.L - 1
            Z = self.W[l].T @ A + self.b[l]
            assert Z.shape == (self.katmanlar[l + 1], m)
            A = AKTIVASYONLAR[self.cikis if son else self.gizli][0](Z)
            maske = None
            if egitim and self.dropout > 0 and not son:
                # ters (inverted) dropout: tahminde ayrıca ölçekleme gerekmez
                maske = (self.rng.random(A.shape) >= self.dropout) / (1 - self.dropout)
                A = A * maske
            onbellek["Z"].append(Z)
            onbellek["A"].append(A)
            onbellek["maske"].append(maske)
        return A, onbellek

    def tahmin(self, X):
        return self.ileri(X)[0]

    def veri_kaybi(self, Y_tahmin, Y):
        """L2 cezası hariç kayıp (eğitim ve doğrulama eğrileri karşılaştırılabilsin)."""
        assert Y_tahmin.shape == Y.shape, f"ŷ {Y_tahmin.shape}, y {Y.shape}"
        m = Y.shape[1]
        if self.cikis == "sigmoid":
            a = np.clip(Y_tahmin, 1e-12, 1 - 1e-12)
            return float(-np.sum(Y * np.log(a) + (1 - Y) * np.log(1 - a)) / m)
        return float(np.sum((Y_tahmin - Y) ** 2) / (2 * m))

    def l2_cezasi(self):
        return 0.5 * self.l2 * sum(float(np.sum(W ** 2)) for W in self.W)

    def geri(self, onbellek, Y):
        """Geri yayılım: her katman için dW[l] ve db[l]."""
        if self.cikis == "step" or self.gizli == "step":
            raise ValueError("step aktivasyonunun türevi yok, eğitilemez")
        A, Z = onbellek["A"], onbellek["Z"]
        m = Y.shape[1]
        assert A[-1].shape == Y.shape, f"ŷ {A[-1].shape}, y {Y.shape}"
        dW, db = [None] * self.L, [None] * self.L
        dZ = A[-1] - Y
        for l in range(self.L - 1, -1, -1):
            dW[l] = A[l] @ dZ.T / m + self.l2 * self.W[l]
            db[l] = dZ.sum(axis=1, keepdims=True) / m
            assert dW[l].shape == self.W[l].shape
            assert db[l].shape == self.b[l].shape
            if l > 0:
                dA = self.W[l] @ dZ
                if onbellek["maske"][l - 1] is not None:
                    dA = dA * onbellek["maske"][l - 1]
                g, turev = AKTIVASYONLAR[self.gizli]
                dZ = dA * turev(Z[l - 1], g(Z[l - 1]))
        return dW, db

    def egit(self, X, Y, X_dog=None, Y_dog=None, optimizer="adam", eta=1e-3,
             batch=None, epoch=1000, beta=0.9, beta1=0.9, beta2=0.999,
             sabir=None, takvim=None, kirpma=None, girdi_gurultu=None,
             karistir=True):
        """Eğitir ve epoch başına geçmiş döndürür.

        optimizer : "gd" (her zaman tam batch), "sgd", "momentum", "adam"
        batch     : mini-batch boyu; None ise tam batch
        sabir     : erken durdurma; doğrulama kaybı bu kadar epoch iyileşmezse
                    durur ve en iyi epoch'un ağırlıkları geri yüklenir
        takvim    : f(epoch, eta) -> o epoch'un öğrenme oranı; None ise sabit
        kirpma    : gradyanın toplam normu bu değeri aşarsa küçültülür
        girdi_gurultu : (n[0], 1) standart sapmalar (ölçeklenmiş birimde);
                    her mini-batch'e Gauss gürültüsü eklenir
        karistir  : her epoch'ta satır sırası karıştırılsın mı
        """
        if optimizer not in OPTIMIZERLAR:
            raise ValueError(f"optimizer {OPTIMIZERLAR} içinden olmalı")
        X, Y = np.asarray(X, dtype=float), np.asarray(Y, dtype=float)
        assert X.ndim == 2 and Y.ndim == 2 and X.shape[1] == Y.shape[1], \
            f"X {X.shape} ve Y {Y.shape} sütun sayıları aynı olmalı"
        dogrulama_var = X_dog is not None
        if sabir is not None and not dogrulama_var:
            raise ValueError("erken durdurma için doğrulama verisi gerekli")
        m = X.shape[1]
        batch = m if (batch is None or optimizer == "gd") else min(batch, m)
        parametreler = self.W + self.b  # aynı diziler yerinde güncellenir
        hiz = [np.zeros_like(p) for p in parametreler]
        kare = [np.zeros_like(p) for p in parametreler]
        t = 0
        gecmis = {"egitim": [], "dogrulama": [], "eta": [], "grad_norm": [],
                  "en_iyi_epoch": None}
        en_iyi, en_iyi_agirlik, bekleme = np.inf, None, 0

        for e in range(epoch):
            oran = eta if takvim is None else takvim(e, eta)
            sira = self.rng.permutation(m) if karistir else np.arange(m)
            normlar = np.zeros(self.L)
            adim = 0
            for bas in range(0, m, batch):
                idx = sira[bas:bas + batch]
                Xb = X[:, idx]
                if girdi_gurultu is not None:
                    Xb = Xb + self.rng.standard_normal(Xb.shape) * girdi_gurultu
                _, onbellek = self.ileri(Xb, egitim=True)
                dW, db = self.geri(onbellek, Y[:, idx])
                normlar += [np.linalg.norm(g) for g in dW]
                adim += 1
                gradyanlar = dW + db
                if kirpma is not None:
                    toplam = np.sqrt(sum(np.sum(g ** 2) for g in gradyanlar))
                    if toplam > kirpma:
                        gradyanlar = [g * (kirpma / toplam) for g in gradyanlar]
                t += 1
                for i, (p, g) in enumerate(zip(parametreler, gradyanlar)):
                    if optimizer in ("gd", "sgd"):
                        p -= oran * g
                    elif optimizer == "momentum":
                        hiz[i] = beta * hiz[i] + g
                        p -= oran * hiz[i]
                    else:  # adam
                        hiz[i] = beta1 * hiz[i] + (1 - beta1) * g
                        kare[i] = beta2 * kare[i] + (1 - beta2) * g ** 2
                        m_h = hiz[i] / (1 - beta1 ** t)
                        v_h = kare[i] / (1 - beta2 ** t)
                        p -= oran * m_h / (np.sqrt(v_h) + 1e-8)

            gecmis["egitim"].append(self.veri_kaybi(self.tahmin(X), Y))
            gecmis["eta"].append(oran)
            gecmis["grad_norm"].append(normlar / adim)
            if dogrulama_var:
                kayip = self.veri_kaybi(self.tahmin(X_dog), np.asarray(Y_dog, dtype=float))
                gecmis["dogrulama"].append(kayip)
                if kayip < en_iyi:
                    en_iyi, bekleme = kayip, 0
                    gecmis["en_iyi_epoch"] = e
                    en_iyi_agirlik = [p.copy() for p in parametreler]
                else:
                    bekleme += 1
                    if sabir is not None and bekleme >= sabir:
                        break

        if sabir is not None and en_iyi_agirlik is not None:
            for p, iyi in zip(parametreler, en_iyi_agirlik):
                p[...] = iyi
        return gecmis


def gradyan_kontrolu(ag, X, Y, h=1e-5):
    """Sayısal (her ağırlığı ayrı oynat) ve analitik gradyanın bağıl farkı."""
    X, Y = np.asarray(X, dtype=float), np.asarray(Y, dtype=float)
    dW, db = ag.geri(ag.ileri(X)[1], Y)
    analitik = np.concatenate([g.ravel() for g in dW + db])
    sayisal = []
    for p in ag.W + ag.b:
        for i in np.ndindex(p.shape):
            eski = p[i]
            p[i] = eski + h
            arti = ag.veri_kaybi(ag.tahmin(X), Y) + ag.l2_cezasi()
            p[i] = eski - h
            eksi = ag.veri_kaybi(ag.tahmin(X), Y) + ag.l2_cezasi()
            p[i] = eski
            sayisal.append((arti - eksi) / (2 * h))
    sayisal = np.array(sayisal)
    return float(np.linalg.norm(analitik - sayisal)
                 / (np.linalg.norm(analitik) + np.linalg.norm(sayisal)))
