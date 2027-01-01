"""Faz 4 Kişi 1: Ağ 2 baseline, 116 gerçek deney.

Girdi : veri/islenmis/asama2_sig_temel.csv
Çıktı : sonuclar/baseline_ag2.csv
Çalıştırma: python kod/baseline_ag2.py

Formüller (Terzaghi, Meyerhof, Vesić) eğitim gerektirmez. Ridge, Random Forest
ve Gradient Boosting ln(qu) tahmin eder, metrikler kPa üzerinden hesaplanır.
Hiperparametre ayarı yapılmaz: scikit-learn varsayılanları kullanılır (aynı
katlarda ayar yapmak hatayı olduğundan düşük gösterirdi).
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from degerlendirme import TOHUMLAR, capraz_tahmin, kaydet, sonuc_satirlari  # noqa: E402
from formuller import FORMULLER  # noqa: E402

GIRDILER = ["phi_deg", "gama_kNm3", "B_m", "D_m", "L_B"]
MODELLER = {
    "ridge": lambda tohum: Ridge(),
    "random_forest": lambda tohum: RandomForestRegressor(random_state=tohum),
    "gradient_boosting": lambda tohum: GradientBoostingRegressor(random_state=tohum),
}


def main():
    df = pd.read_csv(KOK / "veri" / "islenmis" / "asama2_sig_temel.csv")
    qu = df["qu_kPa"].to_numpy()
    X = df[GIRDILER]
    satirlar = []

    for ad, f in FORMULLER.items():
        t = f(df.B_m.values, df.D_m.values, df.L_B.values,
              df.gama_kNm3.values, df.phi_deg.values)
        satirlar += sonuc_satirlari("ag2", "qu_kPa", "gercek", ad, qu, [t], B=df.B_m)

    for ad, uret in MODELLER.items():
        tahminler = [np.exp(capraz_tahmin(lambda: uret(s), X, np.log(qu), df["fold"]))
                     for s in TOHUMLAR]
        satirlar += sonuc_satirlari("ag2", "qu_kPa", "gercek", ad, qu, tahminler, B=df.B_m)

    tablo = kaydet(satirlar, KOK / "sonuclar" / "baseline_ag2.csv")
    print(tablo[["model", "alt_kume", "n", "mdape_ort", "rmse_ort", "r2_ort"]].to_string(index=False))


if __name__ == "__main__":
    main()
