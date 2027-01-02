"""Sentetik verinin dağılım grafikleri ve özet sayıları (veri kartı için).
python kod/sentetik_dagilim.py veri.csv sonuclar/sentetik_dagilim.png"""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

d = pd.read_csv(sys.argv[1])
s = d.drop_duplicates("saha_id")
fig, ax = plt.subplots(3, 4, figsize=(16, 10))
ciz = [("N_ham", d.N_ham, 40), ("N60 (gerçek)", d.N60_gercek.clip(upper=100), 40),
       ("cu gerçek (kPa)", d.cu_gercek, 40), ("φ′ gerçek (°)", d.phi_gercek, 30),
       ("Es gerçek (MPa)", d.Es_gercek / 1000, 40), ("qa birim (kPa, log10)", np.log10(d.qa_birim), 40),
       ("yük q (kPa)", s.q, 30), ("temel derinliği D (m)", s.D, 20), ("yeraltı suyu (m)", s.yasu_gercek, 30),
       ("PGA (g)", s.pga, 20)]
for a, (ad, v, b) in zip(ax.flat, ciz):
    a.hist(v.dropna(), bins=b, color="#4b7bb5")
    a.set_title(ad, fontsize=10)
a = ax.flat[10]
s.sinif4.value_counts().reindex(["yuzeysel", "radye", "radye+iyilestirme", "kazikli"]).plot.bar(ax=a, color="#4b7bb5")
a.set_title("temel sınıfı (saha)", fontsize=10); a.tick_params(axis="x", rotation=20)
a = ax.flat[11]
d[d.dolgu == False].tur_ad.value_counts().plot.bar(ax=a, color="#4b7bb5")  # noqa: E712
a.set_title("zemin türü (nokta)", fontsize=10); a.tick_params(axis="x", rotation=30)
fig.suptitle(f"Sentetik veri: {len(s)} saha, {len(d)} SPT noktası", fontsize=12)
fig.tight_layout(); fig.savefig(sys.argv[2], dpi=110)
ek = [c for c in d.columns if c.endswith("_eksik")]
print("eksik oranları:", (d[ek].mean() * 100).round(1).to_dict())
print("refü oranı %", round(100 * d.refu.mean(), 1), "| deney yok %", round(100 * d.N_ham.isna().mean(), 1),
      "| ER bilinmiyor (saha) %", round(100 * s.ER_bilinmiyor.mean(), 1), "| kuru saha %", round(100 * s.kuru.mean(), 1))
print("sınıf:", (s.sinif4.value_counts(normalize=True) * 100).round(1).to_dict())
print("N_ham / gerçek N60 ilişkisi, kil: cu/N60 =", (d.cu_gercek / d.N60_gercek).describe().round(2).to_dict())
