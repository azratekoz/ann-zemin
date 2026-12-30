"""Faz 5: ince zemin için ayrı qu modeli (Faz 4'teki Seçenek B), YALNIZ SENTETİK veri.

Etiket qu = 5,7·cu·(1 + 0,3/L_B) + γ·D formülünden gürültü eklenerek üretilmiştir; bu deney
gerçek taşıma gücü doğruluğu ölçmez, formülün ne kadar geri öğrenildiğini gösterir.
Ana Ağ 2 (116 gerçek deney) değişmez. Girdiler cu, γ, B, D, L/B; hedef ln(qu).
Katlar dosyadaki fold (Taipei saha katı). Ayarlar Ağ 2 ile aynı; kat başına 8-8 veya 32-32
yalnız iç doğrulamayla.

Çalıştırma: python kod/deney_ince_qu.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent))
from baseline_ag2 import MODELLER  # noqa: E402
from degerlendirme import (TOHUMLAR, capraz_tahmin, ic_dogrulama_ayir, kat_ayir,  # noqa: E402
                           kaydet, sonuc_satirlari)
from mlp_numpy import MLP  # noqa: E402
from sinif_ortak import KOK, ortam  # noqa: E402

GIRDI = ["cu_kpa", "gama_kNm3", "B_m", "D_m", "L_B"]
MIMARI = {"8-8": [5, 8, 8, 1], "32-32": [5, 32, 32, 1]}


def main():
    df = pd.read_csv(KOK / "veri" / "islenmis" / "sentetik_temel.csv")
    df = df[df.iri_ince == "ince"].reset_index(drop=True)
    X, qu = df[GIRDI].to_numpy(float), df["qu_kPa"].to_numpy(float)
    y = np.log(qu)
    mlp = np.full((len(TOHUMLAR), len(y)), np.nan)
    for _, egitim, test in kat_ayir(df["fold"]):
        aday = {a: [] for a in MIMARI}
        for tohum in TOHUMLAR:
            ie, iv = ic_dogrulama_ayir(df["saha"], egitim, tohum)
            o = StandardScaler().fit(X[ie])
            mu, sd = y[ie].mean(), y[ie].std()
            for a, katmanlar in MIMARI.items():
                ag = MLP(katmanlar, gizli="tanh", tohum=tohum)
                g = ag.egit(o.transform(X[ie]).T, ((y[ie] - mu) / sd)[None],
                            o.transform(X[iv]).T, ((y[iv] - mu) / sd)[None],
                            optimizer="adam", eta=1e-2, batch=16, epoch=500, sabir=50)
                aday[a].append((min(g["dogrulama"]),
                                np.exp(ag.tahmin(o.transform(X[test]).T)[0] * sd + mu)))
        secilen = min(aday, key=lambda a: np.median([v[0] for v in aday[a]]))
        for s in range(len(TOHUMLAR)):
            mlp[s, test] = aday[secilen][s][1]

    formul = 5.7 * df.cu_kpa * (1 + 0.3 / df.L_B) + df.gama_kNm3 * df.D_m
    tahminler = {"formul": [formul.to_numpy()]}
    for ad, uret in MODELLER.items():
        tahminler[ad] = [np.exp(capraz_tahmin(lambda: uret(t), X, y, df["fold"])) for t in TOHUMLAR]
    tahminler["mlp"] = list(mlp)
    satirlar = []
    for ad, t in tahminler.items():
        satirlar += sonuc_satirlari("ag2_ince", "qu_kPa", "sentetik", ad, qu, t)
    tablo = kaydet(satirlar, KOK / "sonuclar" / "ince_qu.csv")
    print(tablo[["model", "n", "mdape_ort", "mdape_std", "rmse_ort", "r2_ort", "mae_ort"]].round(3).to_string(index=False))
    print(ortam())


if __name__ == "__main__":
    main()
