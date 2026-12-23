"""veri/dogrula.py ve veri/ortak_sema.py icin testler (Faz 3 on hazirlik).

Calistirma (depo kokunden):  python kod/test_dogrula.py
Hepsi gecerse cikis kodu 0, biri kalirsa 1. pytest gerekmez (pytest ile de calisir).

Ne denetlenir:
- Gecerli bir sentetik tablo hatasiz gecer.
- Bozuk kopyalar (sentetik = 1 ve test_mi = 1, fold kaynakla uyumsuz, tohum bos, ...)
  hata verir: dogrulama bu hatalari gercekten yakaliyor.
- Faz 2 dosyalari (zorunlu olmayan yeni sutunlar yuzunden) bozulmadi.
"""

import sys
from pathlib import Path

import pandas as pd

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK / "veri"))

from dogrula import denetle, sentetik_kurallari, tablo_tahmin  # noqa: E402
from ortak_sema import TABLOLAR  # noqa: E402

ISLENMIS = KOK / "veri" / "islenmis"
SENTETIK = "SENTETIK_TEMEL"

# Kucuk, uydurma kaynak dosya: id, fold, test_mi
KAYNAK = pd.DataFrame({
    "id": ["gercek_1", "gercek_2", "ankara_1"],
    "fold": [2, 0, None],
    "test_mi": [0, 0, 1],
})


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


def test_kaynak_verilmezse_uyari_verir():
    hatalar, uyarilar = hatalar_ve_uyarilar(sentetik_satir(), kaynak=None)
    assert hatalar == [], hatalar
    assert any("--kaynak" in u for u in uyarilar), uyarilar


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
        hatalar, _ = hatalar_ve_uyarilar(sentetik_satir(phi_deg=phi, phi_aralik_disi=bayrak))
        assert hatalar == [], (phi, bayrak, hatalar)


def test_ince_satirda_phi_aralik_kurali_uygulanmaz():
    # ince satirda phi yok, bayrak 0 olmali
    df = sentetik_satir(iri_ince="ince", phi_deg=None, cu_kpa=40.0, phi_aralik_disi=0)
    hatalar, _ = hatalar_ve_uyarilar(df)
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
