"""Faz 3, S2 ve S3: asama1_hazir.csv -> asama1_etiketli.csv

S2: iri daneli satirlar (USCS ilk harf G veya S) icin phi = Hatanaka-Uchida(n1_70) + gurultu.
S3: ince daneli satirlar (USCS ilk harf M veya C) icin cu = Stroud(n60, PI) * ln-normal gurultu.
USCS bos 10 satir bos kalir. Gercek satirlarin hicbir sutunu degismez.
Gurultu (oneri): phi icin normal sigma = 1,5 derece; cu icin ln-normal sigma = 0,15. Tohum 42.
phi kirpilmaz; 32-44,8 derece disindaki iri satirlar phi_aralik_disi = 1 ile isaretlenir.

Calistirma (repo kokunden): python kod/s2_s3_etiket.py
"""

import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import korelasyon as k  # noqa: E402

GIRDI = "veri/islenmis/asama1_hazir.csv"
CIKTI = "veri/islenmis/asama1_etiketli.csv"
TOHUM = 42
SIGMA_PHI = 1.5
SIGMA_LN_CU = 0.15
PHI_ALT, PHI_UST = 32.0, 44.8

d = pd.read_csv(GIRDI)
n_girdi = len(d)
kolonlar_girdi = list(d.columns)

ilk = d["uscs"].str[0]
iri = ilk.isin(["G", "S"]).to_numpy()
ince = ilk.isin(["M", "C"]).to_numpy()
assert (iri == (d["iri_ince"] == "iri").to_numpy()).all(), "iri_ince USCS ile celisiyor"
assert (ince == (d["iri_ince"] == "ince").to_numpy()).all(), "iri_ince USCS ile celisiyor"

rng = np.random.default_rng(TOHUM)
e_phi = rng.normal(0.0, SIGMA_PHI, n_girdi)
e_cu = rng.normal(0.0, SIGMA_LN_CU, n_girdi)

phi = k.phi_hatanaka_uchida(d["n1_70"].to_numpy()) + e_phi
cu = k.cu_stroud(d["n60"].to_numpy(), d["pi"].to_numpy()) * np.exp(e_cu)

d["phi_deg"] = pd.Series(np.where(iri, phi, np.nan)).round(4)
d["cu_kpa"] = pd.Series(np.where(ince, cu, np.nan)).round(3)
d["etiket_yontemi"] = pd.Series(
    np.select([iri, ince], ["S2", "S3"], default="")).replace("", np.nan)
d["phi_aralik_disi"] = (iri & ((d["phi_deg"] < PHI_ALT) | (d["phi_deg"] > PHI_UST))).astype(int)

assert len(d) == n_girdi and list(d.columns)[:len(kolonlar_girdi)] == kolonlar_girdi
d.to_csv(CIKTI, index=False)

print(f"{CIKTI}: {d.shape}")
print(f"iri (S2): {int(iri.sum())}, ince (S3): {int(ince.sum())}, bos: {int((~iri & ~ince).sum())}")
p = d.loc[iri, "phi_deg"]
print(f"phi: min {p.min():.2f}, medyan {p.median():.2f}, maks {p.max():.2f}; "
      f"32-44,8 disi: {int(d['phi_aralik_disi'].sum())}; > 60: {int((p > 60).sum())}")
c = d.loc[ince, "cu_kpa"]
print(f"cu: min {c.min():.2f}, medyan {c.median():.2f}, maks {c.max():.2f}; cu = 0: {int((c == 0).sum())}")
print("Spearman phi~n1_70 (iri):", round(d.loc[iri, "phi_deg"].corr(d.loc[iri, "n1_70"], method="spearman"), 3))
print("Spearman cu~n60 (ince):  ", round(d.loc[ince, "cu_kpa"].corr(d.loc[ince, "n60"], method="spearman"), 3))