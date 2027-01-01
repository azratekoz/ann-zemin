"""Karar 3 testleri. Çalıştırma: python kod/test_temel_tipi.py"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from temel_tipi import (KESIN_YOK, VERI_YETERSIZ, bina_karari, bina_sonucu, bina_yuku,  # noqa: E402
                        guvenli_karar, temel_derinlikleri, temel_tipi, yuk_araligi)
from kil_hesabi import satir_hesabi  # noqa: E402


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
    assert yuk_araligi(kat=10, tur="konut") == (125.0, 125.0, "kat")
    assert yuk_araligi(kat=10, tur="avm") == (125.0, 125.0, "kat")
    assert yuk_araligi(kat=10) == (125.0, 125.0, "kat")  # tür yükü değiştirmez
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


# guvenli_karar'ın iki uçlu yükle çalışmasını sınamak için; yuk_araligi artık aralık üretmez
ARALIK = (125.0, 150.0, "kat")


def satir(z, *qa, disi=()):
    return {"z": z, "qa": {f"y{i}": v for i, v in enumerate(qa)}, "karar_disi": set(disi)}


def kil(z, n, ag, pi=16, gama=18.84):
    """Kontrol örneği satırı: dört formül (kil_hesabi.py) ve ağ; N > 21'de ağ karara girmez."""
    return satir_hesabi(z, n, "ince", pi, gama, ag_qa=ag)


# sondaj: (derinlik, N, ağ, en düşük ve en yüksek formül qa'sı)
KONTROL = {"SK-1": (4.5, 30, 311, 241, 409), "SK-2": (4.5, 17, 253, 167, 233), "SK-3": (3.0, 24, 297, 207, 327),
           "SK-4": (6.0, 24, 297, 207, 327), "SK-5": (4.5, 27, 305, 224, 368)}


def test_kontrol_ornegi():
    D, _ = temel_derinlikleri(1, bodrum=True)
    k = {}
    for ad, (z, n, ag, lo, hi) in KONTROL.items():
        c = k[ad] = guvenli_karar([kil(z, n, ag)], yuk_araligi(kat=10, tur="konut"), D, yasu=6, rapor_qa=167)
        assert c["sonuc"] == "radye" and not c["kesin"] and c["olasi"] == ["yeterli", "radye"], (ad, c)
        assert c["aciklama"] == "Bazı hesaplarda yeterli çıkıyor."
        hi = max(hi, ag) if n <= 21 else hi
        assert [round(v) for v in c["qa"]] == [lo, hi], (ad, c["qa"])
        assert bool(c["uyarilar"]) == (n > 21)   # ağ yalnız N > 21'de karardan çıkar
        # rapor değeri olmadan da aynı
        assert guvenli_karar([kil(z, n, ag)], yuk_araligi(kat=10, tur="konut"), [1.0], yasu=6)["sonuc"] == "radye"
    assert bina_sonucu(k.values()) == ("radye", False)
    # SK-2: en küçük qa raporun 167 kPa'sı; 83,5 kPa'nın üstünde radye, 167'nin üstünde kazıklı
    assert k["SK-2"]["esikler"] == {"radye": 83.5, "kazikli": 167.0}


def test_kesin_sonuc():
    for qa, beklenen in (((300, 400), "yeterli"), ((160, 240), "radye"), ((60, 120), "kazikli")):
        c = guvenli_karar([satir(3, *qa)], ARALIK, [1.0], yasu=6)
        assert c["sonuc"] == beklenen and c["kesin"] and c["aciklama"] == "" and c["nedenler"] == [] and c["olasi"] == [beklenen]
    # en zayıf katman belirler; pencere dışındaki ve dolgudaki zayıf satır sayılmaz
    s = [satir(1, 10), satir(3, 400), satir(5, 200), satir(9, 10)]
    assert guvenli_karar(s, ARALIK, [1.0], yasu=6, dolgu=1.5)["sonuc"] == "radye"


def test_temkinli_nedenler():
    c = guvenli_karar([satir(3, 260, 290)], ARALIK, [1.0], yasu=6)
    assert c["sonuc"] == "radye" and not c["kesin"] and c["nedenler"] == ["Yük 125 yerine 150 kPa olursa sonuç değişiyor."]
    c = guvenli_karar([satir(3, 167, 253)], (125.0, 125.0, "rapor"), [1.0], yasu=6)
    assert c["sonuc"] == "radye" and not c["kesin"] and len(c["nedenler"]) == 1 and "167 kPa ile radye" in c["nedenler"][0]


