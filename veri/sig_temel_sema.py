"""116 deney tablosunu (sig_temel_116.csv) Faz 2 Tablo B sutunlarina cevirir.

Girdi : veri/islenmis/sig_temel_116.csv
Cikti : veri/islenmis/asama2_sig_temel.csv
Degerler degismez; yalnizca sutun adlari, id ve test_mi eklenir.
`fold` sutunu Faz 2 adim 3'te eklenir.
"""
from pathlib import Path

import pandas as pd

KOK = Path(__file__).resolve().parent.parent
GIRDI = KOK / "veri" / "islenmis" / "sig_temel_116.csv"
CIKTI = KOK / "veri" / "islenmis" / "asama2_sig_temel.csv"

ADLAR = {
    "B": "temel_genislik",
    "D": "temel_derinlik",
    "gama": "birim_hacim_agirlik",
}

df = pd.read_csv(GIRDI).rename(columns=ADLAR)
df.insert(0, "id", [f"sigtemel_{i:03d}" for i in range(1, len(df) + 1)])
df["test_mi"] = 0
sutunlar = ["id", "kaynak", "temel_genislik", "temel_derinlik", "L_B",
            "birim_hacim_agirlik", "phi", "qu", "sentetik", "test_mi"]
df = df[sutunlar]
df.to_csv(CIKTI, index=False)
print("yazildi:", CIKTI.relative_to(KOK), df.shape)
