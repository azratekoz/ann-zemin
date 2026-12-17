"""Taipei icin saha bazli 5 katli bolme (fold).

Bir sahanin tum sondaj ve satirlari ayni kata girer. 13 saha, 5 kat, kat
basina 2 veya 3 saha (3+3+3+2+2). Seed 42 ile rastgele atamalar denenir,
iki olcut birlikte en iyilenir:
  a. kat satir sayisinin ortalamaya (580 / 5) gore sapmasi,
  b. kat iri oraninin genel iri orana yakinligi (USCS bos satirlar haric).
Kisit: her katta iri satir >= 10. Kisit gevsetilmez, bulunamazsa hata verir.

Skor = toplam_k [ ((n_k - n_ort) / n_ort)^2 + ((r_k - r_genel) / r_genel)^2 ]
(kucuk iyi).
"""

import random
from pathlib import Path

import pandas as pd

KOK = Path(__file__).resolve().parents[1]
BOLME_CSV = KOK / "veri" / "islenmis" / "bolme_taipei.csv"

SEED = 42
DENEME = 50000
KAT_SAYISI = 5
KAT_BOYUTLARI = [3, 3, 3, 2, 2]
EN_AZ_IRI = 10


def saha_tablosu(df):
    """Saha basina satir, sondaj, iri, ince, uscs_bos sayilari."""
    g = df.groupby("saha")
    t = pd.DataFrame({
        "satir_sayisi": g.size(),
        "sondaj_sayisi": g.sondaj.nunique(),
        "iri_sayisi": g.iri_ince.apply(lambda s: int((s == "iri").sum())),
        "ince_sayisi": g.iri_ince.apply(lambda s: int((s == "ince").sum())),
        "uscs_bos_sayisi": g.uscs.apply(lambda s: int(s.isna().sum())),
    })
    return t


def _skor(katlar, t, n_ort, r_genel):
    toplam = 0.0
    for sahalar in katlar:
        n = t.satir_sayisi[sahalar].sum()
        iri = t.iri_sayisi[sahalar].sum()
        ince = t.ince_sayisi[sahalar].sum()
        if iri < EN_AZ_IRI:
            return None
        toplam += ((n - n_ort) / n_ort) ** 2 \
            + ((iri / (iri + ince) - r_genel) / r_genel) ** 2
    return toplam


def bolme_bul(df):
    """(en iyi, ikinci en iyi) atama. Her biri (skor, {saha: kat})."""
    t = saha_tablosu(df)
    assert len(t) == 13 and sum(KAT_BOYUTLARI) == 13
    n_ort = len(df) / KAT_SAYISI
    r_genel = t.iri_sayisi.sum() / (t.iri_sayisi.sum() + t.ince_sayisi.sum())
    sahalar = sorted(t.index)
    rng = random.Random(SEED)
    bulunan = {}  # kat bolumu (kat sirasindan bagimsiz) -> skor
    for _ in range(DENEME):
        rng.shuffle(sahalar)
        i, katlar = 0, []
        for b in KAT_BOYUTLARI:
            katlar.append(sorted(sahalar[i:i + b]))
            i += b
        anahtar = tuple(sorted(tuple(k) for k in katlar))
        if anahtar in bulunan:
            continue
        skor = _skor(katlar, t, n_ort, r_genel)
        if skor is not None:
            bulunan[anahtar] = skor
    if len(bulunan) < 2:
        raise RuntimeError("kisiti saglayan yeterli atama bulunamadi")
    sirali = sorted(bulunan.items(), key=lambda kv: (kv[1], kv[0]))
    sonuc = []
    for anahtar, skor in sirali[:2]:
        # kat numaralari: ilk sahasi alfabetik kucuk olan kat 0
        sonuc.append((skor, {s: k for k, kat in enumerate(anahtar) for s in kat}))
    print(f"{DENEME} deneme, kisiti saglayan farkli atama: {len(bulunan)}")
    return sonuc


def kat_tablosu(df, atama):
    d = df.assign(fold=df.saha.map(atama))
    g = d.groupby("fold")
    k = pd.DataFrame({
        "sahalar": g.saha.apply(lambda s: ",".join(sorted(s.unique()))),
        "satir": g.size(),
        "sondaj": g.sondaj.nunique(),
        "iri": g.iri_ince.apply(lambda s: int((s == "iri").sum())),
        "ince": g.iri_ince.apply(lambda s: int((s == "ince").sum())),
    })
    k["iri_orani"] = (k.iri / (k.iri + k.ince)).round(3)
    return k


def bolme_yaz(df, atama):
    t = saha_tablosu(df)
    t.insert(0, "fold", pd.Series(atama))
    t = t.reset_index().rename(columns={"index": "saha"})
    t = t[["saha", "fold", "satir_sayisi", "sondaj_sayisi", "iri_sayisi",
           "ince_sayisi", "uscs_bos_sayisi"]]
    t.to_csv(BOLME_CSV, index=False, encoding="utf-8", lineterminator="\n")
    return t