def test_esikler():
    c = guvenli_karar([satir(3, 200, 260)], ARALIK, [1.0], yasu=6, kat=10)
    assert c["esikler"] == {"radye": 100.0, "kazikli": 200.0}
    assert c["esik_yazi"] == ("Bina yükü 100 kPa'yı geçerse radye, 200 kPa'yı geçerse kazıklı olur "
                              "(kat başına 10 ve 20 kPa).")
    # eşiklerin kuralla tutarlılığı: eşiğin hemen altı ve üstü
    for q, beklenen in ((99, "yeterli"), (101, "radye"), (199, "radye"), (201, "kazikli")):
        assert guvenli_karar([satir(3, 200, 260)], (q, q, "rapor"), [1.0], yasu=6)["sonuc"] == beklenen, q
    c = guvenli_karar([satir(3, 200)], ARALIK, [1.0], yasu=0.5)   # su tabanın üstünde
    assert c["esikler"]["radye"] == 0.0 and "her yükte en az radye" in c["esik_yazi"]
    assert guvenli_karar([satir(3, 400)], ARALIK, [1.0], rapor_qa=150)["esikler"]["kazikli"] == 150


def test_bodrum():
    # 8 m'deki zayıf katman yalnız D = 3 m penceresine (3-9 m) girer
    s = [satir(3, 400), satir(8, 200)]
    assert guvenli_karar(s, ARALIK, [1.0], yasu=10)["sonuc"] == "yeterli"
    c = guvenli_karar(s, ARALIK, [1.0, 3.0], yasu=10)
    assert c["sonuc"] == "radye" and not c["kesin"] and c["nedenler"] == ["Temel derinliği 1 yerine 3 m olursa sonuç değişiyor."]
    # su 2 m'de: D = 3 m'de temel suyun altında, en az radye
    assert guvenli_karar([satir(4, 400)], ARALIK, [1.0, 3.0], yasu=2)["sonuc"] == "radye"


def test_eksik_bilgi():
    iyi = satir(3, 400)
    for c in (guvenli_karar([iyi], yuk_araligi(), [1.0]),                          # kat ve yük yok
              guvenli_karar([iyi, {"z": 4.5, "qa": {}}], ARALIK, [1.0]),          # N okunamadı
              guvenli_karar([iyi, satir(None, 300)], ARALIK, [1.0]),              # derinlik okunamadı
              guvenli_karar([iyi], ARALIK, [5.0]),                                # tabanın altında SPT yok
              guvenli_karar([satir(3, 400, disi={"y0"})], ARALIK, [1.0]),         # karara giren yöntem yok
              guvenli_karar([], ARALIK, [1.0])):
        assert c["sonuc"] == KESIN_YOK and c["nedenler"] and c["qa"] is None, c
    # pencerenin dışındaki okunamayan satır sonucu etkilemez
    assert guvenli_karar([iyi, {"z": 20, "qa": {}}], ARALIK, [1.0])["sonuc"] == "yeterli"


def test_rapor_farki():
    c = guvenli_karar([satir(3, 400)], ARALIK, [1.0], rapor_qa=167)
    assert c["sonuc"] == "radye" and not c["kesin"] and c["nedenler"] == [
        "Raporun kendi qa değeri 167 kPa; aynı kuralla radye çıkıyor."]
    assert guvenli_karar([satir(3, 400)], ARALIK, [1.0], rapor_qa=350)["sonuc"] == "yeterli"


def test_karisik_zemin():
    # kum satırında yalnız bir yöntem var; yine de en zayıf katman olarak belirleyebilir
    kum = {"z": 4, "qa": {"Terzaghi": 200}}
    c = guvenli_karar([satir(3, 350, 400), kum], ARALIK, [1.0])
    assert c["sonuc"] == "radye" and c["qa"] == (200.0, 200.0)


def test_bina_sonucu():
    k = lambda *s: [{"sonuc": x, "kesin": e} for x, e in s]  # noqa: E731
    assert bina_sonucu(k(("yeterli", True), ("radye", True))) == ("radye", True)
    assert bina_sonucu(k(("yeterli", True), ("radye", False))) == ("radye", False)
    assert bina_sonucu(k(("radye", False), ("kazikli", True))) == ("kazikli", True)
    assert bina_sonucu(k(("yeterli", True), (KESIN_YOK, False))) == (KESIN_YOK, False)
    assert bina_sonucu([]) == (KESIN_YOK, False)


if __name__ == "__main__":
    for ad, f in list(globals().items()):
        if ad.startswith("test_"):
            f()
            print("OK", ad)
