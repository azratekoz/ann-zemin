"""oturma testleri. Çalıştırma: python kod/test_oturma.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oturma import KG_CM2, basinc_artisi, mv_rapordan, mv_spt, oturma_cm, oturma_kontrolu  # noqa: E402


def test_ankara_raporu():
    # Rapor: H = 500 cm, Δp = 1 kg/cm², mv = 0,0164 -> 8,2 cm; Δp = 2, mv = 0,0142 -> 14,2 cm
    assert abs(oturma_cm(mv_rapordan(0.0164), 1 * KG_CM2, 5) - 8.2) < 1e-9
    assert abs(oturma_cm(mv_rapordan(0.0142), 2 * KG_CM2, 5) - 14.2) < 1e-9


def test_mv_spt():
    assert abs(mv_spt(10) - 1 / 4400) < 1e-15
    assert mv_spt(80) == mv_spt(50)                         # N en çok 50
    assert abs(mv_spt([10, 20]) - (1 / 4400 + 1 / 8800) / 2) < 1e-15
    for kotu in (0, -1, float("nan")):
        try:
            mv_spt(kotu)
        except ValueError:
            continue
        raise AssertionError(kotu)


def test_yayilim():
    assert basinc_artisi(100, 2, 2, 0) == 100
    assert abs(basinc_artisi(100, 2, 2, 2) - 25) < 1e-9      # (2 x 2) / (4 x 4)
    assert basinc_artisi(100, 20, 30, 2.5) > 80             # geniş radyede yük az azalır


def test_kontrol():
    mv = mv_rapordan(0.0164)
    r = oturma_kontrolu(60, 20, 30, 5, mv)
    assert 0 < r["dp"] < 60 and r["sinir_cm"] == 12.5 and not r["asiyor"]
    r = oturma_kontrolu(150, 20, 30, 5, mv, temel="munferit")
    assert r["sinir_cm"] == 7.5 and r["asiyor"]


if __name__ == "__main__":
    for ad, f in list(globals().items()):
        if ad.startswith("test_"):
            f()
            print("OK", ad)
