"""Faz 3, S1 (geometri) + S4 (qu etiketi): asama1_etiketli.csv -> sentetik_temel.csv

Uygun satir: test_mi = 0, iri_ince dolu, derinlik_m <= 6; ince icin cu_kpa > 0,
iri icin 15 <= phi_deg <= 50. Satirlar id'ye gore siralanir.
S1: satir basina tek geometri, sirasiyla B ~ U(0,3; 3), D ~ U(0; 0,9), L_B ~ U(1; 6)
(3 ondaliga yuvarlanir; qu yuvarlanmis degerlerle hesaplanir).
S4: iri icin Terzaghi (yeralti suyu derinligi <= D + B ise gama - 9,81), ince icin
qu_terzaghi_ince. ln(qu) = ln(qu_formul) + N(0, s^2). s, 116 deneyin B > 0,3 m alt
kumesindeki ln(qu_gercek / qu_terzaghi) standart sapmasi (ddof=1), calisma aninda
hesaplanir. Ortalama sapma duzeltilmez. Tek uretec (tohum 42): once tum geometriler,
sonra gurultu.

Calistirma (depo kokunden): python kod/sentetik_temel_uret.py
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK / "kod"))
sys.path.insert(0, str(KOK / "veri"))

from formuller import qu_terzaghi, qu_terzaghi_ince  # noqa: E402
from ortak_sema import TABLO_SENTETIK_TEMEL  # noqa: E402

GIRDI = KOK / "veri" / "islenmis" / "asama1_etiketli.csv"
HATA_DOSYASI = KOK / "sonuclar" / "formul_hata_116.csv"
CIKTI = KOK / "veri" / "islenmis" / "sentetik_temel.csv"
TOHUM = 42
GAMA_SU = 9.81
PHI_ALT, PHI_UST = 32.0, 44.8

d = pd.read_csv(GIRDI)

# uygunluk filtresi (her adimdaki satir sayisi yazdirilir)
m = pd.Series(True, index=d.index)
print(f"girdi: {len(d)}")
for ad, kosul in [
    ("test_mi = 0", d["test_mi"] == 0),
    ("iri_ince dolu", d["iri_ince"].notna()),
    ("derinlik_m <= 6", d["derinlik_m"] <= 6),
    ("ince: cu_kpa > 0", (d["iri_ince"] != "ince") | (d["cu_kpa"] > 0)),
    ("iri: 15 <= phi_deg <= 50", (d["iri_ince"] != "iri") | d["phi_deg"].between(15, 50)),
]:
    m &= kosul
    print(f"  {ad}: {int(m.sum())}")
u = d[m].sort_values("id").reset_index(drop=True)

# gurultu olcegi
h = pd.read_csv(HATA_DOSYASI)
h = h[h["B_m"] > 0.3]
s = float(np.log(h["qu_gercek"] / h["qu_terzaghi"]).std(ddof=1))

rng = np.random.default_rng(TOHUM)
geometri = [(rng.uniform(0.3, 3.0), rng.uniform(0.0, 0.9), rng.uniform(1.0, 6.0))
            for _ in range(len(u))]
gurultu = rng.normal(0.0, s, len(u))

satirlar = []
su_duzeltmesi, su_bos = 0, 0
for r, (B, D, L_B), e in zip(u.itertuples(index=False), geometri, gurultu):
    B, D, L_B = round(B, 3), round(D, 3), round(L_B, 3)
    iri = r.iri_ince == "iri"
    gama = r.gama_kullanilan
    if iri:
        gama_eff = gama
        if pd.isna(r.yasu_derinligi_m):
            su_bos += 1
        elif r.yasu_derinligi_m <= D + B:
            gama_eff = gama - GAMA_SU
            su_duzeltmesi += 1
        qu_f = float(qu_terzaghi(B, D, L_B, gama_eff, r.phi_deg))
    else:
        qu_f = float(qu_terzaghi_ince(r.cu_kpa, B, D, L_B, gama))
    satirlar.append(dict(
        id=f"SYN_{r.id}", kaynak_id=r.id, saha=r.saha, sondaj=r.sondaj, fold=int(r.fold),
        iri_ince=r.iri_ince, B_m=B, D_m=D, L_B=L_B, gama_kNm3=gama,
        phi_deg=r.phi_deg if iri else np.nan,
        cu_kpa=np.nan if iri else r.cu_kpa,
        yasu_derinligi_m=r.yasu_derinligi_m,
        qu_kPa=round(qu_f * float(np.exp(e)), 3),
        phi_aralik_disi=int(iri and not PHI_ALT <= r.phi_deg <= PHI_UST),
        sentetik=1, test_mi=0, uretim_yontemi="S1+S4", tohum=TOHUM,
    ))

c = pd.DataFrame(satirlar, columns=list(TABLO_SENTETIK_TEMEL))
c.to_csv(CIKTI, index=False)

iri_n = int((c["iri_ince"] == "iri").sum())
print(f"{CIKTI.relative_to(KOK)}: {c.shape} | iri {iri_n}, ince {len(c) - iri_n}")
print(f"s = {s:.6f} (B > 0,3 m, {len(h)} satir, ddof=1)")
print(f"yeralti suyu duzeltmesi: {su_duzeltmesi} iri satir; su derinligi bos: {su_bos}")
