"""kil_hesabi testleri. Çalıştırma: python kod/test_kil_hesabi.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kil_hesabi import AG, KIL_AGI, etkin_gama, kil_agi_cu, kil_qa, n60, satir_hesabi  # noqa: E402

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


def test_kil_agi():
    import json

    import numpy as np
    from kil_agi import agirliktan_tahmin
    # kil_hesabi'nin ileri geçişi, eğitim kodundakiyle aynı sonucu vermeli
    p = json.load(open(Path(__file__).resolve().parent.parent / "sonuclar" / "kil_agi_agirlik.json"))
    X = np.array([[17, 16, 25], [30, 40, 35], [5, 60, 50]], float)
    beklenen = np.mean([agirliktan_tahmin(t, X) for t in p["tohumlar"]], 0)
    assert np.allclose([kil_agi_cu(*x) for x in X], beklenen)
    # w yoksa hesaplanmaz
    assert not any(k.startswith(KIL_AGI) for k in satir_hesabi(3, 17, "ince", 16, 18.84)["qa"])
    # w var, aralıkta: iki değer karara girer
    s = satir_hesabi(3, 17, "ince", 16, 18.84, w=25)
    ag = [k for k in s["qa"] if k.startswith(KIL_AGI)]
    assert len(ag) == 2 and not s["karar_disi"] and len(s["qa"]) == 6
    # aralık dışı (N 60 > 50, PI 5 < 7, w 120, PI okunamadı): yalnız bilgi
    for kw in ({"n": 60, "pi": 16, "w": 25}, {"n": 17, "pi": 5, "w": 25}, {"n": 17, "pi": 16, "w": 120},
               {"n": 17, "pi": None, "w": 25}):
        s = satir_hesabi(3, kw["n"], "ince", kw["pi"], 18.84, w=kw["w"])
        assert s["karar_disi"] == {k for k in s["qa"] if k.startswith(KIL_AGI)} and len(s["karar_disi"]) == 2, kw
        assert any("Kil ağı yalnız bilgi" in u for u in s["uyarilar"])
    # kumda kil ağı yok
    assert KIL_AGI not in str(satir_hesabi(3, 20, "iri", ag_qa=400, w=25)["qa"])


if __name__ == "__main__":
    for ad, f in list(globals().items()):
        if ad.startswith("test_"):
            f()
            print("OK", ad)
