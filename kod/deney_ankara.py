"""Ankara vakası: SK-1 ve SK-2 (32 satır), SPT -> Ağ 1 (phi / cu) -> qu -> Karar 3.

Çalıştırma: python kod/deney_ankara.py
DOĞRULUK ÖLÇÜLMEZ: Ankara'da ölçülmüş qu ve temel tipi yok. Ankara yalnız test (eğitime girmez).

Sonuçlar görülmeden sabitlenen seçimler:
  Referans temel : kare, B = 1 m, D = 0,5 m (116 deneyin B, D, L/B aralığında). Duyarlılık B = 0,5 ve 2 m.
  Enerji oranı   : %60 (logda yok), yani N60 = N. RF (refü) satırlarında N = 50 (Taipei ile aynı).
  gama           : ölçülmüş; yoksa aynı USCS'nin Ankara medyanı, o da yoksa saha medyanı (S5 kuralı).
  PI             : ölçülmüş; yoksa aynı USCS'nin Ankara medyanı, o da yoksa Taipei medyanı.
  Ana qu         : iri -> Terzaghi (Ağ 1 phi), ince -> 5,7·cu·(1+0,3/L_B)+gama·D (Ağ 1 cu).
                   Ağ 2 de raporlanır ama ana değil: Ankara'nın gama'sı Ağ 2'nin eğitim aralığının dışında,
                   temel tipinde de qu -> kural yolu ağ başından iyi çıkmıştı.
  Sondaj kararı  : derinlik <= 6 m satırlarının en düşük qu'su (en zayıf katman).
"""
import platform
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import sklearn

sys.path.insert(0, str(Path(__file__).resolve().parent))
from baseline_ag1 import SET_A, VERI, gorev_verisi  # noqa: E402
from degerlendir_mlp_ag1 import ANA, L2, egit  # noqa: E402
from degerlendirme import TOHUMLAR  # noqa: E402
from formuller import qu_terzaghi, qu_terzaghi_ince  # noqa: E402
from korelasyon import cu_stroud, phi_hatanaka_uchida  # noqa: E402
from s5_hazirlik import hazirla  # noqa: E402
from temel_tipi import SINIFLAR, temel_tipi  # noqa: E402
from zincir_ag1_ag2 import ag2_modelleri  # noqa: E402

KOK = Path(__file__).resolve().parent.parent
B, D, L_B = 1.0, 0.5, 1.0


def ankara_hazirla():
    a = pd.read_csv(KOK / "veri" / "islenmis" / "ankara_test.csv")
    ay = pd.read_csv(KOK / "veri" / "islenmis" / "ankara_ayrintili.csv")
    assert (a.id == ay.id).all() and (a.test_mi == 1).all() and len(a) == 32
    taipei = pd.read_csv(VERI)
    refu = a.spt_n.isna()
    a["spt_n"] = a.spt_n.fillna(50)
    a["enerji_orani_pct"] = 60.0
    a, _, gama_kural = hazirla(a)
    pi_bos = a.pi.isna()
    olculen = a.groupby("uscs").pi.median()
    a["pi"] = a.pi.fillna(a.uscs.map(olculen)).fillna(a.uscs.map(taipei.groupby("uscs").pi.median()))
    assert not a[SET_A].isna().any().any()
    a["refu"], a["pi_dolduruldu"], a["gama_dolduruldu"] = refu.astype(int), pi_bos.astype(int), (gama_kural != "olculmus").astype(int)
    a["cu_uu"] = ay.cu_uu
    return a


