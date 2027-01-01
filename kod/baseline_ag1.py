"""Faz 4 Kişi 2: Ağ 1 baseline (Taipei, saha bazlı 5 kat).

Girdi : veri/islenmis/asama1_etiketli.csv
Çıktı : sonuclar/baseline_ag1.csv (tohum ortalaması ve std),
        sonuclar/baseline_ag1_kat.csv (tohum 42, kat bazlı RMSE ve R²)
Çalıştırma: python kod/baseline_ag1.py [--veri YOL] [--cikti YOL] [--kat-cikti YOL]

Görevler: phi_tumu (iri), phi_aralik_ici (iri, phi_aralik_disi = 0), cu (ince, cu > 0).
Girdi setleri: A ham ölçümler; B korelasyonun kendi girdileri (üst sınır referansı).

DİKKAT: phi_deg ve cu_kpa ölçüm değil, korelasyon + gürültü ile üretilmiş zayıf
etiketlerdir (kod/s2_s3_etiket.py). Skorlar gerçek φ/cu tahmin başarısını değil,
korelasyonun ne kadar geri öğrenildiğini gösterir. "Formül" satırı gürültüsüz
korelasyonun etikete karşı hatasıdır.

Hiperparametre ayarı yapılmaz (baseline_ag2.py ile aynı scikit-learn varsayılanları).
cu için model ln(cu) öğrenir, metrikler kPa üzerinden hesaplanır.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import TransformedTargetRegressor
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from degerlendirme import (TOHUMLAR, capraz_tahmin, kat_ayir, kaydet,  # noqa: E402
                           metrikler, sonuc_satirlari)
from korelasyon import cu_stroud, phi_hatanaka_uchida  # noqa: E402

VERI = KOK / "veri" / "islenmis" / "asama1_etiketli.csv"
SET_A = ["spt_n", "derinlik_m", "yasu_derinligi_m", "gama_kullanilan", "pi"]
GOREVLER = {
    "phi_tumu": {"hedef": "phi_deg", "n": 153, "setler": {"A": SET_A, "B": ["n1_70"]}},
    "phi_aralik_ici": {"hedef": "phi_deg", "n": 95, "setler": {"A": SET_A, "B": ["n1_70"]}},
    "cu": {"hedef": "cu_kpa", "n": 407, "setler": {"A": SET_A, "B": ["n60", "pi"]}},
}
MODELLER = {
    "Ridge": lambda tohum: Ridge(),
    "RF": lambda tohum: RandomForestRegressor(random_state=tohum),
    "GB": lambda tohum: GradientBoostingRegressor(random_state=tohum),
}
# Formülün etikete karşı beklenen hatası (Faz 4 başlangıç analizi) ve tolerans
FORMUL_BEKLENEN = {"phi_tumu": {"mdape": 3.1, "r2": 0.916},
                   "cu": {"mdape": 9.0, "r2": 0.954}}
FORMUL_TOLERANS = {"mdape": 0.3, "r2": 0.01}


def gorev_verisi(df, gorev):
    """Görevin satırları. Satır sayısı beklenenden farklıysa veya girdide NaN varsa durur."""
    if gorev == "phi_tumu":
        maske = (df.iri_ince == "iri") & df.phi_deg.notna()
    elif gorev == "phi_aralik_ici":
        maske = (df.iri_ince == "iri") & df.phi_deg.notna() & (df.phi_aralik_disi == 0)
    elif gorev == "cu":
        maske = (df.iri_ince == "ince") & (df.cu_kpa > 0)
    else:
        raise ValueError(f"bilinmeyen görev: {gorev}")
    d = df[maske & (df.test_mi == 0)].reset_index(drop=True)

    tanim = GOREVLER[gorev]
    if len(d) != tanim["n"]:
        raise SystemExit(f"DUR: {gorev} için {tanim['n']} satır beklendi, {len(d)} bulundu")
    girdiler = sorted({s for sutunlar in tanim["setler"].values() for s in sutunlar})
    bos = d[girdiler].isna().sum()
    if bos.any():
        raise SystemExit(f"DUR: {gorev} girdilerinde NaN var: {bos[bos > 0].to_dict()}")
    return d


def formul_tahmini(d, gorev):
    """Gürültüsüz korelasyon (etiketi üreten formül)."""
    if gorev == "cu":
        return cu_stroud(d.n60, d.pi)
    return phi_hatanaka_uchida(d.n1_70)


def formul_denetle(d, gorev):
    """Formül referansı beklenen aralıkta değilse durur (phi_aralik_ici için beklenti yok)."""
    m = metrikler(d[GOREVLER[gorev]["hedef"]], formul_tahmini(d, gorev))
    for olcu, beklenen in FORMUL_BEKLENEN.get(gorev, {}).items():
        if abs(m[olcu] - beklenen) > FORMUL_TOLERANS[olcu]:
            raise SystemExit(f"DUR: {gorev} Formül {olcu} = {m[olcu]:.4f}, beklenen {beklenen}")
    return m


def model_uret(ad, tohum, gorev):
    """Yeni model; cu için hedef ln(cu)."""
    model = MODELLER[ad](tohum)
    if gorev == "cu":
        return TransformedTargetRegressor(regressor=model, func=np.log, inverse_func=np.exp)
    return model


def kat_satirlari(y, tahmin, fold, **etiket):
    satirlar = []
    for kat, _, test in kat_ayir(fold):
        m = metrikler(y[test], tahmin[test])
        satirlar.append({**etiket, "kat": kat, "n": len(test), "rmse": m["rmse"], "r2": m["r2"]})
    return satirlar


def main():
    p = argparse.ArgumentParser(description="Ağ 1 baseline")
    p.add_argument("--veri", type=Path, default=VERI)
    p.add_argument("--cikti", type=Path, default=KOK / "sonuclar" / "baseline_ag1.csv")
    p.add_argument("--kat-cikti", type=Path, default=KOK / "sonuclar" / "baseline_ag1_kat.csv")
    a = p.parse_args()

    df = pd.read_csv(a.veri)
    satirlar, katlar = [], []
    for gorev, tanim in GOREVLER.items():
        d = gorev_verisi(df, gorev)
        print(f"{gorev}: {len(d)} satır")
        formul_denetle(d, gorev)
        hedef = tanim["hedef"]
        y = d[hedef].to_numpy()

        t = np.asarray(formul_tahmini(d, gorev))
        satirlar += sonuc_satirlari("Ağ 1", hedef, gorev, "Formül", y, [t])
        katlar += kat_satirlari(y, t, d.fold, gorev=gorev, girdi_seti="-", model="Formül")

        for set_adi, girdiler in tanim["setler"].items():
            for ad in MODELLER:
                tahminler = [capraz_tahmin(lambda: model_uret(ad, tohum, gorev),
                                           d[girdiler], y, d.fold) for tohum in TOHUMLAR]
                satirlar += sonuc_satirlari("Ağ 1", hedef, f"{gorev}_{set_adi}", ad, y, tahminler)
                katlar += kat_satirlari(y, tahminler[TOHUMLAR.index(42)], d.fold,
                                        gorev=gorev, girdi_seti=set_adi, model=ad)

    tablo = kaydet(satirlar, a.cikti)
    a.kat_cikti.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(katlar).round(4).to_csv(a.kat_cikti, index=False)
    print(tablo.drop(columns=["ag", "alt_kume", "tohum_sayisi"]).to_string(index=False))


if __name__ == "__main__":
    main()
