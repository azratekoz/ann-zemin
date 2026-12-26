"""degerlendirme.py testleri. Çalıştırma: python kod/test_degerlendirme.py"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from degerlendirme import (alt_kumeler, capraz_tahmin, ic_dogrulama_ayir, kat_ayir,  # noqa: E402
                           metrikler, sonuc_satirlari)
from formuller import FORMULLER  # noqa: E402

KOK = Path(__file__).resolve().parent.parent


def test_elle_hesap():
    m = metrikler([100, 200, 400], [110, 180, 400])
    assert np.isclose(m["mdape"], 10.0)
    assert np.isclose(m["rmse"], np.sqrt(500 / 3))
    assert np.isclose(m["mae"], 10.0)
    assert np.isclose(m["r2"], 1 - 500 / np.sum((np.array([100, 200, 400]) - 700 / 3) ** 2))


def test_formul_ozetiyle_uyum():
    df = pd.read_csv(KOK / "veri" / "islenmis" / "asama2_sig_temel.csv")
    ozet = pd.read_csv(KOK / "sonuclar" / "formul_hata_ozet.csv").set_index("formul")
    for ad, f in FORMULLER.items():
        t = f(df.B_m.values, df.D_m.values, df.L_B.values, df.gama_kNm3.values, df.phi_deg.values)
        m = metrikler(df.qu_kPa, t)
        assert abs(m["mdape"] - ozet.loc[ad, "mdape_yuzde"]) < 0.001
        assert abs(m["rmse"] - ozet.loc[ad, "rmse_kPa"]) < 0.001
        assert abs(m["r2"] - ozet.loc[ad, "r2"]) < 0.001


def test_alt_kumeler_ve_katlar():
    df = pd.read_csv(KOK / "veri" / "islenmis" / "asama2_sig_temel.csv")
    a = alt_kumeler(df.B_m)
    assert a["B<=0.3"].sum() == 64 and a["B>0.3"].sum() == 52
    for _, egitim, test in kat_ayir(df.fold):
        assert not set(df.kaynak_yayin.iloc[egitim]) & set(df.kaynak_yayin.iloc[test])


def test_sizinti_yok():
    """Test satırının hedefi değişse de o satırın tahmini değişmemeli."""
    from sklearn.linear_model import Ridge
    rng = np.random.default_rng(0)
    X, y, fold = rng.random((30, 3)), rng.random(30), np.arange(30) % 5
    ilk = capraz_tahmin(Ridge, X, y, fold)
    y2 = y.copy()
    y2[fold == 0] += 1000
    assert np.allclose(ilk[fold == 0], capraz_tahmin(Ridge, X, y2, fold)[fold == 0])
    # fold_ek verilirse test katının ek satırları eğitime girmez
    ek = (X, y2, fold)
    assert np.allclose(capraz_tahmin(Ridge, X, y, fold, ek=ek)[fold == 0],
                       capraz_tahmin(Ridge, X, y, fold, ek=(X, np.where(fold == 0, -999, y2), fold))[fold == 0])


def test_sonuc_satirlari():
    s = sonuc_satirlari("ag1", "cu_kpa", "gercek", "deneme", [0, 1, 2], [[0, 1, 2]], mdape=False)
    assert len(s) == 1 and s[0]["rmse_ort"] == 0 and np.isnan(s[0]["mdape_ort"])


def test_ic_dogrulama():
    """Ağ 1 ve Ağ 2: grup bölünmez, dış test satırı girmez, sonuç tekrarlanır."""
    for dosya, sutun in (("asama2_sig_temel", "kaynak_yayin"), ("asama1_etiketli", "saha")):
        df = pd.read_csv(KOK / "veri" / "islenmis" / f"{dosya}.csv")
        for _, egitim, test in kat_ayir(df.fold):
            for tohum in range(42, 47):
                eg, dog = ic_dogrulama_ayir(df[sutun], egitim, tohum)
                assert len(eg) and len(dog)
                assert sorted([*eg, *dog]) == sorted(egitim)
                assert not set(dog) & set(test)
                assert not set(df[sutun].iloc[eg]) & set(df[sutun].iloc[dog])
                assert np.array_equal(dog, ic_dogrulama_ayir(df[sutun], egitim, tohum)[1])


if __name__ == "__main__":
    for ad, f in list(globals().items()):
        if ad.startswith("test_"):
            f()
            print("GEÇTİ", ad)
