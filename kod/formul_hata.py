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
cikti = df[["id", "kaynak_yayin", "fold", "B_m", "D_m", "L_B",
            "gama_kNm3", "phi_deg"]].copy()
cikti["qu_gercek"] = df["qu_kPa"]

ozet = []
for ad, f in FORMULLER.items():
    tahmin = f(df.B_m.values, df.D_m.values, df.L_B.values,
               df.gama_kNm3.values, df.phi_deg.values)
    oran = tahmin / df["qu_kPa"].values
    ape = np.abs(tahmin - df["qu_kPa"].values) / df["qu_kPa"].values * 100
    cikti[f"qu_{ad}"] = tahmin.round(2)
    cikti[f"oran_{ad}"] = oran.round(4)
    cikti[f"ape_{ad}"] = ape.round(2)
    hata = tahmin - df["qu_kPa"].values
    ozet.append({
        "formul": ad,
        "mdape_yuzde": np.median(ape),
        "ortanca_oran": np.median(oran),
        "mape_yuzde": ape.mean(),
        "rmse_kPa": np.sqrt((hata ** 2).mean()),
        "mae_kPa": np.abs(hata).mean(),
        "r2": 1 - (hata ** 2).sum() / ((df["qu_kPa"] - df["qu_kPa"].mean()) ** 2).sum(),
        "fazla_tahmin_orani": (oran > 1).mean(),
    })

(KOK / "sonuclar").mkdir(exist_ok=True)
cikti.to_csv(KOK / "sonuclar" / "formul_hata_116.csv", index=False)
ozet = pd.DataFrame(ozet).round(3)
ozet.to_csv(KOK / "sonuclar" / "formul_hata_ozet.csv", index=False)
print(ozet.to_string(index=False))
