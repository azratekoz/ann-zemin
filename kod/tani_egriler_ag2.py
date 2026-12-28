"""Faz 5 Kisi 3 (5E): Ag 2 ogrenme egrilerinin tanisi (eksik / asiri / iyi / kararsiz).

Calistirma: python kod/tani_egriler_ag2.py
Girdi: sonuclar/mlp_ag2_5b_kayip.csv.gz, _5c_, _5d_ (Kisi 1'in 500 epoch'luk egrileri,
erken durdurmasiz). Yeni egitim yok.

Kurallar (her ayar, kat, tohum egrisi icin sirayla; esikler ozet tablo gorulduKTEN
sonra secildi, onceden kilitlenmedi):
  1. kararsiz: kayip sonsuz/NaN ya da egitim kaybi bir epoch'ta hem >1,5 kat hem >0,1 mutlak
     artmis olan epoch sayisi >= 3. (1,5: deney_5b_ag2.py SIGRAMA. Yalniz oran kurali ilk
     denemede mini-batch gurultusunu (kayip ~0,002 iken 0,003) sicrama saydi; mutlak 0,1
     esigi, normal tanh 32-32 kosularinin en buyuk artisi 0,056 oldugu gorulduktan sonra eklendi.)
  2. eksik:    son epoch egitim kaybi > 0,25 (hedef standartlastirildi, 1,0 = hic ogrenmemek)
  3. asiri:    son dogrulama kaybi > 1,25 x en iyi dogrulama kaybi
  4. iyi:      digerleri
"asiri" etiketi 500 epoch'luk tam egri icindir; degerlendirmedeki erken durdurma
(sabir 50) bunu engeller.
Cikti: sonuclar/mlp_ag2_tani.csv
"""
import platform
from pathlib import Path

import numpy as np
import pandas as pd

KOK = Path(__file__).resolve().parent.parent
SIGRAMA, SICRAMA_ADET, SICRAMA_MUTLAK = 1.5, 3, 0.1
EKSIK_ESIK, ASIRI_ORAN = 0.25, 1.25
DOSYALAR = {"5b": ["deney", "ayar"], "5c": ["ayar"], "5d": ["mimari", "ayar"]}
SIRA = ["iyi", "asiri", "eksik", "kararsiz"]


def tani(egitim, dogrulama):
    artis = egitim[1:] - egitim[:-1]
    sicrama = int(((egitim[1:] > SIGRAMA * egitim[:-1]) & (artis > SICRAMA_MUTLAK)).sum())
    if not (np.isfinite(egitim).all() and np.isfinite(dogrulama).all()) or sicrama >= SICRAMA_ADET:
        return "kararsiz", sicrama
    if egitim[-1] > EKSIK_ESIK:
        return "eksik", sicrama
    if dogrulama[-1] > ASIRI_ORAN * dogrulama.min():
        return "asiri", sicrama
    return "iyi", sicrama


def main():
    parcalar = []
    for ad, anahtar in DOSYALAR.items():
        df = pd.read_csv(KOK / "sonuclar" / f"mlp_ag2_{ad}_kayip.csv.gz")
        satirlar = []
        for k, g in df.groupby(anahtar + ["kat", "tohum"], sort=False):
            g = g.sort_values("epoch")
            e, d = g.egitim.to_numpy(float), g.dogrulama.to_numpy(float)
            t, s = tani(e, d)
            satirlar.append({**dict(zip(anahtar, k[:len(anahtar)])), "tani": t, "sicrama": s,
                             "son_egitim": e[-1], "son_dogrulama": d[-1],
                             "en_iyi_dogrulama": np.nanmin(d), "en_iyi_epoch": int(np.nanargmin(d)) + 1})
        r = pd.DataFrame(satirlar)
        ozet = r.groupby(anahtar, sort=False).agg(
            n_calisma=("tani", "size"),
            son_egitim=("son_egitim", "median"), son_dogrulama=("son_dogrulama", "median"),
            en_iyi_dogrulama=("en_iyi_dogrulama", "median"), en_iyi_epoch=("en_iyi_epoch", "median"))
        for t in SIRA:
            ozet[t] = r[r.tani == t].groupby(anahtar, sort=False).size().reindex(ozet.index).fillna(0).astype(int)
        ozet = ozet.reset_index()
        ozet.insert(0, "kaynak", ad)
        parcalar.append(ozet)
    tablo = pd.concat(parcalar, ignore_index=True)
    tablo.round(5).to_csv(KOK / "sonuclar" / "mlp_ag2_tani.csv", index=False)
    with pd.option_context("display.width", 250, "display.max_rows", 200, "display.max_columns", 30):
        print(tablo.round(4).to_string(index=False))
    print("\nToplam egri:", int(tablo.n_calisma.sum()), "| Python", platform.python_version(),
          "| numpy", np.__version__, "| pandas", pd.__version__)


if __name__ == "__main__":
    main()
