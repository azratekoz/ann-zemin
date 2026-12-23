"""veri/dogrula.py ve veri/ortak_sema.py icin testler (Faz 3 on hazirlik).

Calistirma (depo kokunden):  python kod/test_dogrula.py
Hepsi gecerse cikis kodu 0, biri kalirsa 1. pytest gerekmez (pytest ile de calisir).

Ne denetlenir:
- Gecerli bir sentetik tablo hatasiz gecer.
- Bozuk kopyalar (sentetik = 1 ve test_mi = 1, fold kaynakla uyumsuz, tohum bos, ...)
  hata verir: dogrulama bu hatalari gercekten yakaliyor.
- Faz 2 dosyalari (zorunlu olmayan yeni sutunlar yuzunden) bozulmadi.
"""

import subprocess
import sys
import tempfile
from pathlib import Path

import pandas as pd

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK / "veri"))

from dogrula import denetle, sentetik_kurallari, tablo_tahmin  # noqa: E402
from ortak_sema import TABLOLAR  # noqa: E402

ISLENMIS = KOK / "veri" / "islenmis"
SENTETIK = "SENTETIK_TEMEL"


def kaynak_dosya(**degisiklik):
    """Kucuk, uydurma kaynak dosya. degisiklik yalniz ilk satiri (gercek_1) degistirir;
    varsayilan gercek_1, sentetik_satir() ile uyumludur."""
    ortak = dict(saha="BL", sondaj="BL0001", iri_ince="iri", gama_kullanilan=17.0,
                 yasu_derinligi_m=3.3, phi_deg=35.0, cu_kpa=None, derinlik_m=2.0)
    satirlar = [dict(id="gercek_1", fold=2, test_mi=0, **ortak),
                dict(id="gercek_2", fold=0, test_mi=0, **ortak),
                dict(id="ankara_1", fold=None, test_mi=1, **ortak)]
    satirlar[0].update(degisiklik)
    return pd.DataFrame(satirlar)


KAYNAK = kaynak_dosya()
INCE = dict(iri_ince="ince", phi_deg=None, cu_kpa=40.0)


def sentetik_satir(**degisiklik):
    """Gecerli tek satirlik SENTETIK_TEMEL; istenen sutunlari bozmak icin degisiklik ver."""
    satir = dict(
        id="sent_0001", kaynak_id="gercek_1", saha="BL", sondaj="BL0001", fold=2,
        iri_ince="iri", B_m=1.0, D_m=0.5, L_B=2.0, gama_kNm3=17.0, phi_deg=35.0,
        cu_kpa=None, yasu_derinligi_m=3.3, qu_kPa=500.0, phi_aralik_disi=0,
        sentetik=1, test_mi=0, uretim_yontemi="S1+S4", tohum=42,
    )
    satir.update(degisiklik)
    return pd.DataFrame([satir])


def hatalar_ve_uyarilar(df, tablo=SENTETIK, kaynak=KAYNAK):
    return denetle(df, tablo, kaynak_df=kaynak)


# ---------------------------------------------------------------- sentetik tablo

def test_gecerli_sentetik_tablo_gecer():
    hatalar, uyarilar = hatalar_ve_uyarilar(sentetik_satir())
    assert hatalar == [], hatalar
    assert uyarilar == [], uyarilar


def test_kaynak_verilmezse_hata_verir():
    hatalar, _ = hatalar_ve_uyarilar(sentetik_satir(), kaynak=None)
    assert any("SENTETIK_TEMEL için --kaynak gerekli" in h for h in hatalar), hatalar


def test_bozuk_kopyalar_hata_verir():
    # (aciklama, bozulan sutunlar, hata mesajinda gecmesi gereken parca)
    bozuklar = [
        ("sentetik=1 ve test_mi=1", dict(test_mi=1), "test_mi = 1"),
        ("fold kaynakla uyumsuz", dict(fold=4), "fold: kaynak satirin katiyla ayni degil"),
        ("tohum bos", dict(tohum=None), "tohum"),
        ("uretim_yontemi bos", dict(uretim_yontemi=None), "uretim_yontemi"),
        ("kaynak_id bos", dict(kaynak_id=None), "kaynak_id"),
        ("kaynak_id kaynak dosyada yok", dict(kaynak_id="yok_1"), "kaynak dosyada olmayan"),
        ("kaynak_id Ankara (test_mi=1) satirina isaret ediyor", dict(kaynak_id="ankara_1"),
         "test_mi = 1 olan bir satira isaret"),
        ("sentetik=0 (SENTETIK_TEMEL'de olamaz)", dict(sentetik=0), "sentetik"),
        ("phi 32-44,8 disinda ama bayrak 0", dict(phi_deg=30.0, phi_aralik_disi=0), "phi_aralik_disi"),
        ("phi aralikta ama bayrak 1", dict(phi_deg=38.0, phi_aralik_disi=1), "phi_aralik_disi"),
        ("B_m 0,3'ten kucuk (S1 araligi disi)", dict(B_m=0.1), "B_m"),
        ("D_m 0,9'dan buyuk (S1 araligi disi)", dict(D_m=1.5), "D_m"),
    ]
    for aciklama, degisiklik, parca in bozuklar:
        hatalar, _ = hatalar_ve_uyarilar(sentetik_satir(**degisiklik))
        assert hatalar, f"HATA VERMEDI: {aciklama}"
        assert any(parca in h for h in hatalar), f"{aciklama}: beklenen '{parca}' hatalarda yok: {hatalar}"


