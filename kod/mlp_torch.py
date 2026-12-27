"""Faz 5 (5G): PyTorch ile MLP. Ders Hafta 6: nn.Module, nn.Linear, DataLoader,
train/eval, state_dict.

mlp_numpy.MLP ile aynı kurucu, aynı egit() çağrısı ve aynı veri düzeni:
    X : (n[0], m)   örnekler SÜTUN,   Y : (n[L], m)
İçeride torch'un (m, n) düzenine çevrilir. Yalnız CPU kullanılır.

Kullanım (Ağ 2):
    ag = TorchMLP([5, 16, 16, 1], tohum=42)
    gecmis = ag.egit(X_eg.T, y_eg[None, :], X_dog.T, y_dog[None, :],
                     optimizer="adam", eta=1e-3, batch=16, epoch=500, sabir=50)
    tahmin = ag.tahmin(X_test.T)[0]

Kayıp mlp_numpy ile aynıdır: L = 1/(2m) * toplam (ŷ - y)^2. nn.MSELoss'ta 1/2
YOKTUR; tek çıkışta L = 0,5 * nn.MSELoss. L2 cezası (λ/2) * toplam W^2 kayba elle
eklenir. Optimizer'ın weight_decay'i kullanılmaz: o bias'ı da cezalandırır.

NumPy sürümünden farklar:
    - Gradyanları autograd hesaplar (loss.backward()), elle geri yayılım yoktur.
    - nn.Linear.weight (n_out, n_in) biçimindedir, W[l]'nin transpozudur.
      agirlik_ver ve agirliklari_al dönüşümü yapar.
    - Rastgele sayı üreteçleri farklıdır: aynı tohum iki sınıfta farklı başlangıç
      ağırlığı verir. Karşılaştırmak için agirlik_ver kullanılır.
    - Varsayılan dtype float32'dir (NumPy float64); tutarlılık testleri float64 ister.
    - clip_grad_norm_ paydaya 1e-6 ekler, kırpmada çok küçük bir fark oluşur.
    - Dropout maskesi torch'un genel üretecinden gelir (kurucuda tohumlanır).
      Tekrarlanabilirlik için ağ kurulduktan hemen sonra eğitilmeli, araya başka
      bir ağ girmemelidir. Karıştırma ve girdi gürültüsü ağın kendi üretecindendir.

Ölçekleme burada yapılmaz: StandardScaler yalnız eğitim satırlarında fit edilir.
"""
import numpy as np
import torch
from torch import nn
from torch.utils.data import (BatchSampler, DataLoader, RandomSampler,
                              SequentialSampler, TensorDataset)

# mlp_numpy.AKTIVASYONLAR ile aynı adlar
AKTIVASYONLAR = {
    "relu": torch.relu,
    "tanh": torch.tanh,
    "sigmoid": torch.sigmoid,
    "step": lambda z: (z > 0).to(z.dtype),  # türevi yok, eğitilemez
    "lineer": lambda z: z,
}
OPTIMIZERLAR = ("gd", "sgd", "momentum", "adam")
DTYPELAR = {"float32": torch.float32, "float64": torch.float64}


