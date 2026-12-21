"""Faz 2 ortak sema: sutun adlari, tipler, birimler, izin verilen araliklar.

Adlar ve birimler yol haritasindaki Tablo A / Tablo B tanimlarindan alindi.
Araliklar verinin gercek min/max degerlerine pay birakilarak secildi (Faz 2 verisi:
Taipei 580 satir, Ankara 32 satir, 116 temel deneyi).
Kullanim: veri/dogrula.py bu dosyayi okur.
"""

from collections import OrderedDict


def sutun(tip, birim="", min=None, max=None, bos_max=0.0, izinli=None, aciklama=""):
    """bos_max: dosyada bos olabilecek en yuksek oran (0.0 = hic bos olamaz, 1.0 = tamami bos olabilir)."""
    return dict(tip=tip, birim=birim, min=min, max=max,
                bos_max=bos_max, izinli=izinli, aciklama=aciklama)


# CML: kaynakta (Taipei, HJ0001) standart olmayan kod; ilk harf C oldugu icin ince sayilir.
# Kaynak verideki deger degistirilmedi.
USCS_IZINLI = ["CL", "SM", "CL-ML", "CH", "ML", "SP-SM", "CI", "SW-SM",
               "GC", "GM", "SC", "SC-SM", "GW-GM", "GP-GM", "CML"]

# Tablo A: asama1_taipei.csv, ankara_test.csv (ve kullanilirsa kore_spt.csv)
TABLO_A = OrderedDict([
    ("id", sutun("str", aciklama="satir kimligi, benzersiz")),
    ("kaynak", sutun("str", izinli=["taipei", "ankara", "kore_db"])),
    ("saha", sutun("str")),
    ("sondaj", sutun("str")),
    ("derinlik_m", sutun("float", "m", 0, 60, aciklama="SPT araligi basi")),
    ("spt_n", sutun("float", "darbe", 0, 100, bos_max=0.15)),
    ("yasu_derinligi_m", sutun("float", "m", 0, 50)),
    ("birim_hacim_agirlik", sutun("float", "kN/m3", 10, 25, bos_max=1.0)),
    ("pi", sutun("float", "%", 0, 100, bos_max=1.0, aciklama="NP = 0")),
    ("kum_pct", sutun("float", "%", 0, 100, bos_max=1.0)),
    ("silt_pct", sutun("float", "%", 0, 100, bos_max=1.0)),
    ("kil_pct", sutun("float", "%", 0, 100, bos_max=1.0)),
    ("enerji_orani_pct", sutun("float", "%", 20, 100, bos_max=1.0)),
    ("uscs", sutun("str", izinli=USCS_IZINLI, bos_max=1.0)),
    ("iri_ince", sutun("str", izinli=["iri", "ince"], bos_max=0.05)),
    ("pi_eksik", sutun("int", "0/1", 0, 1, izinli=[0, 1])),
    ("e_eksik", sutun("int", "0/1", 0, 1, izinli=[0, 1])),
    ("gama_eksik", sutun("int", "0/1", 0, 1, izinli=[0, 1])),
    ("sentetik", sutun("int", "0/1", 0, 1, izinli=[0, 1])),
    ("test_mi", sutun("int", "0/1", 0, 1, izinli=[0, 1])),
    ("fold", sutun("int", "kat", 0, 4, bos_max=1.0, aciklama="Ankara'da bos")),
])

# Tablo B: asama2_sig_temel.csv
TABLO_B = OrderedDict([
    ("id", sutun("str", aciklama="sigtemel_001 ... sigtemel_116, benzersiz")),
    ("kaynak_yayin", sutun("str", aciklama="fold bu sutuna gore")),
    ("B_m", sutun("float", "m", 0.01, 5)),
    ("D_m", sutun("float", "m", 0, 2)),
    ("L_B", sutun("float", "oran", 1, 10)),
    ("gama_kNm3", sutun("float", "kN/m3", 5, 25)),
    ("phi_deg", sutun("float", "derece", 20, 50)),
    ("qu_kPa", sutun("float", "kPa", 10, 10000)),
    ("sentetik", sutun("int", "0/1", 0, 1, izinli=[0, 1])),
    ("test_mi", sutun("int", "0/1", 0, 1, izinli=[0, 1])),
    ("fold", sutun("int", "kat", 0, 4)),
])

# Kazik tablosu: kazik_zenodo.csv (ana qu modeline girmez)
# Araliklar (L_m, D_m, Qu) Zenodo verisi semaya cevrildikten sonra doldurulacak.
TABLO_KAZIK = OrderedDict([
    ("id", sutun("str")),
    ("spt_l", sutun("float", "darbe", 0, 100)),
    ("spt_p", sutun("float", "darbe", 0, 100)),
    ("zemin_l", sutun("str", izinli=["iri", "ince"], bos_max=1.0)),
    ("zemin_p", sutun("str", izinli=["iri", "ince"], bos_max=1.0)),
    ("L_m", sutun("float", "m", 1, 60)),
    ("D_m", sutun("float", "m", 0.05, 2, aciklama="Zenodo'da cm, /100 ile cevrildi")),
    ("Qu", sutun("float", "birim dogrulanmadi (muhtemelen kN)", 1, 50000)),
    ("kaynak", sutun("str", izinli=["zenodo_6600964"])),
    ("sentetik", sutun("int", "0/1", 0, 0, izinli=[0])),
])

TABLOLAR = {"A": TABLO_A, "B": TABLO_B, "KAZIK": TABLO_KAZIK}

# Birden cok satirda tekrar etmemesi gereken sutunlar
BENZERSIZ = {"A": ["id"], "B": ["id"], "KAZIK": ["id"]}

# Ayni degerin yalniz tek katta olmasi gereken sutun (grup sutunu)
GRUP_SUTUNU = {"A": "saha", "B": "kaynak_yayin"}


if __name__ == "__main__":
    for ad, sema in TABLOLAR.items():
        print(f"Tablo {ad}: {len(sema)} sutun -> {', '.join(sema)}")