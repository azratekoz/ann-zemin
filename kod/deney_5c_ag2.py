"""Faz 5 (5C): Ağ 2 mimari ve ilklendirme deneyleri, NumPy MLP.

Çalıştırma: python kod/deney_5c_ag2.py          (tam: 500 epoch, tohum 42-46)
            python kod/deney_5c_ag2.py --hizli  (yalnız kodun çalıştığını dener)

Arama uzayı: 1-3 gizli katman x genişlik 8/16/32/64 x ReLU+He / tanh+Xavier
(24 aday). Rastgele arama: 12 aday (tohum 42) ve yol haritasındaki iki
referans mimari. Optimizer 5B'den: Adam, η = 0,01, batch 16. Erken durdurma
yok (5D). Dış test katı kullanılmaz; bölmeler 5B ile aynıdır.
Seçim ölçütü: son 50 epoch'un ortalama iç doğrulama kaybı (tek bir şanslı
epoch yerine), kat ve tohumlar üzerinden medyan.

Çıktı: sonuclar/mlp_ag2_5c.csv, mlp_ag2_5c_kayip.csv.gz, mlp_ag2_5c_*.png,
       veri/islenmis/kontrol_mlp_ag2_5c.md
"""
import platform
import sys
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import sklearn

sys.path.insert(0, str(Path(__file__).resolve().parent))
from deney_5b_ag2 import HIZLI, KOK, veri_bolmeleri  # noqa: E402
from mlp_numpy import MLP  # noqa: E402

EPOCH = 20 if HIZLI else 500
SON = 5 if HIZLI else 50
ETA, BATCH = 1e-2, 16
KOK_CIKTI = Path("/tmp/5c_hizli") if HIZLI else KOK
REFERANSLAR = [(2, 16, "relu"), (2, 32, "relu")]


def adaylar():
    uzay = [(k, g, a) for k in (1, 2, 3) for g in (8, 16, 32, 64) for a in ("relu", "tanh")]
    secim = np.random.default_rng(42).choice(len(uzay), size=12, replace=False)
    secilen = [uzay[i] for i in sorted(secim)]
    return secilen + [r for r in REFERANSLAR if r not in secilen]


def calistir(bolmeler, ayar, katmanlar, gizli, ilklendirme=None, epoch=EPOCH):
    egriler, ozet = [], []
    for kat, tohum, X, y, Xd, yd in bolmeler:
        ag = MLP(katmanlar, gizli=gizli, ilklendirme=ilklendirme, tohum=tohum)
        bas = time.perf_counter()
        g = ag.egit(X, y, Xd, yd, optimizer="adam", eta=ETA, batch=BATCH, epoch=epoch)
        e, d = np.array(g["egitim"]), np.array(g["dogrulama"])
        egriler.append(pd.DataFrame({"ayar": ayar, "kat": kat, "tohum": tohum,
                                     "epoch": np.arange(1, epoch + 1),
                                     "egitim": e, "dogrulama": d}))
        ozet.append({"egitim_son": e[-SON:].mean(), "dogrulama_son": d[-SON:].mean(),
                     "en_iyi_dogrulama": d.min(), "en_iyi_epoch": d.argmin() + 1,
                     "egitim_satiri": X.shape[1], "sure_s": time.perf_counter() - bas,
                     "maks_agirlik": max(np.abs(W).max() for W in ag.W)})
    medyan = pd.DataFrame(ozet).median()
    p = ag.parametre_sayisi()
    satir = {"ayar": ayar, "gizli_katman": len(katmanlar) - 2, "genislik": katmanlar[1],
             "aktivasyon": gizli, "ilklendirme": ilklendirme or ("he" if gizli == "relu" else "xavier"),
             "parametre": p, "parametre_orani": p / medyan["egitim_satiri"],
             "epoch": epoch, "n_calisma": len(ozet), **medyan.to_dict()}
    print(f"{ayar:20s} parametre {p:5d}  eğitim {satir['egitim_son']:.4f}  "
          f"doğrulama {satir['dogrulama_son']:.3f}", flush=True)
    return satir, pd.concat(egriler, ignore_index=True)


