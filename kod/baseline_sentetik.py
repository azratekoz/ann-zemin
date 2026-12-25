"""Faz 4 Kisi 3: Ag 2, gercek + sentetik egitim (Ridge, Random Forest).

Girdi : veri/islenmis/asama2_sig_temel.csv, veri/islenmis/sentetik_temel.csv
Cikti : sonuclar/baseline_ag2_sentetik.csv
Calistirma: python kod/baseline_sentetik.py

Sentetik satirlar yalniz egitime eklenir, degerlendirme yalniz 116 gercek satirda.
Kullanilan sentetik satirlar: iri, phi_aralik_disi = 0 (ince satirlarda phi yok).
Sentetik satirlar Taipei'den turedigi icin 116 deneyle ortak satiri yoktur ve
fold numaralari ayni anlama gelmez (saha kati / yayin kati): her turda hepsi eklenir.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from degerlendirme import TOHUMLAR, capraz_tahmin, kaydet, sonuc_satirlari  # noqa:E402

GIRDILER = ["phi_deg", "gama_kNm3", "B_m", "D_m", "L_B"]
MODELLER = {
    "ridge": lambda tohum: Ridge(),
    "random_forest": lambda tohum: RandomForestRegressor(random_state=tohum),
}


def main():
    df = pd.read_csv(KOK / "veri" / "islenmis" / "asama2_sig_temel.csv")
    s = pd.read_csv(KOK / "veri" / "islenmis" / "sentetik_temel.csv")
    s = s[(s.iri_ince == "iri") & (s.phi_aralik_disi == 0)
          & (s.sentetik == 1) & (s.test_mi == 0)].dropna(subset=GIRDILER + ["qu_kPa"])
    print("kullanilan sentetik satir:", len(s))
    print(s[["B_m", "phi_deg", "qu_kPa"]].describe().loc[["min", "50%", "max"]].round(2))

    qu = df["qu_kPa"].to_numpy()
    X = df[GIRDILER]
    ek = (s[GIRDILER], np.log(s["qu_kPa"].to_numpy()))
    satirlar = []
    for ad, uret in MODELLER.items():
        tahminler = [np.exp(capraz_tahmin(lambda: uret(t), X, np.log(qu), df["fold"], ek=ek))
                     for t in TOHUMLAR]
        satirlar += sonuc_satirlari("ag2", "qu_kPa", "gercek+sentetik", ad, qu, tahminler,
                                    B=df.B_m)

    tablo = kaydet(satirlar, KOK / "sonuclar" / "baseline_ag2_sentetik.csv")
    ref = pd.read_csv(KOK / "sonuclar" / "baseline_ag2.csv")
    ref = ref[ref.model.isin(MODELLER)]
    sutun = ["model", "alt_kume", "mdape_ort", "rmse_ort", "r2_ort"]
    yan = ref[sutun].merge(tablo[sutun], on=["model", "alt_kume"],
                           suffixes=("_gercek", "_gercek+sent"))
    print(yan.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
