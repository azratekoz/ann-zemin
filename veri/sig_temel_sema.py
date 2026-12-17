"""116 deney tablosunu (sig_temel_116.csv) Faz 2 Tablo B sutunlarina cevirir.

Girdi : veri/islenmis/sig_temel_116.csv
Cikti : veri/islenmis/asama2_sig_temel.csv
Degerler degismez; yalnizca sutun adlari, id ve test_mi eklenir.
`fold`: ayni yayinin (kaynak) deneyleri tek katta kalacak sekilde 5 kat,
scikit-learn GroupKFold (karistirmasiz, deterministik). Atama ayrica
veri/islenmis/bolme_sig_temel.csv dosyasina yazilir.
"""
from pathlib import Path

import pandas as pd
from sklearn.model_selection import GroupKFold

KOK = Path(__file__).resolve().parent.parent
GIRDI = KOK / "veri" / "islenmis" / "sig_temel_116.csv"
CIKTI = KOK / "veri" / "islenmis" / "asama2_sig_temel.csv"
BOLME = KOK / "veri" / "islenmis" / "bolme_sig_temel.csv"
KAT_SAYISI = 5

ADLAR = {
    "B": "temel_genislik",
    "D": "temel_derinlik",
    "gama": "birim_hacim_agirlik",
}

df = pd.read_csv(GIRDI).rename(columns=ADLAR)
df.insert(0, "id", [f"sigtemel_{i:03d}" for i in range(1, len(df) + 1)])
df["test_mi"] = 0
df["fold"] = -1
for kat, (_, test_idx) in enumerate(
        GroupKFold(n_splits=KAT_SAYISI).split(df, groups=df["kaynak"])):
    df.loc[df.index[test_idx], "fold"] = kat
assert (df["fold"] >= 0).all()
assert (df.groupby("kaynak")["fold"].nunique() == 1).all()
df[["kaynak", "fold"]].drop_duplicates().sort_values(["fold", "kaynak"]).to_csv(
    BOLME, index=False)
sutunlar = ["id", "kaynak", "temel_genislik", "temel_derinlik", "L_B",
            "birim_hacim_agirlik", "phi", "qu", "sentetik", "test_mi", "fold"]
df = df[sutunlar]
df.to_csv(CIKTI, index=False)
print("yazildi:", CIKTI.relative_to(KOK), df.shape)
