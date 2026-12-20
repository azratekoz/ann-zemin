"""Zenodo 6600964 kazik verisini KAZIK sema tablosuna cevirir.

Girdi : veri/islenmis/zenodo_kazik.csv (zenodo_temizle.py ciktisi)
Cikti : veri/islenmis/kazik_zenodo.csv

Kararlar:
 - SPT: Decourt-Quaresma (Dq) sutunlari. Mey/Av/Tx SPT'leri ve yontem tahminleri
   (Dq, Mey, Av, Tx sutunlari) alinmaz, model girdisi olamaz.
 - Zemin: etiketin ilk kelimesi ana bilesendir. Argila, Silte -> ince; Areia -> iri.
   Taninmayan etiket bos kalir.
 - D degerleri 15-70 oldugu icin santimetre kabul edilir ve metreye cevrilir (/100).
   L metre (3.3-39.9). Bu cikarim verinin araligindan, makaleden dogrulanmadi.
 - Qu birimi dogrulanmadi (muhtemelen kN), oldugu gibi birakilir.
"""

import pandas as pd

GIRDI = "veri/islenmis/zenodo_kazik.csv"
CIKTI = "veri/islenmis/kazik_zenodo.csv"
ESLEME = {"argila": "ince", "silte": "ince", "areia": "iri"}


def zemin_sinifi(etiket):
    if pd.isna(etiket):
        return None
    s = str(etiket).strip().lower()
    for onek, sinif in ESLEME.items():
        if s.startswith(onek):
            return sinif
    return None


d = pd.read_csv(GIRDI)
assert len(d) == 168 and d["N_pile"].is_unique
assert d["D"].between(10, 100).all(), "D araligi cm varsayimina uymuyor"

cikti = pd.DataFrame({
    "id": ["kazik_%03d" % int(n) for n in d["N_pile"]],
    "spt_l": d["SPT_L_Dq"],
    "spt_p": d["SPT_P_Dq"],
    "zemin_l": d["Solo_L_Dq"].map(zemin_sinifi),
    "zemin_p": d["Solo_P_Dq"].map(zemin_sinifi),
    "L_m": d["L"],
    "D_m": (d["D"] / 100).round(4),
    "Qu": d["Qu"],
    "kaynak": d["kaynak"],
    "sentetik": 0,
})
cikti.to_csv(CIKTI, index=False)

tablo = pd.DataFrame({"etiket": pd.concat([d["Solo_L_Dq"], d["Solo_P_Dq"]])}).drop_duplicates()
tablo["sinif"] = tablo["etiket"].map(zemin_sinifi)
print(tablo.sort_values("etiket").to_string(index=False))
print()
for c in ["zemin_l", "zemin_p"]:
    print(c, cikti[c].value_counts(dropna=False).to_dict())
print(cikti.shape, "->", CIKTI)
print(cikti.head(3).to_string())