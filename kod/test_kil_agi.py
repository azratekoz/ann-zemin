"""kil_agi testleri (yalnız veri ve katlar; eğitim Colab'da). Çalıştırma: python kod/test_kil_agi.py"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kil_agi import KAT, VERI, katlar  # noqa: E402


def test_veri():
    d = pd.read_csv(VERI)
    assert len(d) == 230 and d.id.is_unique and (d.ll - d.pl == d.pi).all()
    assert d.n60.between(1, 53).all() and d.cu_kpa.between(8, 353).all() and d.pi.between(7, 80).all()
    assert d.groupby("pdf_sayfa").size().tolist() == [43, 44, 44, 44, 44, 11]


def test_katlar():
    d = pd.read_csv(VERI)
    f = katlar(d)
    assert set(f) == set(range(KAT)) and (f == katlar(d)).all()          # sabit tohum
    ayni = d.duplicated(["n60", "w_pct", "ll", "pl", "pi", "cu_kpa"], keep=False)
    assert ayni.sum() >= 2
    for _, g in d[ayni].groupby(["n60", "w_pct", "ll", "pl", "pi", "cu_kpa"]):
        assert len(set(f[g.index])) == 1                                    # aynı satırlar aynı katta
    assert pd.Series(f).value_counts().between(40, 52).all()


if __name__ == "__main__":
    for ad, fn in list(globals().items()):
        if ad.startswith("test_"):
            fn()
            print("OK", ad)
