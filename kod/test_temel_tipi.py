"""Karar 3 testleri. Çalıştırma: python kod/test_temel_tipi.py"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from temel_tipi import (VERI_YETERSIZ, bina_karari, bina_yuku, temel_derinlikleri, temel_tipi,  # noqa: E402
                        yuk_araligi)


def test_dort_kat_eski_esikler():
    qa = np.array([10, 49.9, 50, 99.9, 100, 500])
    assert list(temel_tipi(3 * qa)) == [2, 2, 1, 1, 0, 0]


def test_yuke_gore_esik():
    assert [int(temel_tipi(3 * qa, q=275)) for qa in (550, 549, 275, 274)] == [0, 1, 1, 2]
    assert int(temel_tipi(3 * 277, q=332)) == 2


def test_su_en_az_radye():
    assert int(temel_tipi(900, D=3, yasu=2)) == 1
    assert int(temel_tipi(900, D=1, yasu=2)) == 0
    assert int(temel_tipi(90, D=3, yasu=2)) == 2


def test_bina_yuku():
    assert bina_yuku() == (50.0, "varsayim")
    assert bina_yuku(kat=22) == (275.0, "kat")
    assert bina_yuku(rapor_kpa=332, kat=22) == (332.0, "rapor")
    q, kaynak = bina_yuku(rapor_t_m2=10, kat=22)
    assert abs(q - 98.1) < 1e-9 and kaynak == "rapor"
    for kotu in ({"kat": 0}, {"rapor_kpa": -1}, {"rapor_t_m2": float("nan")}):
        try:
            bina_yuku(**kotu)
        except ValueError:
            continue
        raise AssertionError(f"hata bekleniyordu: {kotu}")


def test_aralik():
    z, qa = [1.5, 3.5, 6.5, 12.0], [215, 229, 123, 59]
    assert bina_karari(z, qa, D=0.5, yasu=5) == ("yeterli", 123.0, 6.5)
    assert bina_karari(z, qa, D=6, yasu=10) == ("radye", 59.0, 12.0)  # 6 ve 12 m sınırı dahil
    assert bina_karari(z, qa, D=0.5, yasu=5, q=100)[0] == "radye"


def test_veri_yetersiz():
    assert bina_karari([1.5, 3.0], [200, 200], D=4, yasu=5) == (VERI_YETERSIZ, None, None)
    assert bina_karari([1.0], [200], D=0.5, yasu=5, dolgu=1.5)[0] == VERI_YETERSIZ
    assert bina_karari([2.0], [np.nan], D=0.5, yasu=5)[0] == VERI_YETERSIZ


def hata_verir(f, *a, **k):
    try:
        f(*a, **k)
    except ValueError:
        return True
    return False


def test_yuk_araligi():
    assert yuk_araligi(kat=10, tur="konut") == (125.0, 150.0, "kat")
    assert yuk_araligi(kat=10, tur="avm") == (125.0, 200.0, "kat")
    assert yuk_araligi(kat=10) == (125.0, 200.0, "kat")  # tür bilinmiyor: en geniş aralık
    assert yuk_araligi(rapor_kpa=332, kat=22, tur="konut") == (332.0, 332.0, "rapor")
    alt, ust, kaynak = yuk_araligi(rapor_t_m2=10)
    assert abs(alt - 98.1) < 1e-9 and alt == ust and kaynak == "rapor"
    assert yuk_araligi() == (None, None, "eksik")  # 4 kat varsayılmaz
    for kotu in ({"kat": 0}, {"kat": float("nan")}, {"rapor_kpa": -1}, {"kat": 5, "tur": "okul"}):
        assert hata_verir(yuk_araligi, **kotu), kotu


def test_temel_derinlikleri():
    assert temel_derinlikleri(1) == ([1.0], [])
    D, uyari = temel_derinlikleri(1, bodrum=True)
    assert D == [1.0, 3.0] and len(uyari) == 1 and "1 m" in uyari[0]
    assert temel_derinlikleri(3, bodrum=True) == ([3.0], [])
    assert temel_derinlikleri(6, bodrum=True) == ([6.0], [])
    assert hata_verir(temel_derinlikleri, -1) and hata_verir(temel_derinlikleri, float("nan"))


if __name__ == "__main__":
    for ad, f in list(globals().items()):
        if ad.startswith("test_"):
            f()
            print("OK", ad)
