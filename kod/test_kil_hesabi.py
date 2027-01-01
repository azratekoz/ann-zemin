"""kil_hesabi testleri. Çalıştırma: python kod/test_kil_hesabi.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kil_hesabi import AG, etkin_gama, kil_qa, n60, satir_hesabi  # noqa: E402

# Ekip planındaki kontrol sayıları (kPa; PI 16, gama 18,84, su yok):
# N: (Stroud K1, Stroud K2, Türkiye K1, Türkiye K2)
KONTROL = {17: (233, 194, 200, 167), 24: (327, 273, 248, 207), 27: (368, 307, 269, 224), 30: (409, 341, 289, 241)}


def hata_verir(f, *a, **k):
    try:
        f(*a, **k)
    except ValueError:
        return True
    return False


def test_kontrol_sayilari():
    for n, beklenen in KONTROL.items():
        q = kil_qa(n, 16, 18.84)
        assert list(q) == ["Stroud, K=5,7×1,3", "Stroud, K=5,14×1,2", "Türkiye, K=5,7×1,3", "Türkiye, K=5,14×1,2"]
        assert tuple(round(v) for v in q.values()) == beklenen, (n, q)


def test_n60():
    assert n60(30) == (30.0, ["Enerji oranı bilinmiyor, N60 = N alındı."])
    assert n60(60)[0] == 50 and "50 ile sınırlandı" in n60(60)[1][0]
    assert n60(30, enerji=72) == (36.0, [])
    assert n60(50, enerji=72)[0] == 50
    assert hata_verir(n60, 10, enerji=0)


def test_su():
    assert etkin_gama(18.84) == 18.84 and etkin_gama(18.84, su=6) == 18.84
    assert abs(etkin_gama(18.84, su=1.5) - 9.03) < 1e-9 and abs(etkin_gama(18.84, su=0) - 9.03) < 1e-9
    kuru, islak = kil_qa(17, 16, 18.84), kil_qa(17, 16, 18.84, su=1)
    assert all(abs(kuru[k] - islak[k] - 9.81 * 0.5 / 3) < 1e-9 for k in kuru)


def test_pi_stroud():
    # PI 50 ve üstünde f1 = 4,5; Türkiye formülü PI'dan bağımsız
    a, b = kil_qa(20, 50, 18), kil_qa(20, 80, 18)
    assert a == b and abs(a["Stroud, K=5,7×1,3"] - (7.41 * 90 + 9) / 3) < 1e-9


def test_ag_karardan_cikar():
    s = satir_hesabi(4.5, 17, "ince", 16, 18.84, ag_qa=253)
    assert s["qa"][AG] == 253 and s["karar_disi"] == set() and len(s["qa"]) == 5
    s = satir_hesabi(4.5, 30, "ince", 16, 18.84, ag_qa=311)
    assert s["karar_disi"] == {AG} and any("sert kili görmedi" in u for u in s["uyarilar"])
    assert satir_hesabi(4.5, 30, "ince", 16, 18.84)["karar_disi"] == set()   # ağ verilmediyse yok


def test_kum():
    s = satir_hesabi(3, 20, "iri", ag_qa=400)
    assert s["qa"] == {AG: 400.0} and s["karar_disi"] == set()
    assert not any("aralığın" in u for u in s["uyarilar"])
    s = satir_hesabi(3, 0, "iri", ag_qa=40)   # N = 0 ağın kumda gördüğü aralığın altında
    assert s["karar_disi"] == set() and any("aralığın" in u for u in s["uyarilar"])
    assert hata_verir(satir_hesabi, 3, 20, "iri")


def test_eksik():
    assert satir_hesabi(3, None, "ince")["qa"] == {}
    assert satir_hesabi(3, float("nan"), "ince")["qa"] == {}
    s = satir_hesabi(3, 17, "ince")
    assert sum("medyan" in u for u in s["uyarilar"]) == 2 and len(s["qa"]) == 4
    assert hata_verir(satir_hesabi, 3, 17, "dolgu") and hata_verir(satir_hesabi, 3, -1, "ince")


if __name__ == "__main__":
    for ad, f in list(globals().items()):
        if ad.startswith("test_"):
            f()
            print("OK", ad)
