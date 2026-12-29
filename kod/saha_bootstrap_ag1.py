"""Faz 5: Ağ 1 MLP ile baseline farkının sahaya göre belirsizliği (dış test sonrası).

Çalıştırma: python kod/saha_bootstrap_ag1.py   (önce degerlendir_mlp_ag1.py koşulmuş olmalı)

mlp_ag1_kiyas.csv'deki std yalnız tohum rastgeleliğini ölçer. Burada sahalar yerine
koyarak 10 000 kez yeniden örneklenir ve RMSE farkının (MLP - baseline, A seti) %95
aralığı bulunur. Hiçbir ayar seçiminde kullanılmaz, MLP yeniden eğitilmez.
Dış test görüldükten SONRA eklendi; keşif amaçlıdır.

Hata: satır başına karesel hata, 5 tohumun ortalaması. Bu yüzden RMSE'ler
mlp_ag1.csv'deki tohum ortalamalarından üçüncü ondalıkta ayrılabilir.
Çıktı: sonuclar/mlp_ag1_saha_bootstrap.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from baseline_ag1 import GOREVLER, KOK, SET_A, VERI, gorev_verisi, model_uret  # noqa: E402
from degerlendirme import TOHUMLAR, capraz_tahmin  # noqa: E402

N = 10_000
CIFTLER = [("phi_tumu", "GB"), ("phi_aralik_ici", "RF"), ("cu", "RF"), ("cu", "GB")]


def main():
    df = pd.read_csv(VERI)
    tahmin = pd.read_csv(KOK / "sonuclar" / "mlp_ag1_tahmin.csv")
    satirlar = []
    for gorev, ad in CIFTLER:
        d = gorev_verisi(df, gorev)
        y = d[GOREVLER[gorev]["hedef"]].to_numpy(float)
        t = tahmin[tahmin.gorev == gorev].reset_index(drop=True)
        assert np.allclose(t.gercek, y, atol=1e-2), "satır sırası farklı"
        kare = {"mlp": np.mean([(t[f"MLP_A_{s}"] - y) ** 2 for s in TOHUMLAR], axis=0),
                "baseline": np.mean([(capraz_tahmin(lambda: model_uret(ad, s, gorev), d[SET_A], y,
                                                    d.fold) - y) ** 2 for s in TOHUMLAR], axis=0)}
        saha = pd.DataFrame(kare).groupby(d.saha).agg(["sum"]).droplevel(1, axis=1)
        n = d.groupby("saha").size().to_numpy()
        i = np.random.default_rng(0).integers(0, len(n), (N, len(n)))

        def rmse(k):
            return np.sqrt(saha[k].to_numpy()[i].sum(1) / n[i].sum(1))

        fark = rmse("mlp") - rmse("baseline")
        satirlar.append({"gorev": gorev, "baseline": ad, "saha": len(n),
                         "fark": np.sqrt(kare["mlp"].mean()) - np.sqrt(kare["baseline"].mean()),
                         "alt_95": np.percentile(fark, 2.5), "ust_95": np.percentile(fark, 97.5),
                         "mlp_iyi_saha": int((saha["mlp"] < saha["baseline"]).sum())})
    tablo = pd.DataFrame(satirlar).round(3)
    tablo.to_csv(KOK / "sonuclar" / "mlp_ag1_saha_bootstrap.csv", index=False)
    print(tablo.to_string(index=False))


if __name__ == "__main__":
    main()
