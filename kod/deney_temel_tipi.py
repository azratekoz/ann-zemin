"""Faz 5 (5F): temel tipi sınıflandırması, 116 gerçek deney.

Etiket ölçülen qu'dan Karar 3 kuralıyla türetilir: model kuralı geri öğrenir.
116 deneyde yeraltı suyu sütunu yoktur, su kuralı uygulanmaz.
Sonuçlardan ÖNCE sabitlenen ayarlar: Ağ 2 ile aynı (Adam 0,01, batch 16, en çok 500 epoch,
sabır 50, tanh, kat başına 8-8 veya 32-32 yalnız iç doğrulamayla), α = 1, dengeli sınıf ağırlığı.
Ana model "mlp_softmax_basi"; diğerleri karşılaştırma.

Çalıştırma: python kod/deney_temel_tipi.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent))
from baseline_ag2 import GIRDILER, MODELLER  # noqa: E402
from degerlendirme import TOHUMLAR, capraz_tahmin, ic_dogrulama_ayir, kat_ayir  # noqa: E402
from formuller import qu_terzaghi  # noqa: E402
from mlp_sinif import CokGorevliMLP, sinif_agirligi  # noqa: E402
from sinif_ortak import KOK, ortam, tablola  # noqa: E402
from temel_tipi import SINIFLAR, temel_tipi  # noqa: E402

GIZLI = {"8-8": [8, 8], "32-32": [32, 32]}


def main():
    df = pd.read_csv(KOK / "veri" / "islenmis" / "asama2_sig_temel.csv")
    X, qu = df[GIRDILER].to_numpy(float), df["qu_kPa"].to_numpy(float)
    y, sinif = np.log(qu), temel_tipi(qu)
    bos = lambda: np.zeros((len(TOHUMLAR), len(y)), dtype=int)
    t = {m: bos() for m in ("cogunluk", "lojistik", "random_forest", "mlp_softmax_basi")}
    reg = np.zeros((len(TOHUMLAR), len(y)))

    for kat, egitim, test in kat_ayir(df["fold"]):
        aday = {a: [] for a in GIZLI}
        for s, tohum in enumerate(TOHUMLAR):
            ie, iv = ic_dogrulama_ayir(df["kaynak_yayin"], egitim, tohum)
            olcek = StandardScaler().fit(X[ie])
            mu, sd = y[ie].mean(), y[ie].std()
            hedef = lambda i: np.vstack([(y[i] - mu) / sd, np.eye(3)[sinif[i]].T])
            for a, gizli in GIZLI.items():
                ag = CokGorevliMLP([5, *gizli, 4], w=sinif_agirligi(sinif[ie], 3), gizli="tanh", tohum=tohum)
                g = ag.egit(olcek.transform(X[ie]).T, hedef(ie), olcek.transform(X[iv]).T, hedef(iv),
                            optimizer="adam", eta=1e-2, batch=16, epoch=500, sabir=50)
                Z = olcek.transform(X[test]).T
                aday[a].append((min(g["dogrulama"]), ag.sinif_tahmini(Z), np.exp(ag.tahmin(Z)[0] * sd + mu)))
            # karşılaştırma modelleri dış eğitimin tamamıyla
            o = StandardScaler().fit(X[egitim])
            Xe, Xt = o.transform(X[egitim]), o.transform(X[test])
            t["cogunluk"][s, test] = np.bincount(sinif[egitim]).argmax()
            t["lojistik"][s, test] = LogisticRegression(class_weight="balanced", max_iter=5000).fit(
                Xe, sinif[egitim]).predict(Xt)
            t["random_forest"][s, test] = RandomForestClassifier(
                class_weight="balanced", random_state=tohum).fit(Xe, sinif[egitim]).predict(Xt)
        secilen = min(aday, key=lambda a: np.median([v[0] for v in aday[a]]))
        for s in range(len(TOHUMLAR)):
            t["mlp_softmax_basi"][s, test], reg[s, test] = aday[secilen][s][1:]
        print(f"kat {kat}: seçilen {secilen}", flush=True)

    # qu'yu tahmin edip kuralı uygulamak
    t["kural_terzaghi"] = [temel_tipi(qu_terzaghi(df.B_m.values, df.D_m.values, df.L_B.values,
                                                  df.gama_kNm3.values, df.phi_deg.values))]
    ag2 = pd.read_csv(KOK / "sonuclar" / "mlp_ag2_tahmin.csv")
    assert (ag2.id == df.id).all()
    t["kural_mlp_ag2"] = [temel_tipi(ag2[f"mlp_{s}"]) for s in TOHUMLAR]
    t["kural_rf_regresyon"] = [temel_tipi(np.exp(capraz_tahmin(
        lambda: MODELLER["random_forest"](s), X, y, df["fold"]))) for s in TOHUMLAR]
    t["kural_mlp_regresyon_basi"] = [temel_tipi(r) for r in reg]

    alt = {"tumu": np.ones(len(y), bool), "B<=0.3": (df.B_m <= 0.3).to_numpy(),
           "B>0.3": (df.B_m > 0.3).to_numpy()}
    olcu, matris = tablola("temel_tipi", sinif, t, SINIFLAR, alt)
    olcu.round(4).to_csv(KOK / "sonuclar" / "temel_tipi.csv", index=False)
    matris.round(2).to_csv(KOK / "sonuclar" / "temel_tipi_karisiklik.csv", index=False)
    print(olcu[["model", "alt_kume", "dogruluk", "makro_f1", "makro_f1_std", "f1_yeterli", "f1_radye",
                "f1_kazikli"]].round(3).to_string(index=False))
    print(matris[(matris.alt_kume == "tumu") & (matris.model == "mlp_softmax_basi")].to_string(index=False))
    print(ortam())


if __name__ == "__main__":
    main()
