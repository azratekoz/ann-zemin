from pathlib import Path
import pandas as pd

HAM = Path("veri/ham/zenodo")
CIKTI = Path("veri/islenmis/zenodo_kazik.csv")

df = pd.read_csv(HAM / "Data_with_soil_type.csv")
ham_sayisal = pd.read_csv(HAM / "Data.csv")

# Kontroller
assert len(df) == 168, f"Beklenen 168 satir, gelen {len(df)}"
assert df["N_pile"].is_unique, "N_pile tekrar ediyor"
assert df["Qu"].notna().all(), "Qu'da bos deger var"
assert (df["Qu"].values == ham_sayisal["Qu"].values).all(), "Iki dosyada Qu farkli"

# Sozlesme sutunlari
df.insert(0, "kaynak", "zenodo_6600964")
df["test_mi"] = 0
df["sentetik"] = 0

CIKTI.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(CIKTI, index=False)

print("yazildi:", CIKTI)
print("sekil:", df.shape)
print("Qu min/maks:", df["Qu"].min(), df["Qu"].max())
print("bos deger sayisi (sutun basina, yalnizca bos olanlar):")
bos = df.isna().sum()
print(bos[bos > 0] if (bos > 0).any() else "yok")
print("zemin tipleri (Solo_L_Dq):")
print(df["Solo_L_Dq"].value_counts())