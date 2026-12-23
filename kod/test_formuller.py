"""kod/formuller.py icin birim testleri. Beklenen degerler elle hesaplandi.

Calistirma (depo kokunden):  python kod/test_formuller.py
Hepsi gecerse cikis kodu 0, biri kalirsa 1. pytest gerekmez.
"""

import sys
from pathlib import Path

import pandas as pd

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK / "kod"))

from formuller import qu_terzaghi, qu_terzaghi_ince  # noqa: E402


def yakin(a, b, tol=1e-9):
    return abs(float(a) - float(b)) <= tol


def test_ince_kare_temel():
    # 50 * 5,7 * 1,3 + 18 * 0,5 = 370,5 + 9 = 379,5
    q = qu_terzaghi_ince(cu=50, B=1, D=0.5, L_B=1, gama=18)
    assert yakin(q, 379.5), q


def test_ince_uzun_temel():
    # 50 * 5,7 * 1,05 + 9 = 299,25 + 9 = 308,25
    q = qu_terzaghi_ince(cu=50, B=1, D=0.5, L_B=6, gama=18)
    assert yakin(q, 308.25), q


def test_ince_D_sifirsa_derinlik_terimi_yok():
    # D = 0: yalniz 50 * 5,7 * 1,3 = 370,5; gama sonucu degistirmez
    for gama in (10, 18, 25):
        q = qu_terzaghi_ince(cu=50, B=1, D=0, L_B=1, gama=gama)
        assert yakin(q, 370.5), (gama, q)


def test_ince_cu_sifirsa_yalniz_gama_D():
    q = qu_terzaghi_ince(cu=0, B=1, D=0.5, L_B=1, gama=18)
    assert yakin(q, 9.0), q


def test_terzaghi_iri_csv_ile_ayni():
    # sigtemel_001 (D = 0) ve D > 0 olan ilk satir; tolerans %0,1
    h = pd.read_csv(KOK / "sonuclar" / "formul_hata_116.csv")
    ornekler = [h[h["id"] == "sigtemel_001"].iloc[0], h[h["D_m"] > 0].iloc[0]]
    for r in ornekler:
        q = float(qu_terzaghi(r["B_m"], r["D_m"], r["L_B"], r["gama_kNm3"], r["phi_deg"]))
        assert abs(q - r["qu_terzaghi"]) <= 0.001 * r["qu_terzaghi"], (r["id"], q, r["qu_terzaghi"])
        print(f"       {r['id']} (D={r['D_m']}): fonksiyon {q:.3f}, CSV {r['qu_terzaghi']}")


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