def test_phi_siniri_icinde_ve_disinda_dogru_bayrak_gecer():
    for phi, bayrak in [(32.0, 0), (44.8, 0), (31.9, 1), (44.9, 1)]:
        hatalar, _ = hatalar_ve_uyarilar(sentetik_satir(phi_deg=phi, phi_aralik_disi=bayrak),
                                         kaynak=kaynak_dosya(phi_deg=phi))
        assert hatalar == [], (phi, bayrak, hatalar)


def test_ince_satirda_phi_aralik_kurali_uygulanmaz():
    # ince satirda phi yok, bayrak 0 olmali
    df = sentetik_satir(**INCE, phi_aralik_disi=0)
    hatalar, _ = hatalar_ve_uyarilar(df, kaynak=kaynak_dosya(**INCE))
    assert hatalar == [], hatalar


# ---------------------------------------------------- kurallar tek tek (kucuk tablolar)

def test_olcek_model_B_m_ile_uyumlu_olmali():
    iyi = pd.DataFrame({"B_m": [0.1, 0.3, 1.0], "olcek_model": [1, 1, 0]})
    kotu = pd.DataFrame({"B_m": [0.1, 0.3, 1.0], "olcek_model": [0, 1, 1]})
    assert sentetik_kurallari(iyi)[0] == []
    h = sentetik_kurallari(kotu)[0]
    assert h and "olcek_model" in h[0] and "2 satir" in h[0], h


def test_etiket_yontemi_phi_cu_ile_uyumlu_olmali():
    iyi = pd.DataFrame({"phi_deg": [35.0, None, None], "cu_kpa": [None, 40.0, None],
                        "etiket_yontemi": ["S2", "S3", None]})
    kotu = pd.DataFrame({"phi_deg": [35.0, None, None], "cu_kpa": [None, 40.0, None],
                         "etiket_yontemi": [None, "S3", "S2"]})
    assert sentetik_kurallari(iyi)[0] == []
    h = sentetik_kurallari(kotu)[0]
    assert h and "etiket_yontemi" in h[0] and "2 satir" in h[0], h


# ------------------------------------------------ Faz 2 dosyalari bozulmadi

def test_faz2_dosyalari_hala_gecer():
    for ad in ("asama1_taipei", "ankara_test", "asama2_sig_temel", "kazik_zenodo"):
        df = pd.read_csv(ISLENMIS / f"{ad}.csv")
        hatalar, uyarilar = denetle(df, tablo_tahmin(df.columns))
        assert hatalar == [], (ad, hatalar)
        assert uyarilar == [], (ad, uyarilar)


def test_olcek_model_zorunlu_degil_ama_eklenirse_denetlenir():
    df = pd.read_csv(ISLENMIS / "asama2_sig_temel.csv")
    assert tablo_tahmin(df.columns) == "B"
    df["olcek_model"] = (df["B_m"] <= 0.3).astype(int)
    assert tablo_tahmin(df.columns) == "B"
    assert denetle(df, "B")[0] == []
    df.loc[0, "olcek_model"] = 1 - df.loc[0, "olcek_model"]
    h = denetle(df, "B")[0]
    assert any("olcek_model" in x for x in h), h


def test_gercek_tabloda_sentetik_bir_olamaz():
    df = pd.read_csv(ISLENMIS / "asama1_taipei.csv")
    df.loc[0, "sentetik"] = 1
    h = denetle(df, "A")[0]
    assert any("sentetik" in x for x in h), h


def test_her_tablo_kendi_sutunlariyla_taninir():
    for ad, sema in TABLOLAR.items():
        zorunlu = [c for c, k in sema.items() if k.get("zorunlu", True)]
        assert tablo_tahmin(zorunlu) == ad, (ad, tablo_tahmin(zorunlu))


