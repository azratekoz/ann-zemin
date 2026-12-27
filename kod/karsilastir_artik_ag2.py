"""Faz 5 Kisi 3 (5G-3): Ag 2, dogrudan ln(qu) vs formul + artik ogrenme (MLP, Ridge, RF).

Calistirma: python kod/karsilastir_artik_ag2.py            (ilk tur girdileri)
            python kod/karsilastir_artik_ag2.py --donusum  (ikinci tur girdileri)
            python kod/karsilastir_artik_ag2.py --hizli    (yalniz kod denemesi)

dogrudan:      model ln(qu) ogrenir (kod/degerlendir_mlp_ag2.py ile ayni).
formul+artik:  model r = ln(qu) - ln(qu_Terzaghi) ogrenir; tahmin = qu_Terzaghi * exp(r_tahmin).
Terzaghi'de ogrenilen parametre yoktur (satir bazinda formul), bu yuzden hedef icin
egitim/test sizintisi olmaz. Ayarlar, mimariler, tohumlar, katlar ve girdi donusumu
kod/degerlendir_mlp_ag2.py ile ayni; mlp_kosu kod/karsilastir_sentetik_ag2.py'den gelir.
"""
import platform
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn

sys.path.insert(0, str(Path(__file__).resolve().parent))
from baseline_ag2 import GIRDILER, MODELLER  # noqa: E402
from degerlendir_mlp_ag2 import (DONUSUM, EK, EPOCH, KOK_CIKTI, SABIR,  # noqa: E402
                                 donustur)
from degerlendirme import (TOHUMLAR, capraz_tahmin, kaydet,  # noqa: E402
                           sonuc_satirlari)
from formuller import FORMULLER  # noqa: E402
from karsilastir_sentetik_ag2 import mlp_kosu  # noqa: E402

KOK = Path(__file__).resolve().parent.parent


def main():
    (KOK_CIKTI / "sonuclar").mkdir(parents=True, exist_ok=True)
    (KOK_CIKTI / "veri" / "islenmis").mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(KOK / "veri" / "islenmis" / "asama2_sig_temel.csv")
    X = donustur(df) if DONUSUM else df[GIRDILER].to_numpy(float)
    qu = df["qu_kPa"].to_numpy(float)
    terz = FORMULLER["terzaghi"](df.B_m.values, df.D_m.values, df.L_B.values,
                                 df.gama_kNm3.values, df.phi_deg.values)
    assert np.all(terz > 0)
    y = np.log(qu)
    r = y - np.log(terz)

    satirlar = sonuc_satirlari("ag2", "qu_kPa", "formul", "terzaghi", qu, [terz], B=df.B_m)
    secimler = {}
    for veri, hedef, carp in (("dogrudan", y, 1.0), ("formul+artik", r, terz)):
        mlp, mlp88, secim = mlp_kosu(df, X, hedef, None, None)
        secimler[veri] = secim
        tahminler = {"mlp": [carp * t for t in mlp],
                     "mlp_tanh_8_8": [carp * t for t in mlp88]}
        for ad in ("ridge", "random_forest"):
            uret = MODELLER[ad]
            tahminler[ad] = [carp * np.exp(capraz_tahmin(lambda: uret(t), X, hedef, df["fold"]))
                             for t in TOHUMLAR]
        for ad, t in tahminler.items():
            satirlar += sonuc_satirlari("ag2", "qu_kPa", veri, ad, qu, t, B=df.B_m)

    tablo = kaydet(satirlar, KOK_CIKTI / "sonuclar" / f"mlp_ag2_artik{EK}.csv")
    (KOK_CIKTI / "veri" / "islenmis" / f"kontrol_mlp_ag2_artik{EK}.md").write_text(f"""# Kontrol notu: Ağ 2, doğrudan ln(qu) ve formül + artık öğrenme (MLP, Ridge, RF)

Betik: `kod/karsilastir_artik_ag2.py`. Ayarlar `kod/degerlendir_mlp_ag2.py` ile aynı: Adam, η = 0,01,
batch 16, en çok {EPOCH} epoch, erken durdurma sabır {SABIR}, tanh + Xavier, tohumlar 42-46, yayın bazlı katlar.
Girdiler: {"phi, gama, ln B, D/B, L/B (ikinci tur)" if DONUSUM else "phi, gama, B, D, L/B (ilk tur)"}.
Doğrudan: hedef ln(qu). Formül + artık: hedef ln(qu) - ln(qu_Terzaghi); tahmin qu_Terzaghi * exp(artık tahmini).
Terzaghi satır bazında hesaplanan bir formüldür, öğrenilen parametresi yoktur; hedef için sızıntı olmaz.
Mimari seçimi (kat: mimari), doğrudan: {secimler["dogrudan"]}; formül + artık: {secimler["formul+artik"]}.

Ortam: Python {platform.python_version()}, numpy {np.__version__}, pandas {pd.__version__}, \
scikit-learn {sklearn.__version__}, {platform.platform()}.
""", encoding="utf-8")
    print(tablo[["veri", "model", "alt_kume", "n", "mdape_ort", "mdape_std", "rmse_ort", "r2_ort"]]
          .to_string(index=False))
    print("Bitti:", KOK_CIKTI)


if __name__ == "__main__":
    main()
