"""kod/korelasyon.py icin birim testleri. Beklenen degerler elle hesaplandi.

Calistirma: python kod/test_korelasyon.py
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import korelasyon as k  # noqa: E402


def yakin(a, b, tol=1e-9):
    return abs(float(a) - float(b)) <= tol


def test_phi_ornek_1():
    # N1 = 5: sqrt(20*5) = sqrt(100) = 10 -> 10 + 20 = 30
    assert yakin(k.phi_hatanaka_uchida(5), 30.0)


def test_phi_ornek_2():
    # N1 = 20: sqrt(400) = 20 -> 40
    assert yakin(k.phi_hatanaka_uchida(20), 40.0)


def test_phi_ornek_3():
    # N1 = 8: sqrt(160) = 12,649111 -> 32,649111
    assert yakin(k.phi_hatanaka_uchida(8), 20.0 + math.sqrt(160.0))


def test_cu_ornek_4():
    # PI = 10 (<= 15) -> f1 = 5,5; N60 = 10 -> 55
    assert yakin(k.cu_stroud(10, 10), 55.0)
    # PI = 60 (>= 50) -> f1 = 4,5; N60 = 20 -> 90
    assert yakin(k.cu_stroud(20, 60), 90.0)


def test_cu_ornek_5():
    # PI = 32,5: aradaki nokta, f1 = 5,5 - (32,5-15)/35 = 5,0; N60 = 10 -> 50
    assert yakin(k.cu_stroud(10, 32.5), 50.0)


def test_nan_yayilir():
    # eksik PI veya N1: sonuc de eksik (uydurma deger yok)
    assert math.isnan(float(k.cu_stroud(10, float("nan"))))
    assert math.isnan(float(k.phi_hatanaka_uchida(float("nan"))))


if __name__ == "__main__":
    testler = [(ad, f) for ad, f in sorted(globals().items()) if ad.startswith("test_")]
    gecen = 0
    for ad, f in testler:
        try:
            f()
            print("GECTI ", ad)
            gecen += 1
        except AssertionError:
            print("KALDI ", ad)
    print(f"\n{gecen}/{len(testler)} test gecti")
    sys.exit(0 if gecen == len(testler) else 1)