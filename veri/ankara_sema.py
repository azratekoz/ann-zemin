"""Ankara loglarini Faz 2 Tablo A semasina getirir (Taipei ile ayni 21 sutun).

Girdi : veri/islenmis/ankara_ayrintili.csv (tum ayrinti: darbeler, LL/PL, lab sonuclari...)
Cikti : veri/islenmis/ankara_test.csv      (Tablo A, asama1_taipei.csv ile ayni sutun adi ve sirasi)

Sutun esleme, kaynak sutun -> Tablo A sutunu:
  derinlik -> derinlik_m, yasu_derinligi -> yasu_derinligi_m, PI -> pi,
  zemin_grubu -> uscs. Digerleri adi ayni.
Ankara'da olmayan degerler (kum_pct, silt_pct, kil_pct, enerji_orani_pct, fold) bos
birakilir. Eksiklik bayragi = ilgili hucre bos (Taipei ile ayni tanim).
spt_n bos olan 3 refu satiri bos kalir, hicbir deger doldurulmaz.
Tablo A'da olmayan sutunlar (LL, PL, w, cu_uu, phi_uu, darbe_*, n60, ince_yuzde,
temel_*, phi, qu ...) ankara_ayrintili.csv'de kalir, kayip yok.
"""
from pathlib import Path

import pandas as pd

KOK = Path(__file__).resolve().parent.parent
GIRDI = KOK / "veri" / "islenmis" / "ankara_ayrintili.csv"
CIKTI = KOK / "veri" / "islenmis" / "ankara_test.csv"

SUTUNLAR = [
    "id", "kaynak", "saha", "sondaj", "derinlik_m", "spt_n",
    "yasu_derinligi_m", "birim_hacim_agirlik", "pi", "kum_pct", "silt_pct",
    "kil_pct", "enerji_orani_pct", "uscs", "iri_ince", "pi_eksik", "e_eksik",
    "gama_eksik", "sentetik", "test_mi", "fold",
]

a = pd.read_csv(GIRDI)
df = pd.DataFrame({
    "id": a["id"], "kaynak": a["kaynak"], "saha": a["saha"], "sondaj": a["sondaj"],
    "derinlik_m": a["derinlik"], "spt_n": a["spt_n"],
    "yasu_derinligi_m": a["yasu_derinligi"],
    "birim_hacim_agirlik": a["birim_hacim_agirlik"], "pi": a["PI"],
    "uscs": a["zemin_grubu"], "iri_ince": a["iri_ince"],
})
for s in ["kum_pct", "silt_pct", "kil_pct", "enerji_orani_pct"]:
    df[s] = pd.NA
df["pi_eksik"] = df["pi"].isna().astype(int)
df["e_eksik"] = df["enerji_orani_pct"].isna().astype(int)
df["gama_eksik"] = df["birim_hacim_agirlik"].isna().astype(int)
df["sentetik"] = 0
df["test_mi"] = 1
df["fold"] = pd.NA
df = df[SUTUNLAR]

assert len(df) == 32 and df["id"].is_unique
assert list(df.columns) == SUTUNLAR
tpe = pd.read_csv(KOK / "veri" / "islenmis" / "asama1_taipei.csv", nrows=0)
assert list(tpe.columns) == SUTUNLAR, "Taipei ile sutun adi/sirasi ayni degil"
df.to_csv(CIKTI, index=False, lineterminator="\n")
print("yazildi:", CIKTI.relative_to(KOK), df.shape)
print("pi_eksik", int(df.pi_eksik.sum()), "| e_eksik", int(df.e_eksik.sum()),
      "| gama_eksik", int(df.gama_eksik.sum()), "| spt_n bos", int(df.spt_n.isna().sum()))