def main():
    taipei = pd.read_csv(VERI)
    a = ankara_hazirla()
    X = a[SET_A].to_numpy(float)
    tahmin, aralik = {}, {}
    for ad, gorev, hedef, ileri, geri in (("phi", "phi_tumu", "phi_deg", np.asarray, np.asarray),
                                          ("cu", "cu", "cu_kpa", np.log, np.exp)):
        d = gorev_verisi(taipei, gorev)
        tahmin[ad] = np.array([geri(egit(d[SET_A].to_numpy(float), ileri(d[hedef].to_numpy(float)), t, L2[ANA])[0](X))
                               for t in TOHUMLAR])
        aralik[ad] = pd.DataFrame({s: ~a[s].between(d[s].min(), d[s].max()) for s in SET_A})

    iri = (a.iri_ince == "iri").to_numpy()
    df2 = pd.read_csv(KOK / "veri" / "islenmis" / "asama2_sig_temel.csv")
    ag2, mimari = ag2_modelleri(df2)
    gama = a.gama_kullanilan.to_numpy(float)
    yasu = a.yasu_derinligi_m.to_numpy(float)

    def qu_hesapla(b):
        # su temel tabanından b derinliğe kadar ise gama - 9,81 (S4 kuralı)
        g = gama - 9.81 * (yasu <= D + b)
        ana = np.where(iri, qu_terzaghi(b, D, L_B, g, tahmin["phi"]),
                       qu_terzaghi_ince(tahmin["cu"], b, D, L_B, g))
        return ana, g

    ana, g = qu_hesapla(B)
    qu2 = np.array([f(np.column_stack([p, g, np.full(32, B), np.full(32, D), np.full(32, L_B)]))
                    for f, p in zip(ag2, tahmin["phi"])])
    s = a[["id", "sondaj", "derinlik_m", "uscs", "iri_ince", "spt_n", "refu", "gama_kullanilan", "gama_dolduruldu",
           "pi", "pi_dolduruldu", "cu_uu"]].copy()
    s["phi_ag1"] = np.where(iri, tahmin["phi"].mean(0), np.nan)
    s["cu_ag1"] = tahmin["cu"].mean(0)          # iri satırlarda yalnız UU karşılaştırması için
    s["cu_stroud"] = cu_stroud(a.n60, a.pi)
    s["phi_formul"] = np.where(iri, phi_hatanaka_uchida(a.n1_70), np.nan)
    s["qu_ana"] = ana.mean(0)
    s["qu_ana_std"] = ana.std(0, ddof=1)
    s["qu_ag2"] = np.where(iri, qu2.mean(0), np.nan)
    s["tip_ana"] = [SINIFLAR[k] for k in temel_tipi(s.qu_ana, D, yasu)]
    s["tip_ag2"] = [SINIFLAR[k] if i else "" for k, i in zip(temel_tipi(qu2.mean(0), D, yasu), iri)]
    gorev_aralik = np.where(iri[:, None], aralik["phi"], aralik["cu"])
    s["ag1_aralik_disi"] = [",".join(np.array(SET_A)[r.astype(bool)]) for r in gorev_aralik]
    s["gama_ag2_aralik_disi"] = (iri & ~pd.Series(g).between(df2.gama_kNm3.min(), df2.gama_kNm3.max())).astype(int)
    s.round(2).to_csv(KOK / "sonuclar" / "ankara_satir.csv", index=False)

    karar = []
    for b in (0.5, 1.0, 2.0):
        q = qu_hesapla(b)[0]
        for sondaj in ("SK-1", "SK-2"):
            i = np.flatnonzero((a.sondaj == sondaj) & (a.derinlik_m <= 6))
            tohum_q = q[:, i].min(axis=1)       # tohum başına en zayıf katman
            j = i[np.argmin(q.mean(0)[i])]
            tip = [SINIFLAR[k] for k in temel_tipi(tohum_q, D, yasu[j])]
            karar.append({"sondaj": sondaj, "B_m": b, "n": len(i), "zayif_derinlik_m": a.derinlik_m[j],
                          "uscs": a.uscs[j], "qu_kPa": q.mean(0)[j], "qa_kPa": q.mean(0)[j] / 3,
                          "tip": SINIFLAR[temel_tipi(q.mean(0)[j], D, yasu[j])],
                          "ayni_tipi_veren_tohum": sum(t == SINIFLAR[temel_tipi(q.mean(0)[j], D, yasu[j])] for t in tip)})
    karar = pd.DataFrame(karar)
    karar.round(1).to_csv(KOK / "sonuclar" / "ankara_karar.csv", index=False)

    fig, eksenler = plt.subplots(1, 2, figsize=(10, 6), sharex=True, sharey=True)
    for e, sondaj in zip(eksenler, ("SK-1", "SK-2")):
        t = s[s.sondaj == sondaj]
        for tur, m, ad in (("ince", "o", "ince (cu formülü)"), ("iri", "s", "iri (Terzaghi)")):
            u = t[t.iri_ince == tur]
            e.plot(u.qu_ana, u.derinlik_m, m, label=ad)
        u = t[t.iri_ince == "iri"]
        e.plot(u.qu_ag2, u.derinlik_m, "x", color="0.5", label="iri, Ağ 2 (aralık dışı)")
        for x in (150, 300):
            e.axvline(x, color="k", ls="--", lw=0.8)
        e.axhline(6, color="0.6", ls=":", lw=1)
        e.set(title=sondaj, xscale="log", xlabel="qu (kPa)")
    for e in eksenler:
        e.set_xticks([150, 300, 600, 1000, 2000, 4000], ["150", "300", "600", "1000", "2000", "4000"])
        e.set_xticks([], minor=True)
    eksenler[0].set_ylabel("derinlik (m)")
    eksenler[0].invert_yaxis()
    eksenler[0].legend(fontsize=8)
    fig.suptitle("Ankara: tahmin edilen qu (doğruluk ölçülmedi). Kesikli: qu = 150 ve 300 kPa")
    fig.tight_layout()
    fig.savefig(KOK / "sonuclar" / "ankara.png", dpi=150)

    print("Ag 2 mimari:", mimari)
    print(s[["sondaj", "derinlik_m", "uscs", "spt_n", "phi_ag1", "cu_ag1", "cu_uu", "cu_stroud", "qu_ana", "qu_ag2",
             "tip_ana", "tip_ag2", "ag1_aralik_disi"]].round(1).to_string(index=False))
    print(karar.round(1).to_string(index=False))
    print("gama Ag 2 araligi disi (iri):", int(s.gama_ag2_aralik_disi.sum()), "/", int(iri.sum()))
    print("dolgu: gama", int(s.gama_dolduruldu.sum()), "pi", int(s.pi_dolduruldu.sum()), "refu", int(s.refu.sum()))
    print(platform.python_version(), np.__version__, pd.__version__, sklearn.__version__)


if __name__ == "__main__":
    main()
