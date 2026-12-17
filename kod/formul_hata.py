"""Üç taşıma gücü formülünü 116 deneyde çalıştırır ve hatalarını yazar.

Girdi : veri/islenmis/asama2_sig_temel.csv
Çıktı : sonuclar/formul_hata_116.csv  (deney bazında gerçek qu, tahminler, oranlar)
        sonuclar/formul_hata_ozet.csv (formül bazında özet metrikler)
Karar kuralı: ortanca mutlak yüzde hatası (MdAPE) en düşük formül ana etiket olur;
fark 2 puandan azsa Meyerhof.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from formuller import FORMULLER  # noqa: E402

df = pd.read_csv(KOK / "veri" / "islenmis" / "asama2_sig_temel.csv")
cikti = df[["id", "kaynak", "fold", "temel_genislik", "temel_derinlik", "L_B",
            "birim_hacim_agirlik", "phi"]].copy()
cikti["qu_gercek"] = df["qu"]

ozet = []
for ad, f in FORMULLER.items():
    tahmin = f(df.temel_genislik.values, df.temel_derinlik.values, df.L_B.values,
               df.birim_hacim_agirlik.values, df.phi.values)
    oran = tahmin / df["qu"].values
    ape = np.abs(tahmin - df["qu"].values) / df["qu"].values * 100
    cikti[f"qu_{ad}"] = tahmin.round(2)
    cikti[f"oran_{ad}"] = oran.round(4)
    cikti[f"ape_{ad}"] = ape.round(2)
    hata = tahmin - df["qu"].values
    ozet.append({
        "formul": ad,
        "mdape_yuzde": np.median(ape),
        "ortanca_oran": np.median(oran),
        "mape_yuzde": ape.mean(),
        "rmse_kPa": np.sqrt((hata ** 2).mean()),
        "mae_kPa": np.abs(hata).mean(),
        "r2": 1 - (hata ** 2).sum() / ((df["qu"] - df["qu"].mean()) ** 2).sum(),
        "fazla_tahmin_orani": (oran > 1).mean(),
    })

(KOK / "sonuclar").mkdir(exist_ok=True)
cikti.to_csv(KOK / "sonuclar" / "formul_hata_116.csv", index=False)
ozet = pd.DataFrame(ozet).round(3)
ozet.to_csv(KOK / "sonuclar" / "formul_hata_ozet.csv", index=False)
print(ozet.to_string(index=False))
