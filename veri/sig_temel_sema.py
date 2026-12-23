"""116 deney tablosunu (sig_temel_116.csv) Faz 2 Tablo B sutunlarina cevirir.

Girdi : veri/islenmis/sig_temel_116.csv
Cikti : veri/islenmis/asama2_sig_temel.csv
Degerler degismez; yalnizca sutun adlari, id, test_mi ve olcek_model (B_m <= 0,3) eklenir.
`fold`: ayni yayinin (kaynak_yayin) deneyleri tek katta kalacak sekilde 5 kat,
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

# Yol haritasi Tablo B adlari
ADLAR = {
    "kaynak": "kaynak_yayin",
    "B": "B_m",
    "D": "D_m",
    "gama": "gama_kNm3",
    "phi": "phi_deg",
    "qu": "qu_kPa",
}

df = pd.read_csv(GIRDI).rename(columns=ADLAR)
df.insert(0, "id", [f"sigtemel_{i:03d}" for i in range(1, len(df) + 1)])
df["test_mi"] = 0
df["olcek_model"] = (df["B_m"] <= 0.3).astype(int)  # kucuk olcekli model deneyi
df["fold"] = -1
for kat, (_, test_idx) in enumerate(
        GroupKFold(n_splits=KAT_SAYISI).split(df, groups=df["kaynak_yayin"])):
    df.loc[df.index[test_idx], "fold"] = kat
assert (df["fold"] >= 0).all()
assert (df.groupby("kaynak_yayin")["fold"].nunique() == 1).all()
df[["kaynak_yayin", "fold"]].drop_duplicates().sort_values(["fold", "kaynak_yayin"]).to_csv(
    BOLME, index=False)
sutunlar = ["id", "kaynak_yayin", "B_m", "D_m", "L_B", "gama_kNm3",
            "phi_deg", "qu_kPa", "sentetik", "test_mi", "fold", "olcek_model"]
df = df[sutunlar]
df.to_csv(CIKTI, index=False)
print("yazildi:", CIKTI.relative_to(KOK), df.shape)
