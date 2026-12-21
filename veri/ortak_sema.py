"""Faz 2 ortak sema: sutun adlari, tipler, birimler, izin verilen araliklar.

Adlar ve birimler yol haritasindaki Tablo A / Tablo B tanimlarindan alindi.
Araliklar verinin gercek min/max degerlerine pay birakilarak secildi (Faz 2 verisi:
Taipei 580 satir, Ankara 32 satir, 116 temel deneyi).
Kullanim: veri/dogrula.py bu dosyayi okur.
"""

from collections import OrderedDict


def sutun(tip, birim="", min=None, max=None, bos_max=0.0, izinli=None, aciklama="", zorunlu=True):
    """bos_max: dosyada bos olabilecek en yuksek oran (0.0 = hic bos olamaz, 1.0 = tamami bos olabilir).
    zorunlu: False ise sutun dosyada hic bulunmayabilir (Faz 2 dosyalari bozulmasin diye)."""
    return dict(tip=tip, birim=birim, min=min, max=max,
                bos_max=bos_max, izinli=izinli, aciklama=aciklama, zorunlu=zorunlu)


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
    ("olcek_model", sutun("int", "0/1", 0, 1, izinli=[0, 1], zorunlu=False,
                          aciklama="1 <=> B_m < 0,3 (kucuk olcekli model deneyi); Faz 3'te CSV'ye eklenecek")),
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

# ---------------------------------------------------------------------------
# Faz 3 tablolari. Faz 2 tablolari (A, B) degismez; yenileri onlardan turetilir.
# Araliklar oneridir; Kisi 1 ve Kisi 3 ciktilari uretilince gercek min/max'a gore gevsetilir.
# ---------------------------------------------------------------------------

# asama1_hazir.csv (Kisi 1, S5): Tablo A + doldurulmus sutunlar ve turetilmis degerler
TABLO_A_HAZIR = OrderedDict(TABLO_A)
TABLO_A_HAZIR.update([
    ("enerji_orani_kullanilan", sutun("float", "%", 20, 100, aciklama="olculduyse kendisi, degilse ayni sahanin medyani")),
    ("gama_kullanilan", sutun("float", "kN/m3", 10, 25, bos_max=0.02,
                              aciklama="olculduyse kendisi, degilse ayni USCS grubunun medyani; USCS bos 6 satirda bos kalabilir")),
    ("n60", sutun("float", "darbe", 0, 100, bos_max=0.01, aciklama="min(N,50)*ER/60")),
    ("sigma_v_kpa", sutun("float", "kPa", 0, 1000, bos_max=0.01, aciklama="etkin dusey gerilme")),
    ("n1_70", sutun("float", "darbe", 0, 150, bos_max=0.01, aciklama="CN*min(N,50)*ER/70")),
])

# asama1_etiketli.csv (Kisi 3, S2 ve S3): asama1_hazir + phi / cu etiketleri
TABLO_A_ETIKETLI = OrderedDict(TABLO_A_HAZIR)
TABLO_A_ETIKETLI.update([
    ("phi_deg", sutun("float", "derece", 15, 65, bos_max=1.0, aciklama="iri satirlarda (S2); kirpilmaz, N1 yuksekse 60 dereceyi asabilir")),
    ("cu_kpa", sutun("float", "kPa", 0, 1000, bos_max=1.0, aciklama="ince satirlarda (S3)")),
    ("etiket_yontemi", sutun("str", izinli=["S2", "S3"], bos_max=1.0, aciklama="satir gercek, etiket sentetik")),
    ("phi_aralik_disi", sutun("int", "0/1", 0, 1, izinli=[0, 1],
                              aciklama="1 <=> iri satirda phi 32-44,8 derece disinda; iri olmayan satirlarda 0")),
])

# sentetik_temel.csv (Kisi 2, S1 ve S4): tamami sentetik satirlar
TABLO_SENTETIK_TEMEL = OrderedDict([
    ("id", sutun("str", aciklama="satir kimligi, benzersiz")),
    ("kaynak_id", sutun("str", aciklama="turedigi gercek satirin id'si")),
    ("saha", sutun("str")),
    ("sondaj", sutun("str")),
    ("fold", sutun("int", "kat", 0, 4, aciklama="kaynak numunenin kati")),
    ("iri_ince", sutun("str", izinli=["iri", "ince"])),
    ("B_m", sutun("float", "m", 0.3, 3.0)),
    ("D_m", sutun("float", "m", 0, 0.9)),
    ("L_B", sutun("float", "oran", 1, 6)),
    ("gama_kNm3", sutun("float", "kN/m3", 10, 25)),
        ("phi_deg", sutun("float", "derece", 15, 65, bos_max=1.0)),
    ("cu_kpa", sutun("float", "kPa", 0, 1000, bos_max=1.0)),
    ("yasu_derinligi_m", sutun("float", "m", 0, 50)),
    ("qu_kPa", sutun("float", "kPa", 1, 100000)),
    ("phi_aralik_disi", sutun("int", "0/1", 0, 1, izinli=[0, 1])),
    ("sentetik", sutun("int", "0/1", 1, 1, izinli=[1])),
    ("test_mi", sutun("int", "0/1", 0, 0, izinli=[0])),
    ("uretim_yontemi", sutun("str", aciklama="oneri: S1+S4")),
    ("tohum", sutun("int", "", 0, None, aciklama="uretimde kullanilan tohum (42)")),
])

TABLOLAR = {"A": TABLO_A, "B": TABLO_B, "KAZIK": TABLO_KAZIK,
            "A_HAZIR": TABLO_A_HAZIR, "A_ETIKETLI": TABLO_A_ETIKETLI,
            "SENTETIK_TEMEL": TABLO_SENTETIK_TEMEL}

# Birden cok satirda tekrar etmemesi gereken sutunlar
BENZERSIZ = {"A": ["id"], "B": ["id"], "KAZIK": ["id"],
             "A_HAZIR": ["id"], "A_ETIKETLI": ["id"], "SENTETIK_TEMEL": ["id"]}

# Ayni degerin yalniz tek katta olmasi gereken sutun (grup sutunu)
GRUP_SUTUNU = {"A": "saha", "B": "kaynak_yayin", "A_HAZIR": "saha",
               "A_ETIKETLI": "saha", "SENTETIK_TEMEL": "saha"}


if __name__ == "__main__":
    for ad, sema in TABLOLAR.items():
        print(f"Tablo {ad}: {len(sema)} sutun -> {', '.join(sema)}")