# ------------------------------- SENTETIK_TEMEL ve A_ETIKETLI kurallari (gecici CSV + komut satiri)

def calistir(df, tablo, kaynak=None):
    """CSV'leri gecici klasore yazip dogrula.py'yi calistirir; (cikis kodu, cikti) doner."""
    with tempfile.TemporaryDirectory() as klasor:
        dosya = Path(klasor) / "tablo.csv"
        df.to_csv(dosya, index=False)
        komut = [sys.executable, str(KOK / "veri" / "dogrula.py"), str(dosya), "--tablo", tablo]
        if kaynak is not None:
            kyol = Path(klasor) / "kaynak.csv"
            kaynak.to_csv(kyol, index=False)
            komut += ["--kaynak", str(kyol)]
        r = subprocess.run(komut, capture_output=True, text=True, encoding="utf-8")
        return r.returncode, r.stdout + r.stderr


def gecer(df, tablo=SENTETIK, kaynak=KAYNAK):
    kod, cikti = calistir(df, tablo, kaynak)
    assert kod == 0 and "0 hata, 0 uyari" in cikti, cikti


def kalir(parca, df, tablo=SENTETIK, kaynak=KAYNAK):
    kod, cikti = calistir(df, tablo, kaynak)
    assert kod == 1 and parca in cikti, f"beklenen '{parca}':\n{cikti}"


def test_csv_kaynak_zorunlu():
    gecer(sentetik_satir())
    kalir("SENTETIK_TEMEL için --kaynak gerekli", sentetik_satir(), kaynak=None)


def test_csv_saha_sondaj_iri_ince_kaynakla_ayni():
    gecer(sentetik_satir())
    for sut, deger in [("saha", "XX"), ("sondaj", "XX0001"), ("iri_ince", "ince")]:
        kalir(f"{sut}: kaynak satirdaki", sentetik_satir(**{sut: deger}))


def test_csv_gama_ve_yasu_kaynakla_ayni():
    gecer(sentetik_satir(gama_kNm3=17.0 + 1e-9))
    kalir("gama_kNm3: kaynak satirdaki", sentetik_satir(gama_kNm3=17.5))
    kalir("yasu_derinligi_m: kaynak satirdaki", sentetik_satir(yasu_derinligi_m=4.0))


def test_csv_iri_yalniz_phi_ince_yalniz_cu():
    gecer(sentetik_satir())
    gecer(sentetik_satir(**INCE), kaynak=kaynak_dosya(**INCE))
    kalir("phi_deg: iri satirda bos", sentetik_satir(phi_deg=None))
    kalir("cu_kpa: iri satirda dolu", sentetik_satir(cu_kpa=40.0))
    kalir("cu_kpa: ince satirda bos", sentetik_satir(iri_ince="ince", phi_deg=None),
          kaynak=kaynak_dosya(**INCE))
    kalir("phi_deg: ince satirda dolu", sentetik_satir(**{**INCE, "phi_deg": 35.0}),
          kaynak=kaynak_dosya(**INCE))


def test_csv_phi_cu_kaynakla_ayni():
    gecer(sentetik_satir())
    kalir("phi_deg: kaynak satirdaki", sentetik_satir(phi_deg=36.0))
    kalir("cu_kpa: kaynak satirdaki", sentetik_satir(**{**INCE, "cu_kpa": 41.0}),
          kaynak=kaynak_dosya(**INCE))


def test_csv_ince_satirda_phi_aralik_disi_sifir():
    gecer(sentetik_satir(**INCE, phi_aralik_disi=0), kaynak=kaynak_dosya(**INCE))
    kalir("phi_aralik_disi", sentetik_satir(**INCE, phi_aralik_disi=1), kaynak=kaynak_dosya(**INCE))


def test_csv_tohum_uyari_uretim_yontemi_hata():
    gecer(sentetik_satir())
    kod, cikti = calistir(sentetik_satir(tohum=7), SENTETIK, KAYNAK)
    assert kod == 0 and "UYARI : tohum: 42 degil" in cikti, cikti
    kalir("uretim_yontemi: izinli", sentetik_satir(uretim_yontemi="S1"))


def test_csv_kaynak_satir_S4_e_uygun():
    gecer(sentetik_satir(), kaynak=kaynak_dosya(derinlik_m=6.0))
    kalir("derinlik_m > 6", sentetik_satir(), kaynak=kaynak_dosya(derinlik_m=6.1))
    sifir = {**INCE, "cu_kpa": 0.0}
    kalir("cu_kpa > 0 degil", sentetik_satir(**sifir), kaynak=kaynak_dosya(**sifir))
    for phi in (15.0, 50.0):
        gecer(sentetik_satir(phi_deg=phi, phi_aralik_disi=1), kaynak=kaynak_dosya(phi_deg=phi))
    kalir("phi_deg 15-50 disinda", sentetik_satir(phi_deg=50.5, phi_aralik_disi=1),
          kaynak=kaynak_dosya(phi_deg=50.5))


