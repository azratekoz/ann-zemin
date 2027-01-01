"""baseline_ag1.py testleri. Çalıştırma: python kod/test_baseline_ag1.py"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from baseline_ag1 import GOREVLER, VERI, formul_tahmini, gorev_verisi  # noqa: E402
from degerlendirme import metrikler  # noqa: E402

DF = pd.read_csv(VERI)


def test_satir_sayilari():
    for gorev, n in {"phi_tumu": 153, "phi_aralik_ici": 95, "cu": 407}.items():
        assert len(gorev_verisi(DF, gorev)) == n, gorev


def test_girdilerde_nan_yok():
    for gorev, tanim in GOREVLER.items():
        d = gorev_verisi(DF, gorev)
        for girdiler in tanim["setler"].values():
            assert d[girdiler].notna().all().all(), (gorev, girdiler)


def test_formul_referansi():
    for gorev, mdape, r2 in [("phi_tumu", 3.1, 0.916), ("cu", 9.0, 0.954)]:
        d = gorev_verisi(DF, gorev)
        m = metrikler(d[GOREVLER[gorev]["hedef"]], formul_tahmini(d, gorev))
        assert abs(m["mdape"] - mdape) <= 0.3, (gorev, m)
        assert abs(m["r2"] - r2) <= 0.01, (gorev, m)


def test_katlar():
    for gorev in GOREVLER:
        d = gorev_verisi(DF, gorev)
        sayim = d.fold.value_counts()
        assert set(sayim.index) == {0, 1, 2, 3, 4}, gorev
        assert sayim.min() >= 5, (gorev, sayim.to_dict())
        assert (d.groupby("saha").fold.nunique() == 1).all(), gorev


if __name__ == "__main__":
    for ad, f in list(globals().items()):
        if ad.startswith("test_"):
            f()
            print("GEÇTİ", ad)
