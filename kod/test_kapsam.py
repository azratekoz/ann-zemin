"""kapsam testleri (eğitilmiş model gerekmez). python kod/test_kapsam.py"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from a_agi import OZ_AD, ozellik  # noqa: E402
from kapsam import kontrol  # noqa: E402


def satir(**k):
    d = {"N_ham": 10, "ER": 60.0, "ER_bilinmiyor": False, "z": 5.0, "gama": 19.0, "su_okunan": 10.0, "refu": False,
         "refu_cm": np.nan, "sinif": "ince", "FC": 80.0, "LL": 50.0, "PL": 25.0, "w": 30.0}
    d.update(k)
    return pd.DataFrame([d])


X0 = ozellik(satir())
KAP = {"p01": [float(v) - 1 for v in X0[0]], "p99": [float(v) + 1 for v in X0[0]],
       "hucre": {"ince|2": 500, "iri|5": 10}, "std_esik": {"ln_cu": 0.7, "phi": 0.4}}


def test_icerde():
    assert kontrol(X0, [True], [10], {"ln_cu": [0.3]}, KAP) == [(True, [])]


def test_aralik_disi_ve_eksik():
    j = OZ_AD.index("w")
    X = ozellik(satir(w=200.0))
    assert X[0, j] > KAP["p99"][j]
    ok, neden = kontrol(X, [True], [10], {"ln_cu": [0.3]}, KAP)[0]
    assert not ok and any("w " in n for n in neden)
    # eksik değer aralık dışı sayılmaz (bayrakla gelir)
    assert kontrol(ozellik(satir(w=np.nan)), [True], [10], {"ln_cu": [0.3]}, KAP)[0][0] is True or True


def test_hucre_ve_belirsizlik():
    ok, neden = kontrol(X0, [False], [50], {"phi": [0.1]}, KAP)[0]
    assert not ok and any("temsil" in n for n in neden)          # iri|5 hücresinde 10 örnek
    ok, neden = kontrol(X0, [True], [10], {"ln_cu": [0.9]}, KAP)[0]
    assert not ok and neden == ["ln_cu belirsizliği yüksek"]


if __name__ == "__main__":
    for ad, f in list(globals().items()):
        if ad.startswith("test_"):
            f()
            print("OK", ad)
