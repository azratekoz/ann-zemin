"""Faz 6 iş 12, dış test: kil ağı ve formüller eğitimde olmayan iki veride.

1) İngiltere (Briggs 2025, SOTON D3369, CC BY-SA; ayrışmış Jura çamurtaşı killeri, 135 çift, Su UU deneyinden).
   Veride yalnız derinlik, Su ve N60 var; PI ve su içeriği YOK. Bu yüzden asıl ağ (N60, PI, w) denenemez.
   Denenenler: yalnız N60 kullanan yöntemler, hepsi Mbarak verisinin tamamıyla kurulur:
   Mbarak'ın yayımlanmış doğrusal formülü, yeniden uydurulan doğrusal, N60'lı küçük ağ (kil_agi ile aynı
   mimari, 5 tohum), N60'lı Random Forest. Stroud PI ister: PI bilinmediği için f1 = 5,0 (4,5-5,5 aralığının
   ortası) alınır ve böyle etiketlenir.
   Veri lisans gereği repoya girmez: python kod/kil_dis_test.py --ingiltere KLASOR  (CHAM_w, OXC_w, WHM_w .csv)
2) Ankara: UD numunelerinde ölçülmüş 4 cu (UU). Asıl ağ sonuclar/kil_agi_agirlik.json'dan (sayfaya girecek
   ağ) okunur. 4 numune metrik için az; tek tek gösterilir. DİKKAT: iki numune GC (killi çakıl, "iri"),
   UU deneyinde phi de bulunmuş (5-9 derece), yani cu_uu saf drenajsız dayanım değildir; UD ile SPT
   derinlikleri aynı değil (0,5-1 m fark).

N60 en çok 50 alınır (kil_hesabi ile aynı). Ankara'da enerji oranı bilinmiyor, N60 = N.
Çıktılar: sonuclar/kil_dis_test.csv, sonuclar/kil_dis_test.md
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression

sys.path.insert(0, str(Path(__file__).resolve().parent))
from degerlendirme import TOHUMLAR, metrikler  # noqa: E402
from kil_agi import MBARAK, VERI, agirliktan_tahmin, mlp_egit  # noqa: E402
from korelasyon import cu_stroud  # noqa: E402

KOK = Path(__file__).resolve().parent.parent
SONUC = KOK / "sonuclar"
FORMASYON = {"CHAM_w": "Charmouth", "OXC_w": "Oxford Clay", "WHM_w": "Whitby"}
N_UST = 50


def modeller(df, girdi, epoch=1000, sabir=100, tohumlar=TOHUMLAR):
    """Mbarak verisinin tamamıyla kurulan ağ (tohum ortalaması) ve RF: {ad: f(X) -> cu}."""
    X, y = np.minimum(df[girdi].to_numpy(float), [N_UST] + [np.inf] * (len(girdi) - 1)), df.cu_kpa.to_numpy(float)
    aglar = [mlp_egit(X, y, s, epoch, sabir)[0] for s in tohumlar]
    rf = RandomForestRegressor(n_estimators=300, min_samples_leaf=3, random_state=42).fit(X, y)
    return {"Ağ": lambda Z: np.mean([f(Z) for f in aglar], 0), "Random Forest": rf.predict}


def ingiltere(klasor, df, hizli=False):
    u = pd.concat([pd.read_csv(Path(klasor) / f"{k}.csv").set_axis(["z", "su", "n60"], axis=1).assign(formasyon=v)
                   for k, v in FORMASYON.items()], ignore_index=True)
    assert len(u) == 135, len(u)
    n = np.minimum(u.n60.to_numpy(float), N_UST)
    X = n[:, None]
    lin = LinearRegression().fit(np.minimum(df[["n60"]].to_numpy(float), N_UST), df.cu_kpa)
    m = modeller(df, ["n60"], *((30, 5, TOHUMLAR[:2]) if hizli else ()))
    t = {"Mbarak doğrusal (yayımlanmış)": MBARAK[0] + MBARAK[1] * n,
         "Doğrusal (Mbarak verisiyle yeniden)": lin.predict(X),
         "Stroud, PI bilinmiyor (f1 = 5,0)": 5.0 * n,
         "Ağ (yalnız N60)": m["Ağ"](X), "Random Forest (yalnız N60)": m["Random Forest"](X)}
    rows = []
    for ad, p in t.items():
        for kume, k in [("tümü", np.ones(len(u), bool))] + [(v, (u.formasyon == v).to_numpy()) for v in FORMASYON.values()]:
            r = metrikler(u.su[k], p[k])
            rows.append({"veri": "İngiltere", "yontem": ad, "alt_kume": kume, "n": int(k.sum()),
                         "r2": r["r2"], "rmse": r["rmse"], "mdape": r["mdape"],
                         "ort_oran": float(np.mean(p[k] / u.su[k]))})
    return pd.DataFrame(rows), u


def ankara(df, hizli=False):
    a = pd.read_csv(KOK / "veri" / "islenmis" / "ankara_ayrintili.csv")
    t = pd.read_csv(KOK / "veri" / "islenmis" / "ankara_test.csv")
    k = a.cu_uu.notna().to_numpy()
    assert k.sum() == 4 and (a.id == t.id).all()
    s = pd.DataFrame({"id": a.id[k], "uscs": t.uscs[k], "spt_derinlik": a.derinlik[k], "ud": a.lab_numune[k],
                      "n60": np.minimum(t.spt_n[k], N_UST), "pi": t.pi[k], "w": a.w[k], "cu_olculen": a.cu_uu[k],
                      "phi_uu": a.phi_uu[k]}).reset_index(drop=True)
    p = json.load(open(SONUC / "kil_agi_agirlik.json"))
    assert p["girdi"] == ["n60", "pi", "w_pct"]
    X = s[["n60", "pi", "w"]].to_numpy(float)
    rf = modeller(df, ["n60", "pi", "w_pct"], *((30, 5, TOHUMLAR[:2]) if hizli else ()))["Random Forest"]
    s["Ağ (N60, PI, w; sayfadaki)"] = np.mean([agirliktan_tahmin(q, X) for q in p["tohumlar"]], 0)
    s["Random Forest (N60, PI, w)"] = rf(X)
    s["Stroud"] = np.asarray(cu_stroud(s.n60, s.pi))
    s["Mbarak doğrusal"] = MBARAK[0] + MBARAK[1] * s.n60
    return s


def main(klasor, hizli=False):
    df = pd.read_csv(VERI)
    uk, _ = ingiltere(klasor, df, hizli)
    an = ankara(df, hizli)
    SONUC.mkdir(exist_ok=True)
    yontem = [c for c in an.columns if c not in ("id", "uscs", "spt_derinlik", "ud", "n60", "pi", "w", "cu_olculen", "phi_uu")]
    uzun = an.melt(id_vars=["id", "uscs", "n60", "pi", "w", "cu_olculen"], value_vars=yontem,
                   var_name="yontem", value_name="cu_tahmin").assign(veri="Ankara")
    pd.concat([uk, uzun], ignore_index=True).round(3).to_csv(SONUC / "kil_dis_test.csv", index=False)

    t = uk.copy()
    t["r2"], t["rmse"], t["mdape"], t["ort_oran"] = (t.r2.map("{:.2f}".format), t.rmse.map("{:.1f}".format),
                                                    t.mdape.map("{:.1f}".format), t.ort_oran.map("{:.2f}".format))
    a = an[["id", "uscs", "n60", "pi", "w", "cu_olculen", *yontem]].round(1)
    md = ["# Kil dayanımı: dış test (eğitimde olmayan veri)", "",
          "## İngiltere (Briggs 2025, ayrışmış çamurtaşı killeri, 135 çift)",
          "PI ve su içeriği yok; yalnız N60 ile çalışan yöntemler. Hepsi Mbarak verisinin tamamıyla kuruldu.",
          "ort_oran = ortalama (tahmin / ölçülen); 1'den büyükse yöntem dayanımı fazla tahmin ediyor.", "",
          t[["yontem", "alt_kume", "n", "r2", "rmse", "mdape", "ort_oran"]].to_markdown(index=False), "",
          "## Ankara (UD numunelerinde ölçülmüş 4 cu, kPa)",
          "Metrik için az; tek tek. İki numune GC (killi çakıl). UU deneyinde phi de bulundu (5-9°), UD ile SPT "
          "derinlikleri 0,5-1 m farklı. Ağ, sayfaya girecek ağırlıklarla (`kil_agi_agirlik.json`) hesaplandı.", "",
          a.to_markdown(index=False), "",
          "HIZLI DENEME, sonuçlar geçerli değil." if hizli else ""]
    (SONUC / "kil_dis_test.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--ingiltere", required=True, help="CHAM_w.csv, OXC_w.csv, WHM_w.csv klasörü")
    p.add_argument("--hizli", action="store_true")
    a = p.parse_args()
    main(a.ingiltere, a.hizli)
