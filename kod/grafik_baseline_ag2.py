"""Faz 4 Kisi 3: gercek ve tahmin qu dagilim grafigi (Ag 2, 116 deney).

Cikti: sonuclar/baseline_ag2_dagilim.png
Calistirma: python kod/grafik_baseline_ag2.py
Paneller: Terzaghi, Random Forest (yalniz gercek), Random Forest (gercek + sentetik).
Random Forest icin TOHUMLAR[0] kullanilir.
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from degerlendirme import TOHUMLAR, capraz_tahmin  # noqa:E402
from formuller import FORMULLER  # noqa: E402

GIRDILER = ["phi_deg", "gama_kNm3", "B_m", "D_m", "L_B"]


def main():
    df = pd.read_csv(KOK / "veri" / "islenmis" / "asama2_sig_temel.csv")
    s = pd.read_csv(KOK / "veri" / "islenmis" / "sentetik_temel.csv")
    s = s[(s.iri_ince == "iri") & (s.phi_aralik_disi == 0)
          & (s.sentetik == 1) & (s.test_mi == 0)].dropna(subset=GIRDILER + ["qu_kPa"])
    qu = df["qu_kPa"].to_numpy()
    X = df[GIRDILER]
    t0 = TOHUMLAR[0]
    ek = (s[GIRDILER], np.log(s["qu_kPa"].to_numpy()))

    tahmin = {
        "Terzaghi": FORMULLER["terzaghi"](df.B_m.values, df.D_m.values, df.L_B.values,
                                          df.gama_kNm3.values, df.phi_deg.values),
        "Random Forest (yalniz gercek)": np.exp(capraz_tahmin(
            lambda: RandomForestRegressor(random_state=t0), X, np.log(qu), df["fold"])),
        "Random Forest (gercek + sentetik)": np.exp(capraz_tahmin(
            lambda: RandomForestRegressor(random_state=t0), X, np.log(qu), df["fold"], ek=ek)),
    }

    kucuk = df.B_m.values <= 0.3
    lo, hi = 30, 6000
    fig, eksenler = plt.subplots(1, 3, figsize=(15, 5), sharex=True, sharey=True)
    for ax, (ad, t) in zip(eksenler, tahmin.items()):
        ax.scatter(qu[kucuk], t[kucuk], s=22, alpha=0.75, label="B <= 0,3 m (64)")
        ax.scatter(qu[~kucuk], t[~kucuk], s=22, alpha=0.75, label="B > 0,3 m (52)")
        ax.plot([lo, hi], [lo, hi], "k--", lw=1)
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xlim(lo, hi)
        ax.set_ylim(lo, hi)
        ax.set_title(ad)
        ax.set_xlabel("Gercek qu (kPa)")
    eksenler[0].set_ylabel("Tahmin qu (kPa)")
    eksenler[0].legend(loc="upper left")
    fig.tight_layout()
    yol = KOK / "sonuclar" / "baseline_ag2_dagilim.png"
    fig.savefig(yol, dpi=150)
    print("yazildi:", yol)
    for ad, t in tahmin.items():
        print(ad, "en kucuk/en buyuk tahmin:", round(float(t.min()), 1), round(float(t.max()), 1))


if __name__ == "__main__":
    main()
