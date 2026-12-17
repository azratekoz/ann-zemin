"""Ankara loglarini (ankara_test.csv) Faz 2 Tablo A semasina getirir.

Girdi/Cikti: veri/islenmis/ankara_test.csv (yerinde, tekrar calistirilabilir)
Eski surum git gecmisinde (Faz 1 commit'leri).

Degisiklikler:
- kaynak: "Ankara 63049" -> "ankara" (veri seti kodu; saha sutunu aynen kalir)
- id: ankara_<sondaj>_<sira>, sira = sondaj icinde derinlige gore 01, 02, ...
- derinlik_bitis = derinlik + 0.45 (loglardaki 32 SPT araliginin hepsi 45 cm)
- darbe_ham = darbe_1|darbe_2|darbe_3 (Taipei ile ayni bicim)
- iri_ince: USCS'in ilk harfi G veya S ise iri, M veya C ise ince (Taipei ile ayni kural)
- cakil, kum, silt, kil, enerji_orani, fold: Ankara'da yok, bos birakildi
Diger tum degerler degismez.
"""
from pathlib import Path

import pandas as pd

KOK = Path(__file__).resolve().parent.parent
YOL = KOK / "veri" / "islenmis" / "ankara_test.csv"

df = pd.read_csv(YOL)
df = df.drop(columns=["id"], errors="ignore")

df["kaynak"] = "ankara"
df["derinlik_bitis"] = (df["derinlik"] + 0.45).round(2)
df["darbe_ham"] = (df["darbe_1"].astype(int).astype(str) + "|"
                   + df["darbe_2"].astype(int).astype(str) + "|"
                   + df["darbe_3"].astype(int).astype(str))
df["iri_ince"] = df["zemin_grubu"].str[0].map({"G": "iri", "S": "iri", "M": "ince", "C": "ince"})
for sutun in ["cakil", "kum", "silt", "kil", "enerji_orani", "fold"]:
    df[sutun] = pd.NA

sira = df.sort_values(["sondaj", "derinlik"]).groupby("sondaj").cumcount() + 1
df.insert(0, "id", "ankara_" + df["sondaj"] + "_" + sira.reindex(df.index).astype(str).str.zfill(2))

df.to_csv(YOL, index=False)
print("yazildi:", YOL.relative_to(KOK), df.shape)
