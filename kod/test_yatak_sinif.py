"""yatak_sinif testleri. Çalıştırma: python kod/test_yatak_sinif.py"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from yatak_sinif import sinif_n60, yatak_katsayisi, yerel_zemin_sinifi  # noqa: E402

KOK = Path(__file__).resolve().parent.parent


def test_yatak():
    ks, t = yatak_katsayisi(100)
    assert ks == 12000 and abs(t - 12000 / 9.81) < 1e-9
    for kotu in (0, -5, float("nan")):
        try:
            yatak_katsayisi(kotu)
        except ValueError:
            continue
        raise AssertionError(kotu)


def test_sinir():
    assert [sinif_n60(x) for x in (10, 14.99, 15, 50, 50.1)] == ["ZE", "ZE", "ZD", "ZD", "ZC"]


def test_esit_aralik():
    # 1,5 m arayla 20 SPT, hepsi N = 20, sondaj 31 m: 30 m dolar, kesin ZD
    z = [1.5 * i for i in range(1, 21)]
    r = yerel_zemin_sinifi(z, [20] * 20, D=1.0, sondaj_sonu=31.0)
    assert r["kesin"] and r["sinif"] == "ZD" and abs(r["n60_30"] - 20) < 1e-9 and abs(r["kalinlik"] - 30) < 1e-9


def test_agirlikli_ortalama():
    # SPT 5 m (N = 10) ve 20 m (N = 40); sınır ortada, 12,5 m: 30 / (12,5/10 + 17,5/40) = 17,78
    # (aritmetik ortalama 25 olurdu; zayıf katman ağırlıklı ortalamada daha çok etkiler)
    r = yerel_zemin_sinifi([5, 20], [10, 40], D=0, sondaj_sonu=30)
    assert abs(r["n60_30"] - 30 / (12.5 / 10 + 17.5 / 40)) < 1e-9 and r["sinif"] == "ZD" and r["kesin"]


def test_kisa_sondaj_ve_eksik():
    r = yerel_zemin_sinifi([2, 4, 6], [10, 12, 60], D=1, sondaj_sonu=8)
    assert not r["kesin"] and "ön değer" in r["uyarilar"][0] and abs(r["kalinlik"] - 7) < 1e-9
    assert yerel_zemin_sinifi([2], [10], D=5)["sinif"] is None
    # refü (N > 50) 50 alınır, NaN satır atlanır
    a = yerel_zemin_sinifi([5, 20, 25], [10, 80, float("nan")], D=0, sondaj_sonu=30)
    b = yerel_zemin_sinifi([5, 20], [10, 50], D=0, sondaj_sonu=30)
    assert abs(a["n60_30"] - b["n60_30"]) < 1e-9


def test_ankara():
    # Ankara sondajları 25 m: 30 m'ye ulaşmaz, sınıf yalnız ön değer
    a = pd.read_csv(KOK / "veri" / "islenmis" / "ankara_test.csv")
    for s, d in a.groupby("sondaj"):
        r = yerel_zemin_sinifi(d.derinlik_m, d.spt_n.fillna(50), D=1.5, sondaj_sonu=25)
        assert not r["kesin"] and r["sinif"] in ("ZD", "ZE")


if __name__ == "__main__":
    for ad, f in list(globals().items()):
        if ad.startswith("test_"):
            f()
            print("OK", ad)
