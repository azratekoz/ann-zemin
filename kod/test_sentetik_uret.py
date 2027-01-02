"""sentetik_uret testleri. python kod/test_sentetik_uret.py"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sentetik_uret import uret  # noqa: E402


def test_ayni_tohum_ayni_veri():
    a, b = uret(30, 7), uret(30, 7)
    pd.testing.assert_frame_equal(a, b)
    assert not uret(30, 8).equals(a)


def test_kurallar():
    d = uret(300, 3)
    s = d.drop_duplicates("saha_id")
    assert s.sinif4.isin(["yuzeysel", "radye", "radye+iyilestirme", "kazikli"]).all()
    # etiket: ince noktada cu, iri noktada phi; dolguda ikisi de yok
    dd = d[~d.dolgu]
    assert dd[dd.sinif == "ince"].cu_gercek.notna().all() and dd[dd.sinif == "ince"].phi_gercek.isna().all()
    assert dd[dd.sinif == "iri"].phi_gercek.notna().all() and d[d.dolgu].cu_gercek.isna().all()
    # refü: ham N 50'de kesilir ve penetrasyon yazılır
    assert d.N_ham.max() <= 50 and d[d.refu].refu_cm.between(1, 44).all()
    # eksik değer doldurulmaz, bayrak doğru
    for c in ("gama", "LL", "PL", "FC", "w"):
        assert (d[c].isna() == d[c + "_eksik"]).all()
    # ER bilinmiyorsa ER boş
    assert d[d.ER_bilinmiyor].ER.isna().all() and d[~d.ER_bilinmiyor].ER.between(45, 90).all()
    # kil korelasyonu saha başına tek katsayı
    assert (d.groupby("saha_id").k_cu.nunique() == 1).all()


def test_dogrulama_farkli_katsayi():
    e, v = uret(200, 1), uret(200, 2, "dogrulama")
    ke, kv = e.drop_duplicates("saha_id").k_cu, v.drop_duplicates("saha_id").k_cu
    assert ke.between(3.5, 6.5).all() and not kv.between(3.5, 6.5).any()


if __name__ == "__main__":
    for ad, f in list(globals().items()):
        if ad.startswith("test_"):
            f()
            print("OK", ad)
