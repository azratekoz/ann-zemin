"""statik_karsilastir testleri. Çalıştırma: python kod/test_statik_karsilastir.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from statik_karsilastir import karsilastir  # noqa: E402

# Azra'nın okuduğu STA4-CAD statik raporu (kPa; ks 3000 t/m³)
BLOK = {"A1-A": {"kat": 5, "qa": 245, "ort_basinc": 74.7, "max_gerilme": 132, "temel": "radye", "ks_t_m3": 3000},
        "A1-B": {"kat": 4, "qa": 245, "ort_basinc": 66.9, "max_gerilme": 115, "temel": "radye", "ks_t_m3": 3000},
        "A2-A": {"kat": 6, "qa": 245, "ort_basinc": 122.2, "max_gerilme": 184, "temel": "radye", "ks_t_m3": 3000}}


def durum(liste):
    return {x["konu"]: x["durum"] for x in liste}


def test_uc_blok():
    # kat başına gerçek yük 14,9 / 16,7 / 20,4 kPa: üçü de 12,5 varsayımından farklı
    for ad, s in BLOK.items():
        d = durum(karsilastir(s, {"qa": 245, "ks_aralik": (1500, 3000)}, oneri="radye", tur="avm"))
        assert d == {"qa": "uyumlu", "gerilme": "uyumlu", "ortalama": "uyumlu", "kat yükü": "bilgi",
                     "temel tipi": "uyumlu", "yatak katsayısı": "uyumlu"}, (ad, d)


def test_kat_yuku():
    # varsayımı tutan (uydurma) bina "uyumlu", tutmayan "bilgi"; tür sonucu değiştirmez
    for tur in (None, "konut", "avm"):
        assert durum(karsilastir({"kat": 4, "ort_basinc": 50}, {}, tur=tur)) == {"kat yükü": "uyumlu"}
        assert durum(karsilastir({"kat": 4, "ort_basinc": 49}, {}, tur=tur)) == {"kat yükü": "bilgi"}
    yazi = karsilastir(BLOK["A2-A"], {}, tur="avm")[-1]["aciklama"]
    assert "20,4 kPa" in yazi and "varsayım 12,5 kPa" in yazi


def test_qa_farki_ve_gerilme():
    s = BLOK["A2-A"]
    r = karsilastir(s, {"qa": 167})
    d = durum(r)
    assert d["qa"] == "çelişki" and "güvensiz" in r[0]["aciklama"]
    assert d["gerilme"] == "çelişki" and d["ortalama"] == "uyumlu"    # 184 > 167, 122,2 < 167
    assert durum(karsilastir(s, {"qa": 260}))["qa"] == "uyumlu"        # %5,8 fark
    assert durum(karsilastir(s, {"qa": 300}))["qa"] == "çelişki"       # statik daha küçük: çelişki ama güvenli yön
    assert "güvensiz" not in karsilastir(s, {"qa": 300})[0]["aciklama"]


def test_temel_tipi():
    s = dict(BLOK["A1-A"])
    assert durum(karsilastir(s, {}, oneri="kazikli"))["temel tipi"] == "çelişki"
    assert durum(karsilastir(s, {}, oneri="yeterli"))["temel tipi"] == "bilgi"
    s["temel"] = "Tekil"
    assert durum(karsilastir(s, {}, oneri="radye"))["temel tipi"] == "çelişki"
    s["temel"] = "bilinmeyen"
    assert durum(karsilastir(s, {}, oneri="radye"))["temel tipi"] == "bilgi"


def test_eksik_ve_ks():
    assert karsilastir({}, {}) == []
    assert durum(karsilastir({"ks_t_m3": 3000}, {"ks_aralik": (1000, 2000)}))["yatak katsayısı"] == "çelişki"
    assert "ortalama" not in durum(karsilastir({"ort_basinc": 50}, {}))   # qa yoksa karşılaştırılmaz


if __name__ == "__main__":
    for ad, f in list(globals().items()):
        if ad.startswith("test_"):
            f()
            print("OK", ad)
