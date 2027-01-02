"""Hibrit karar: A Ağı (parametre + belirsizlik) -> kapsam kontrolü -> mekanik hesap -> 4 sınıflı kural.

Kapsam dışı: karar aralığındaki (tabandan 6 m) bir noktada A Ağı kapsam dışındaysa sonuç "karar verilemez".
  Yine de formüllerle bir "yedek hesap" sınıfı gösterilir (kil: Stroud cu = f1(PI) N60; kum: Hatanaka ve Uchida
  φ′ = √(20 (N1)60) + 20; Es = 500 (N60 + 15) kPa, Bowles; mv = 1 / (440 N60), Stroud).
Kapsam içi: karar için parametrelerin alt değeri (P10: ortalama − 1,2816 std) kullanılır; rijitlik ortalamadan.
Sıvılaşma ağdan bağımsızdır (N60 ve ince dane ile), her durumda çalışır. ER bilinmiyorsa 60, ince dane yoksa
  iri zeminde %5 (temkinli: temiz kum), γ yoksa 19 alınır.

Değerlendirme (Görev 5): python kod/hibrit.py --degerlendir 2000
  sentetik doğrulama sahalarında (farklı korelasyon katsayıları) etiket sınıfı (gerçek parametrelerle karar4) ile
  hibrit sınıf: doğruluk, makro F1, güvensiz hata oranı (daha hafif temel), karar verilemez oranı.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kapsam as KP  # noqa: E402
from a_agi import AAgi, ozellik, tahmin  # noqa: E402
from karar4 import PENCERE, SINIFLAR4, karar4  # noqa: E402
from korelasyon import cu_stroud  # noqa: E402
from mekanik import PA, gerilme  # noqa: E402
from sentetik_uret import uret  # noqa: E402

KOK = Path(__file__).resolve().parent.parent
Z90 = 1.2816
KARAR_YOK = "karar verilemez"


def modelleri_yukle(yol=KOK / "sonuclar" / "a_agi_model.pt"):
    durumlar = torch.load(yol)
    ms = []
    for d in durumlar:
        m = AAgi(d["govde.0.weight"].shape[1], d["ym"].numpy(), d["ys"].numpy())
        m.load_state_dict(d)
        ms.append(m.eval())
    return ms


def _noktalar(r, par):
    return [{"z": z, "tur": t, "gama": g, "cu": cu, "phi": ph, "mv": mv, "Es": es, "N60": n, "FC": fc, "pi": pi}
            for z, t, g, cu, ph, mv, es, n, fc, pi in zip(r.z, r.sinif, par["gama"], par["cu"], par["phi"], par["mv"],
                                                           par["Es"], par["N60"], par["FC"], par["pi"])]


def karar(satir, q, D, yasu=None, pga=None, Mw=None, modeller=None, kap=None):
    """satir: bir sahanın SPT noktaları (şema sütunları). Dönen: sonuc, yedek, nedenler, nokta tablosu."""
    r = satir[(~satir.dolgu.astype(bool)) & satir.N_ham.notna()].sort_values("z").reset_index(drop=True)
    X = ozellik(r)
    ince = (r.sinif == "ince").to_numpy()
    o = {k: tahmin(modeller, X, i) for i, k in enumerate(["ln_cu", "ln_M", "phi", "ln_Es"])}
    std = {"ln_cu": np.where(ince, o["ln_cu"][1], 0), "phi": np.where(ince, 0, o["phi"][1])}
    kk = KP.kontrol(X, ince, r.N_ham.to_numpy(float), std, kap)
    er = r.ER.fillna(60).to_numpy(float)
    n60 = r.N_ham.to_numpy(float) * er / 60
    g = r.gama.fillna(19.0).to_numpy(float)
    fc = np.where(r.FC.isna(), np.where(ince, 80.0, 5.0), r.FC).astype(float)
    pi = (r.LL - r.PL).to_numpy(float)
    ortak = {"gama": g, "N60": n60, "FC": fc, "pi": np.where(np.isnan(pi), np.where(ince, 20.0, 0.0), pi)}
    # ağ: alt değer (P10) dayanım, ortalama rijitlik
    ag = dict(ortak, cu=np.where(ince, np.exp(o["ln_cu"][0] - Z90 * o["ln_cu"][1]), None),
              phi=np.where(ince, None, (o["phi"][0] - Z90 * o["phi"][1]) * 10),
              mv=np.where(ince, np.exp(-o["ln_M"][0]), None), Es=np.where(ince, None, np.exp(o["ln_Es"][0])))
    # yedek: formüller
    sv = np.array([gerilme(z, [100], [gi], yasu)[1] for z, gi in zip(r.z, g)])
    n1 = n60 * np.minimum(1.7, (PA / np.maximum(sv, 1)) ** 0.5)
    yd = dict(ortak, cu=np.where(ince, np.asarray(cu_stroud(np.minimum(n60, 50), ortak["pi"])), None),
              phi=np.where(ince, None, np.sqrt(20 * n1) + 20), mv=np.where(ince, 1 / (440 * np.maximum(n60, 1)), None),
              Es=np.where(ince, None, 500 * (n60 + 15)))
    yedek = karar4(_noktalar(r, yd), q, D, yasu, pga, Mw)
    pencere = (r.z >= D) & (r.z <= D + PENCERE)
    # Aralık ve kapsam nedeni tek noktada bile karar vermeyi durdurur. Yalnız belirsizlik nedeni olan noktalar,
    # pencere noktalarının kap["belirsiz_pay"] payından fazlaysa durdurur (varsayılan 0: tek nokta yeter).
    pay = kap.get("belirsiz_pay", 0.0)
    yalniz_bel = [pencere[i] and not kk[i][0] and all("belirsizliği" in n for n in kk[i][1]) for i in range(len(r))]
    bel_fazla = sum(yalniz_bel) > pay * max(int(pencere.sum()), 1)
    disarida = [(r.z[i], kk[i][1]) for i in range(len(r))
                if pencere[i] and not kk[i][0] and (not yalniz_bel[i] or bel_fazla)]
    tablo = r[["z", "sinif", "N_ham"]].assign(
        cu=np.where(ince, np.exp(o["ln_cu"][0]), np.nan), phi=np.where(ince, np.nan, o["phi"][0] * 10),
        kapsam_ici=[k[0] for k in kk], neden=["; ".join(k[1]) for k in kk])
    if disarida:
        return {"sonuc": KARAR_YOK, "yedek": yedek["sinif"], "yedek_ayrinti": yedek, "tablo": tablo,
                "nedenler": [f"{z:g} m: {', '.join(n)}" for z, n in disarida]
                + ["Karar verilemez: mühendis değerlendirmesi gerekli. Yedek hesap yalnız bilgi içindir."]}
    c = karar4(_noktalar(r, ag), q, D, yasu, pga, Mw)
    return {"sonuc": c["sinif"], "yedek": yedek["sinif"], "ayrinti": c, "tablo": tablo, "nedenler": c["nedenler"]}


def degerlendir(n_saha, tohum=3, ms=None, kap=None):
    ms = ms or modelleri_yukle()
    kap = kap or KP.yukle()
    d = uret(n_saha, tohum, "dogrulama")
    rows = []
    for sid, s in d.groupby("saha_id", sort=False):
        y = s.iloc[0]
        if y.sinif4 is None or pd.isna(y.sinif4):
            continue
        yasu = y.su_okunan if pd.notna(y.su_okunan) else None   # uygulama okunan suyu bilir, gerçeğini değil
        try:
            k = karar(s, y.q, y.D, yasu, y.pga, y.Mw, ms, kap)
        except ValueError:
            continue
        rows.append({"saha_id": sid, "etiket": y.sinif4, "hibrit": k["sonuc"], "yedek": k["yedek"]})
    t = pd.DataFrame(rows)
    i = {c: j for j, c in enumerate(SINIFLAR4)}

    def ozet(sutun, alt):
        a = t[alt]
        dogru = (a[sutun] == a.etiket).mean()
        guvensiz = np.mean([i[h] < i[e] for h, e in zip(a[sutun], a.etiket)])
        f1 = []
        for c in SINIFLAR4:
            tp = ((a[sutun] == c) & (a.etiket == c)).sum()
            p, r_ = tp / max((a[sutun] == c).sum(), 1), tp / max((a.etiket == c).sum(), 1)
            f1.append(0 if p + r_ == 0 else 2 * p * r_ / (p + r_))
        return {"n": len(a), "dogruluk": dogru, "makro_f1": float(np.mean(f1)), "guvensiz": guvensiz}

    karar_var = t.hibrit != KARAR_YOK
    sonuc = {"karar_verilemez_orani": float(1 - karar_var.mean()),
             "hibrit (karar verilen sahalar)": ozet("hibrit", karar_var),
             "yedek formül (karar verilen sahalar)": ozet("yedek", karar_var),
             "yedek formül (bütün sahalar)": ozet("yedek", np.ones(len(t), bool))}
    km = pd.crosstab(t[karar_var].etiket, t[karar_var].hibrit).reindex(index=SINIFLAR4, columns=SINIFLAR4, fill_value=0)
    return sonuc, km, t


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--degerlendir", type=int, default=500)
    a = p.parse_args()
    s, km, t = degerlendir(a.degerlendir)
    md = ["# Hibrit karar: sentetik doğrulama sahalarında (farklı korelasyon katsayıları)", "",
          f"Karar verilemez oranı: %{100 * s['karar_verilemez_orani']:.1f}", "",
          "| | saha | doğruluk | makro F1 | güvensiz hata |", "|---|---|---|---|---|"]
    for k, v in s.items():
        if isinstance(v, dict):
            md.append(f"| {k} | {v['n']} | {v['dogruluk']:.3f} | {v['makro_f1']:.3f} | {v['guvensiz']:.3f} |")
    md += ["", "Güvensiz hata: gerçeğinden daha hafif temel önerilen sahaların oranı.", "",
           "Karmaşıklık matrisi (satır: etiket, sütun: hibrit, karar verilen sahalar):", "", km.to_markdown(), ""]
    (KOK / "sonuclar" / "hibrit_dogrulama.md").write_text("\n".join(md) + "\n")
    t.to_csv(KOK / "sonuclar" / "hibrit_dogrulama.csv", index=False)
    print("\n".join(md))
