"""Faz 5: yardımcı çıktı, zemin sınıfı (iri / ince), Taipei.

Sınıf USCS'ten gelir ve tane boyu (kum/silt/kil yüzdesi) ile belirlenir; bu yüzden tane boyu
sütunları ve uscs girdi DEĞİLDİR. Ana girdi seti yalnız sahada bilinenlerdir: SPT N, derinlik,
yeraltı suyu derinliği, γ. İkinci set PI ekler (PI sınıflandırmada kullanılan bir lab deneyidir,
bu yüzden ana sonuç sayılmaz). Katlar saha bazlı (dosyadaki fold).
Sonuçlardan ÖNCE sabitlenen ayarlar: [girdi, 8, 1], tanh, Adam 0,01, batch 16, en çok 500 epoch,
sabır 50, dengeli sınıf ağırlığı. Ayar araması yok.

Çalıştırma: python kod/deney_zemin_sinifi.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent))
from degerlendirme import TOHUMLAR, ic_dogrulama_ayir, kat_ayir  # noqa: E402
from mlp_sinif import IkiliMLP, sinif_agirligi  # noqa: E402
from sinif_ortak import KOK, ortam, tablola  # noqa: E402

SETLER = {"saha": ["spt_n", "derinlik_m", "yasu_derinligi_m", "gama_kullanilan"]}
SETLER["saha_pi"] = SETLER["saha"] + ["pi"]
SINIFLAR = ("iri", "ince")


def main():
    df = pd.read_csv(KOK / "veri" / "islenmis" / "asama1_hazir.csv")
    df = df[df.iri_ince.notna()].dropna(subset=SETLER["saha_pi"]).reset_index(drop=True)
    y = (df.iri_ince == "ince").to_numpy(int)
    olculer, matrisler = [], []
    for ad, girdi in SETLER.items():
        X = df[girdi].to_numpy(float)
        t = {m: np.zeros((len(TOHUMLAR), len(y)), dtype=int)
             for m in ("cogunluk", "lojistik", "random_forest", "mlp")}
        for _, egitim, test in kat_ayir(df["fold"]):
            for s, tohum in enumerate(TOHUMLAR):
                ie, iv = ic_dogrulama_ayir(df["saha"], egitim, tohum)
                o = StandardScaler().fit(X[ie])
                ag = IkiliMLP([len(girdi), 8, 1], w=sinif_agirligi(y[ie], 2), gizli="tanh", tohum=tohum)
                ag.egit(o.transform(X[ie]).T, y[ie][None], o.transform(X[iv]).T, y[iv][None],
                        optimizer="adam", eta=1e-2, batch=16, epoch=500, sabir=50)
                t["mlp"][s, test] = ag.tahmin(o.transform(X[test]).T)[0] >= 0.5
                o = StandardScaler().fit(X[egitim])
                Xe, Xt = o.transform(X[egitim]), o.transform(X[test])
                t["cogunluk"][s, test] = np.bincount(y[egitim]).argmax()
                t["lojistik"][s, test] = LogisticRegression(class_weight="balanced", max_iter=5000).fit(
                    Xe, y[egitim]).predict(Xt)
                t["random_forest"][s, test] = RandomForestClassifier(
                    class_weight="balanced", random_state=tohum).fit(Xe, y[egitim]).predict(Xt)
        o, m = tablola(f"zemin_{ad}", y, t, SINIFLAR, {"tumu": np.ones(len(y), bool)})
        olculer.append(o)
        matrisler.append(m)
    olcu, matris = pd.concat(olculer), pd.concat(matrisler)
    olcu.round(4).to_csv(KOK / "sonuclar" / "zemin_sinifi.csv", index=False)
    matris.round(2).to_csv(KOK / "sonuclar" / "zemin_sinifi_karisiklik.csv", index=False)
    print("satır:", len(y), "ince:", int(y.sum()), "iri:", int((y == 0).sum()))
    print(olcu[["gorev", "model", "dogruluk", "makro_f1", "makro_f1_std", "f1_iri", "f1_ince",
                "recall_iri"]].round(3).to_string(index=False))
    print(matris[matris.model == "mlp"].to_string(index=False))
    print(ortam())


if __name__ == "__main__":
    main()
