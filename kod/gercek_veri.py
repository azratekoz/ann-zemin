"""Görev 2: gerçek veri setlerini sentetik üreticiyle aynı şemaya çevirir ve mekanik katmanı ölçümle sınar.

python kod/gercek_veri.py [--ingiltere KLASOR]
Çıktılar:
  veri/islenmis/ortak_gercek.csv  : Mbarak (ölçülmüş cu), Taipei (yalnız girdiler), Ankara (4 ölçülmüş cu, yalnız test)
  veri/islenmis/ortak_ingiltere.csv (yalnız --ingiltere verilirse; CC BY-SA, repoya girmez)
  sonuclar/mekanik_116.md         : mekanik.qu_kum ile 116 deneyin ölçülmüş qu'su
Şema: sentetik_uret.py ile aynı sütun adları; ek olarak kaynak, z_eksik. Etiket yoksa boş.
Önemli: Taipei'nin cu ve φ′ değerleri ölçüm değil formül çıktısıdır (Faz 3); A Ağı'nda etiket olarak kullanılmaz.
  Ölçülmüş φ′ veren bir veri seti yoktur; A Ağı'nın φ′ tahmini gerçek veride sınanamaz.
Birimler kPa, m, kN/m³. Enerji oranı verilmemişse ER_bilinmiyor = True, tahmin edilmez.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mekanik import qu_kum  # noqa: E402

KOK = Path(__file__).resolve().parent.parent
IS = KOK / "veri" / "islenmis"
SUTUN = ["kaynak", "saha_id", "kuyu_id", "z", "z_eksik", "N_ham", "ER", "ER_bilinmiyor", "refu", "refu_cm", "dolgu",
         "sinif", "uscs", "su_okunan", "su_eksik", "kuru", "gama", "gama_eksik", "LL", "LL_eksik", "PL", "PL_eksik",
         "FC", "FC_eksik", "w", "w_eksik", "cu_gercek", "phi_gercek", "rol"]


def _bos(n):
    return {c: [np.nan] * n for c in SUTUN}


def _bayrak(d):
    for c in ("gama", "LL", "PL", "FC", "w"):
        d[c + "_eksik"] = d[c].isna()
    d["z_eksik"] = d.z.isna()
    return d


def mbarak():
    m = pd.read_csv(IS / "kil_mbarak.csv")
    d = pd.DataFrame(_bos(len(m)))
    d = d.assign(kaynak="mbarak", saha_id=m.id, kuyu_id=m.id, N_ham=m.n60, ER=60.0, ER_bilinmiyor=False,
                 refu=False, dolgu=False, sinif="ince", uscs="", su_eksik=True, kuru=False, LL=m.ll, PL=m.pl,
                 w=m.w_pct, cu_gercek=m.cu_kpa, rol="ince_ayar_ve_test")
    # N60 olarak verildi: ER = 60 yazılır ki N_ham × ER / 60 = N60 olsun. Derinlik ve saha bilgisi yok.
    return _bayrak(d)


def taipei():
    t = pd.read_csv(IS / "asama1_hazir.csv")
    d = pd.DataFrame(_bos(len(t)))
    er = t.enerji_orani_pct
    d = d.assign(kaynak="taipei", saha_id=t.saha, kuyu_id=t.sondaj, z=t.derinlik_m, N_ham=t.spt_n, ER=er,
                 ER_bilinmiyor=er.isna(), refu=t.spt_n >= 50, dolgu=False, sinif=t.iri_ince, uscs=t.uscs,
                 su_okunan=t.yasu_derinligi_m, su_eksik=t.yasu_derinligi_m.isna(), kuru=False,
                 gama=t.birim_hacim_agirlik.where(t.gama_eksik == 0), FC=(t.silt_pct + t.kil_pct),
                 rol="yalniz_girdi")
    d["PL"], d["LL"] = np.nan, np.nan
    return _bayrak(d)


def ankara():
    a = pd.read_csv(IS / "ankara_ayrintili.csv")
    t = pd.read_csv(IS / "ankara_test.csv")
    k = a.cu_uu.notna()
    d = pd.DataFrame(_bos(int(k.sum())))
    d = d.assign(kaynak="ankara", saha_id="ankara", kuyu_id=t.sondaj[k].values, z=t.derinlik_m[k].values,
                 N_ham=t.spt_n[k].values, ER_bilinmiyor=True, refu=False, dolgu=False,
                 sinif=t.iri_ince[k].values, uscs=t.uscs[k].values, su_okunan=t.yasu_derinligi_m[k].values,
                 su_eksik=False, kuru=False, gama=t.birim_hacim_agirlik[k].values, w=a.w[k].values,
                 cu_gercek=a.cu_uu[k].values, rol="yalniz_test")
    return _bayrak(d)


def ingiltere(klasor):
    ad = {"CHAM_w": "charmouth", "OXC_w": "oxford", "WHM_w": "whitby"}
    parca = []
    for f, s in ad.items():
        u = pd.read_csv(Path(klasor) / f"{f}.csv").set_axis(["z", "su", "n60"], axis=1)
        d = pd.DataFrame(_bos(len(u)))
        d = d.assign(kaynak="ingiltere", saha_id=s, kuyu_id=s, z=u.z, N_ham=u.n60, ER=60.0, ER_bilinmiyor=False,
                     refu=False, dolgu=False, sinif="ince", uscs="", su_eksik=True, kuru=False,
                     cu_gercek=u.su, rol="yalniz_test")
        parca.append(_bayrak(d))
    return pd.concat(parca, ignore_index=True)


def mekanik_116():
    """mekanik.qu_kum (Vesić) ile 116 deneyin ölçülmüş qu'su; su yok, kare/dikdörtgen."""
    d = pd.read_csv(IS / "sig_temel_116.csv")
    d = d[d.sentetik == 0] if "sentetik" in d else d
    t = np.array([qu_kum(r.phi, r.B, r.B * r.L_B, r.D, r.gama) for r in d.itertuples()])
    o = d.qu.to_numpy()
    hata = (t - o) / o
    return {"n": len(d), "mape": float(np.mean(np.abs(hata)) * 100), "mdape": float(np.median(np.abs(hata)) * 100),
            "ort_sapma": float(np.mean(hata) * 100), "fazla_20": float(np.mean(hata > 0.2) * 100),
            "r2_log": float(1 - np.sum((np.log(t) - np.log(o)) ** 2) / np.sum((np.log(o) - np.log(o).mean()) ** 2))}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--ingiltere")
    a = p.parse_args()
    ortak = pd.concat([mbarak(), taipei(), ankara()], ignore_index=True)[SUTUN]
    ortak.to_csv(IS / "ortak_gercek.csv", index=False)
    print(ortak.groupby(["kaynak", "rol"]).size().to_string())
    if a.ingiltere:
        u = ingiltere(a.ingiltere)[SUTUN]
        u.to_csv(IS / "ortak_ingiltere.csv", index=False)
        print("ingiltere", len(u))
    m = mekanik_116()
    md = ["# Mekanik katmanın ölçümle sınanması: 116 yüzeysel temel deneyi", "",
          "`mekanik.qu_kum` (Vesić katsayıları, şekil ve derinlik faktörleri) ile deneylerde ölçülen göçme yükü qu.",
          "Deneylerin çoğu küçük ölçekli model temeldir (B 0,05-1 m); büyük temele ölçek etkisi taşınmamalıdır.", "",
          "| Metrik | Değer |", "|---|---|",
          f"| Deney sayısı | {m['n']} |", f"| MAPE | %{m['mape']:.1f} |", f"| Ortanca mutlak yüzde hata | %{m['mdape']:.1f} |",
          f"| Ortalama işaretli sapma | %{m['ort_sapma']:+.1f} |", f"| Ölçülenin %20'den fazla üstünde | %{m['fazla_20']:.1f} |",
          f"| R² (log ölçek) | {m['r2_log']:.2f} |", ""]
    (KOK / "sonuclar" / "mekanik_116.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