def main():
    (KOK_CIKTI / "sonuclar").mkdir(parents=True, exist_ok=True)
    (KOK_CIKTI / "veri" / "islenmis").mkdir(parents=True, exist_ok=True)
    basla = time.perf_counter()
    b = veri_bolmeleri()
    satirlar, kayiplar = [], []
    isler = [(f"{a} {'-'.join([str(g)] * k)}", [5] + [g] * k + [1], a, None)
             for k, g, a in adaylar()]
    # simetri örneği: tüm ağırlıklar sıfır
    isler.append(("sifir relu 16-16", [5, 16, 16, 1], "relu", "sifir"))
    for is_ in isler:
        s, t = calistir(b, *is_)
        satirlar.append(s)
        kayiplar.append(t)

    ozet = pd.DataFrame(satirlar)
    kayip = pd.concat(kayiplar, ignore_index=True)
    ozet.round(5).to_csv(KOK_CIKTI / "sonuclar" / "mlp_ag2_5c.csv", index=False)
    kayip.to_csv(KOK_CIKTI / "sonuclar" / "mlp_ag2_5c_kayip.csv.gz", index=False,
                 float_format="%.5g")
    arama = ozet[ozet.ilklendirme != "sifir"].sort_values("dogrulama_son")

    fig, eksen = plt.subplots(figsize=(9, 6))
    renk = arama.aktivasyon.map({"relu": "tab:blue", "tanh": "tab:orange"})
    eksen.barh(arama.ayar, arama.dogrulama_son, color=renk)
    eksen.invert_yaxis()
    eksen.set(xlabel="iç doğrulama kaybı (son 50 epoch ort., medyan)",
              title="Mimari araması (üstteki en iyi)")
    fig.tight_layout()
    fig.savefig(KOK_CIKTI / "sonuclar" / "mlp_ag2_5c_siralama.png", dpi=150)
    plt.close(fig)

    # en iyi üç, en kötü bir ve sıfır ilklendirme eğrileri
    ayarlar = list(arama.ayar[:3]) + [arama.ayar.iloc[-1], "sifir relu 16-16"]
    fig, eksenler = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
    for ayar in ayarlar:
        med = kayip[kayip.ayar == ayar].groupby("epoch")[["egitim", "dogrulama"]].median()
        for eksen, sutun in zip(eksenler, ("egitim", "dogrulama")):
            eksen.plot(med.index, med[sutun], label=ayar)
    for eksen, isim in zip(eksenler, ("iç eğitim", "iç doğrulama")):
        eksen.set(title=isim, xlabel="epoch", yscale="log")
    eksenler[0].legend()
    fig.tight_layout()
    fig.savefig(KOK_CIKTI / "sonuclar" / "mlp_ag2_5c_egriler.png", dpi=150)
    plt.close(fig)

    (KOK_CIKTI / "veri" / "islenmis" / "kontrol_mlp_ag2_5c.md").write_text(f"""# Kontrol notu: Ağ 2 MLP, 5C mimari ve ilklendirme

Betik: `kod/deney_5c_ag2.py`. Adam, η = {ETA}, batch {BATCH}, {EPOCH} epoch, erken durdurma yok.
Rastgele arama: 24 adaydan 12'si (tohum 42) ve iki referans mimari; ayrıca sıfır ilklendirme.
Tohumlar {sorted({x[1] for x in b})}, 5 dış kat, yayın bazlı iç doğrulama. Dış test katı kullanılmadı.
Ölçüt: son {SON} epoch'un ortalama iç doğrulama kaybı, kat ve tohumlar üzerinden medyan.
`parametre_orani` = parametre sayısı / iç eğitim satırı (medyan).

Ortam: Python {platform.python_version()}, numpy {np.__version__}, pandas {pd.__version__}, \
scikit-learn {sklearn.__version__}, matplotlib {matplotlib.__version__}, {platform.platform()}.
Toplam süre: {time.perf_counter() - basla:.0f} s.
""", encoding="utf-8")
    print(f"\nBitti: {KOK_CIKTI}  ({time.perf_counter() - basla:.0f} s)")


if __name__ == "__main__":
    main()