class TorchMLP(nn.Module):
    def __init__(self, katmanlar, gizli="relu", cikis="lineer", ilklendirme=None,
                 dropout=0.0, l2=0.0, tohum=42, dtype="float32"):
        """Parametreler mlp_numpy.MLP ile aynı; ek olarak dtype: "float32" veya "float64"."""
        super().__init__()
        if len(katmanlar) < 2:
            raise ValueError("en az giriş ve çıkış katmanı gerekli")
        if cikis not in ("lineer", "sigmoid", "step"):
            raise ValueError("cikis: lineer, sigmoid veya step")
        if gizli not in AKTIVASYONLAR:
            raise ValueError(f"bilinmeyen aktivasyon: {gizli}")
        if not 0.0 <= dropout < 1.0:
            raise ValueError("dropout [0, 1) aralığında olmalı")
        if dtype not in DTYPELAR:
            raise ValueError(f"dtype {tuple(DTYPELAR)} içinden olmalı")
        self.katmanlar = list(katmanlar)
        self.L = len(katmanlar) - 1
        self.gizli, self.cikis = gizli, cikis
        self.l2 = l2
        self.dtype = DTYPELAR[dtype]

        torch.manual_seed(tohum)
        self.uretec = torch.Generator().manual_seed(tohum)
        self.dogrusal = nn.ModuleList(
            nn.Linear(n_once, n, dtype=self.dtype)
            for n_once, n in zip(katmanlar[:-1], katmanlar[1:]))
        self.birak = nn.Dropout(dropout)  # ters dropout, yalnız train() modunda açık

        ilklendirme = ilklendirme or ("he" if gizli == "relu" else "xavier")
        for katman in self.dogrusal:
            n_once, n = katman.in_features, katman.out_features
            if ilklendirme == "he":
                nn.init.normal_(katman.weight, std=np.sqrt(2.0 / n_once))
            elif ilklendirme == "xavier":
                nn.init.normal_(katman.weight, std=np.sqrt(2.0 / (n_once + n)))
            elif ilklendirme == "sifir":
                nn.init.zeros_(katman.weight)
            else:
                raise ValueError("ilklendirme: he, xavier veya sifir")
            nn.init.zeros_(katman.bias)

    def parametre_sayisi(self):
        return sum(p.numel() for p in self.parameters())

    def agirlik_ver(self, W, b):
        """Ağırlıkları mlp_numpy biçiminde yükler: W[l] (n_in, n_out), b[l] (n_out, 1)."""
        with torch.no_grad():
            for l, katman in enumerate(self.dogrusal):
                Wl, bl = np.array(W[l], dtype=float), np.array(b[l], dtype=float)
                n_once, n = katman.in_features, katman.out_features
                assert Wl.shape == (n_once, n), f"W[{l + 1}] şekli {Wl.shape}"
                assert bl.shape == (n, 1), f"b[{l + 1}] şekli {bl.shape}"
                katman.weight.copy_(torch.from_numpy(Wl.T))
                katman.bias.copy_(torch.from_numpy(bl[:, 0]))

    def agirliklari_al(self):
        """W, b listeleri, mlp_numpy biçiminde (kopya)."""
        W = [k.weight.detach().numpy().T.copy() for k in self.dogrusal]
        b = [k.bias.detach().numpy()[:, None].copy() for k in self.dogrusal]
        return W, b

    def _son_z(self, x):
        """Çıkış aktivasyonundan önceki Z[L]; x (m, n[0]) biçiminde."""
        for katman in self.dogrusal[:-1]:
            x = self.birak(AKTIVASYONLAR[self.gizli](katman(x)))
        return self.dogrusal[-1](x)

    def forward(self, x):
        """Torch düzeninde ileri yayılım: (m, n[0]) -> (m, n[L])."""
        return AKTIVASYONLAR[self.cikis](self._son_z(x))

    def _tensor(self, dizi):
        """(n, m) numpy -> (m, n) tensör."""
        dizi = np.asarray(dizi, dtype=float)
        assert dizi.ndim == 2, f"dizi (n, m) olmalı, gelen {dizi.shape}"
        return torch.tensor(dizi.T, dtype=self.dtype)

    def _girdi(self, X):
        x = self._tensor(X)
        assert x.shape[1] == self.katmanlar[0], \
            f"X şekli (n[0]={self.katmanlar[0]}, m) olmalı, gelen {tuple(x.T.shape)}"
        return x

    def tahmin(self, X):
        """(n[0], m) -> (n[L], m) numpy dizisi. Dropout kapalı."""
        self.eval()
        with torch.no_grad():
            return self(self._girdi(X)).numpy().T

    def _kayip(self, z, y):
        """L2 hariç kayıp, Z[L] üzerinden (sigmoid'de dZ[L] = A[L] - Y tam sağlanır)."""
        m = y.shape[0]
        if self.cikis == "sigmoid":
            return nn.functional.binary_cross_entropy_with_logits(z, y, reduction="sum") / m
        return ((AKTIVASYONLAR[self.cikis](z) - y) ** 2).sum() / (2 * m)

    def veri_kaybi(self, Y_tahmin, Y):
        """L2 cezası hariç kayıp; mlp_numpy.veri_kaybi ile aynı imza ve düzen."""
        a, y = np.asarray(Y_tahmin, dtype=float), np.asarray(Y, dtype=float)
        assert a.shape == y.shape, f"ŷ {a.shape}, y {y.shape}"
        m = y.shape[1]
        if self.cikis == "sigmoid":
            a = np.clip(a, 1e-12, 1 - 1e-12)
            return float(-np.sum(y * np.log(a) + (1 - y) * np.log(1 - a)) / m)
        return float(np.sum((a - y) ** 2) / (2 * m))

    def l2_cezasi(self):
        """(λ/2) * toplam W^2; bias cezalanmaz."""
        return 0.5 * self.l2 * sum((k.weight ** 2).sum() for k in self.dogrusal)

    def _degerlendir(self, x, y):
        self.eval()
        with torch.no_grad():
            return self._kayip(self._son_z(x), y).item()

    def egit(self, X, Y, X_dog=None, Y_dog=None, optimizer="adam", eta=1e-3,
             batch=None, epoch=1000, beta=0.9, beta1=0.9, beta2=0.999,
             sabir=None, takvim=None, kirpma=None, girdi_gurultu=None,
             karistir=True):
        """Eğitir ve epoch başına geçmiş döndürür. Anlamlar mlp_numpy.MLP.egit ile aynı."""
        if optimizer not in OPTIMIZERLAR:
            raise ValueError(f"optimizer {OPTIMIZERLAR} içinden olmalı")
        if self.cikis == "step" or self.gizli == "step":
            raise ValueError("step aktivasyonunun türevi yok, eğitilemez")
        x, y = self._girdi(X), self._tensor(Y)
        assert x.shape[0] == y.shape[0], "X ve Y sütun sayıları aynı olmalı"
        assert y.shape[1] == self.katmanlar[-1], f"Y şekli {tuple(y.T.shape)}"
        dogrulama_var = X_dog is not None
        if sabir is not None and not dogrulama_var:
            raise ValueError("erken durdurma için doğrulama verisi gerekli")
        if dogrulama_var:
            x_dog, y_dog = self._girdi(X_dog), self._tensor(Y_dog)
            assert y_dog.shape == (x_dog.shape[0], y.shape[1]), "X_dog ve Y_dog uyumsuz"
        if girdi_gurultu is not None:  # (n[0], 1) -> (1, n[0])
            girdi_gurultu = torch.tensor(np.asarray(girdi_gurultu, dtype=float).T,
                                         dtype=self.dtype)

        m = x.shape[0]
        batch = m if (batch is None or optimizer == "gd") else min(batch, m)
        veri = TensorDataset(x, y)
        sira = RandomSampler(veri, generator=self.uretec) if karistir \
            else SequentialSampler(veri)
        # batch_size=None: her mini-batch tek indekslemeyle alınır (örnek örnek değil)
        yukleyici = DataLoader(veri, sampler=BatchSampler(sira, batch, drop_last=False),
                               batch_size=None, generator=self.uretec)

        if optimizer == "adam":
            opt = torch.optim.Adam(self.parameters(), lr=eta, betas=(beta1, beta2), eps=1e-8)
        else:
            opt = torch.optim.SGD(self.parameters(), lr=eta,
                                  momentum=beta if optimizer == "momentum" else 0.0)
        gecmis = {"egitim": [], "dogrulama": [], "eta": [], "grad_norm": [],
                  "en_iyi_epoch": None}
        en_iyi, en_iyi_durum, bekleme = np.inf, None, 0

        for e in range(epoch):
            oran = eta if takvim is None else takvim(e, eta)
            for grup in opt.param_groups:
                grup["lr"] = oran
            normlar = np.zeros(self.L)
            adim = 0
            self.train()
            for xb, yb in yukleyici:
                if girdi_gurultu is not None:
                    xb = xb + girdi_gurultu * torch.randn(
                        xb.shape, generator=self.uretec, dtype=self.dtype)
                kayip = self._kayip(self._son_z(xb), yb)
                if self.l2 > 0:
                    kayip = kayip + self.l2_cezasi()
                opt.zero_grad()
                kayip.backward()
                normlar += [k.weight.grad.norm().item() for k in self.dogrusal]
                adim += 1
                if kirpma is not None:
                    nn.utils.clip_grad_norm_(self.parameters(), kirpma)
                opt.step()

            gecmis["egitim"].append(self._degerlendir(x, y))
            gecmis["eta"].append(oran)
            gecmis["grad_norm"].append(normlar / adim)
            if dogrulama_var:
                kayip_dog = self._degerlendir(x_dog, y_dog)
                gecmis["dogrulama"].append(kayip_dog)
                if kayip_dog < en_iyi:
                    en_iyi, bekleme = kayip_dog, 0
                    gecmis["en_iyi_epoch"] = e
                    en_iyi_durum = {ad: p.clone() for ad, p in self.state_dict().items()}
                else:
                    bekleme += 1
                    if sabir is not None and bekleme >= sabir:
                        break

        if sabir is not None and en_iyi_durum is not None:
            self.load_state_dict(en_iyi_durum)
        return gecmis
