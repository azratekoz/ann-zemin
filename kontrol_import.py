from pathlib import Path

import matplotlib
import numpy
import pandas
import sklearn
import torch

print("numpy", numpy.__version__)
print("pandas", pandas.__version__)
print("sklearn", sklearn.__version__)
print("matplotlib", matplotlib.__version__)
print("torch", torch.__version__)

csv_yolu = Path(__file__).parent / "veri" / "islenmis" / "ornek_veri.csv"
df = pandas.read_csv(csv_yolu)

print("\nornek_veri.csv okundu")
print("sekil:", df.shape)
print("ilk 3 satir:")
print(df.head(3).to_string())
print("\nsentetik tum satirlarda 1 mi:", bool((df["sentetik"] == 1).all()))
print("test_mi tum satirlarda 0 mi:", bool((df["test_mi"] == 0).all()))
print("eksik deger sayisi (sutun basina):")
print(df.isna().sum()[df.isna().sum() > 0].to_string())
