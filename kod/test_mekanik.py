"""mekanik testleri: ders kitabı değerleri ve elle çözülmüş örnekler (%2 içinde). python kod/test_mekanik.py"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from formuller import faktor_vesic, qu_vesic  # noqa: E402
from mekanik import (GW, crr75, dn_ince, gerilme, msf, oturma_mm, qa, qu_kil, qu_kum, rd,  # noqa: E402
                     sivilasabilir, sivilasma_fs)


def yakin(a, b, tol=0.02):
    return abs(a - b) <= tol * abs(b)


def test_vesic_katsayilari():
    # Das, Principles of Foundation Engineering, Tablo 3.4 (Vesić): phi 30 ve 35
    for phi, (nc, nq, ng) in ((30, (30.14, 18.40, 22.40)), (35, (46.12, 33.30, 48.03))):
        v = faktor_vesic(phi)
        assert all(yakin(float(a), b, 0.005) for a, b in zip(v, (nc, nq, ng))), (phi, v)


def test_kum_elle():
    # Kare temel B = L = 2 m, D = 1 m, phi 30, γ 18, su yok. Elle:
    # q = 18; sq = 1 + tan30 = 1,5774; dq = 1 + 2 tan30 (1 - sin30)² (1/2) = 1,1443; sγ = 0,6
    # qu = 18 × 18,40 × 1,5774 × 1,1443 + 0,5 × 18 × 2 × 22,40 × 0,6 = 597,8 + 241,9 = 839,7
    assert yakin(qu_kum(30, 2, 2, 1, 18), 839.7)
    # projedeki (makaleyle sınanmış) Vesić fonksiyonuyla aynı (kare temel, su yok)
    assert yakin(qu_kum(30, 2, 2, 1, 18), float(qu_vesic(2, 1, 1, 18, 30)), 1e-9)


def test_kil_elle():
    # B = L = 2, D = 1, cu 50, γ 18: Nc 5,14; sc = 1 + 1/5,14 = 1,1945; dc = 1 + 0,4 × 0,5 = 1,2
    # qu = 50 × 5,1416 × 1,1945 × 1,2 + 18 = 386,5
    assert yakin(qu_kil(50, 2, 2, 1, 18), 386.5)
    assert yakin(qa(2, 2, 1, 18, cu=50), 386.5 / 3)


def test_su():
    kuru = qu_kum(30, 2, 2, 1, 18)
    # su temel tabanında: q değişmez, Nγ teriminde γ' = 8,19
    t = qu_kum(30, 2, 2, 1, 18, yasu=1.0)
    assert yakin(t, 597.8 + 0.5 * (18 - GW) * 2 * 22.40 * 0.6)
    assert qu_kum(30, 2, 2, 1, 18, yasu=0) < t < kuru
    assert qu_kum(30, 2, 2, 1, 18, yasu=3.0) == kuru            # su D + B'nin altında
    assert qu_kil(50, 2, 2, 1, 18, yasu=0) == qu_kil(50, 2, 2, 1, 18) - GW   # yalnız q terimi


def test_gerilme():
    # 0-2 m γ 17, 2-10 m γ 19, su 3 m: z = 5 m'de σv = 34 + 57 = 91, u = 19,62
    sv, se = gerilme(5, [2, 10], [17, 19], yasu=3)
    assert yakin(sv, 91, 1e-9) and yakin(se, 91 - 2 * GW, 1e-9)
    assert gerilme(12, [2, 10], [17, 19])[0] == 34 + 152 + 38


def test_oturma():
    # Ankara raporu: tek katman, Δp doğrudan 1 kg/cm² olacak biçimde çok geniş temel -> 8,2 cm
    mv = 0.0164 / 98.07
    s = oturma_mm(98.07, 1e6, 1e6, [(0, 5, "kil", mv)])
    assert yakin(s, 82.0, 1e-3)
    # kum: Es 20 MPa, 2 m kare temel, q 100: tek katman 0-4 m, Δp(2 m) = 100 × 4 / 16 = 25 -> 25 × 4 / 20000 = 5 mm
    assert yakin(oturma_mm(100, 2, 2, [(0, 4, "kum", 20000)]), 5.0, 1e-9)
    assert oturma_mm(0, 2, 2, [(0, 4, "kum", 20000)]) == 0


def test_sivilasma_bilesenleri():
    assert yakin(msf(7.5), 1.0, 0.005)                         # M 7,5'te MSF = 1
    assert msf(5.0) == 1.8                                     # üst sınır
    assert yakin(rd(0.0, 7.5), 1.0, 0.01)                      # yüzeyde rd ≈ 1
    assert rd(10, 7.5) < rd(5, 7.5) < 1
    assert yakin(dn_ince(35), 5.5, 0.01) and dn_ince(5) < 0.01  # ince dane düzeltmesinin üst ve alt ucu
    # CRR7.5, elle: N = 20 -> 1,4184 + 0,0252 - 0,6086 + 0,3844 - 2,8 = -1,5806 -> e^x = 0,2058
    #                N = 10 -> 0,7092 + 0,0063 - 0,0761 + 0,0240 - 2,8 = -2,1366 -> 0,1181
    assert yakin(crr75(10), 0.1181, 0.005) and yakin(crr75(20), 0.2058, 0.005)
    assert 0.4 < crr75(30) < 0.8 and crr75(30) > crr75(25) > crr75(20)


def test_sivilasma_elle():
    # Temiz kum, z = 6 m, su 2 m, γ 19: σv = 114, u = 39,24, σ'v = 74,76; N60 = 10; amax 0,3 g; M 7,5
    sv, se = gerilme(6, [30], [19], yasu=2)
    r = sivilasma_fs(6, 10, 5, sv, se, 0.3, 7.5)
    # CN = (101,325/74,76)^m ≈ 1,17-1,2 -> (N1)60 ≈ 11,8; CSR = 0,65 × 0,3 × 1,525 × rd(6) ≈ 0,27
    assert 1.15 < r["cn"] < 1.25 and yakin(r["csr"], 0.65 * 0.3 * sv / se * rd(6, 7.5), 1e-9)
    assert r["fs"] < 1.0                                        # gevşek kum, güçlü deprem: sıvılaşır
    assert sivilasma_fs(6, 35, 5, sv, se, 0.3, 7.5)["fs"] > 1.1  # sıkı kum: sıvılaşmaz
    assert sivilasma_fs(6, 10, 35, sv, se, 0.3, 7.5)["n1_60cs"] > r["n1_60cs"] + 5  # ince dane düzeltmesi


def test_sivilasabilir():
    assert sivilasabilir("iri", yasu=2, z=5) and not sivilasabilir("iri", yasu=6, z=5)
    assert not sivilasabilir("iri", yasu=None, z=5)
    assert sivilasabilir("ince", pi=5, yasu=2, z=5) and not sivilasabilir("ince", pi=20, yasu=2, z=5)


def test_hatalar():
    for kw in ({"cu": 50, "phi": 30}, {}):
        try:
            qa(2, 2, 1, 18, **kw)
        except ValueError:
            continue
        raise AssertionError(kw)


if __name__ == "__main__":
    for ad, f in list(globals().items()):
        if ad.startswith("test_"):
            f()
            print("OK", ad)