def test_csv_kaynakta_sutun_eksikse_hata():
    gecer(sentetik_satir())
    kalir("kaynak dosyada eksik sutun", sentetik_satir(), kaynak=KAYNAK.drop(columns="gama_kullanilan"))


def etiketli_tablo(satir_no=None, **degisiklik):
    """Uc satirlik gecerli A_ETIKETLI: iri (0), ince (1), USCS bos (2)."""
    def satir(i, **ozel):
        s = dict(
            id=f"g_{i}", kaynak="taipei", saha="BL", sondaj="BL0001", derinlik_m=2.0, spt_n=10,
            yasu_derinligi_m=3.3, birim_hacim_agirlik=17.0, pi=10, kum_pct=50, silt_pct=30,
            kil_pct=20, enerji_orani_pct=70, uscs=None, iri_ince=None, pi_eksik=0, e_eksik=0,
            gama_eksik=0, sentetik=0, test_mi=0, fold=2, enerji_orani_kullanilan=70,
            gama_kullanilan=17.0, n60=11.7, sigma_v_kpa=34.0, n1_70=15.0, phi_deg=None,
            cu_kpa=None, etiket_yontemi=None, phi_aralik_disi=0,
        )
        s.update(ozel)
        return s
    satirlar = [satir(0, uscs="SM", iri_ince="iri", phi_deg=37.0, etiket_yontemi="S2"),
                satir(1, uscs="CL", iri_ince="ince", cu_kpa=55.0, etiket_yontemi="S3")]
    satirlar += [satir(i) for i in range(2, 22)]  # USCS bos; iri_ince bos orani siniri icin
    for i in range(3, 22):
        satirlar[i].update(uscs="CL", iri_ince="ince", cu_kpa=55.0, etiket_yontemi="S3")
    if satir_no is not None:
        satirlar[satir_no].update(degisiklik)
    return pd.DataFrame(satirlar, columns=list(TABLOLAR["A_ETIKETLI"]))


def test_csv_etiket_yontemi_S2_S3():
    gecer(etiketli_tablo(), tablo="A_ETIKETLI", kaynak=None)
    for no, degisiklik, parca in [
        (0, dict(etiket_yontemi="S3"), "S2 <=> iri"),
        (1, dict(etiket_yontemi="S2"), "S3 <=> ince"),
        (0, dict(etiket_yontemi=None), "S2 <=> iri"),
        (0, dict(phi_deg=None, etiket_yontemi=None), "ikisi de bos"),
    ]:
        kalir(parca, etiketli_tablo(no, **degisiklik), tablo="A_ETIKETLI", kaynak=None)


def test_csv_iri_de_cu_ince_de_phi_bos():
    gecer(etiketli_tablo(), tablo="A_ETIKETLI", kaynak=None)
    kalir("cu_kpa: iri satirda dolu", etiketli_tablo(0, cu_kpa=30.0), tablo="A_ETIKETLI", kaynak=None)
    kalir("phi_deg: ince satirda dolu", etiketli_tablo(1, phi_deg=35.0), tablo="A_ETIKETLI", kaynak=None)


def test_csv_uscs_bos_satirda_etiket_yok():
    gecer(etiketli_tablo(), tablo="A_ETIKETLI", kaynak=None)
    for degisiklik in (dict(phi_deg=35.0, etiket_yontemi="S2"), dict(cu_kpa=40.0, etiket_yontemi="S3")):
        kalir("uscs bos satirda", etiketli_tablo(2, **degisiklik), tablo="A_ETIKETLI", kaynak=None)


# ------------------------------------------------------------------ calistirici

def main():
    testler = [(ad, f) for ad, f in globals().items() if ad.startswith("test_") and callable(f)]
    kalan = 0
    for ad, f in testler:
        try:
            f()
            print(f"GECTI  {ad}")
        except AssertionError as e:
            kalan += 1
            print(f"KALDI  {ad}: {e}")
        except Exception as e:  # beklenmeyen hata da testi kaldirir
            kalan += 1
            print(f"HATA   {ad}: {type(e).__name__}: {e}")
    print(f"\n{len(testler) - kalan}/{len(testler)} test gecti")
    sys.exit(1 if kalan else 0)


if __name__ == "__main__":
    main()
