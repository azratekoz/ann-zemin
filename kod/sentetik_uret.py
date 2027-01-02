"""Sentetik saha üreticisi (Azra'nın görev belgesi, Görev 1). Test raporlarını üreten koda bakılmadan yazıldı.

Çalıştırma: python kod/sentetik_uret.py --saha 1000 --tohum 1 --kume egitim --cikti veri/sentetik/egitim_1k.csv
           --kume dogrulama: korelasyon katsayıları farklı aralıktan (formül ezberlemeyi yakalamak için)

İlke: önce "gerçek" zemin parametresi (cu, φ′, Es, mv), sonra ölçüm. SPT-N bu parametreden, her sahada rastgele
seçilen bir korelasyon ve log-normal gürültüyle türetilir. A Ağı'nın etiketi çekilen parametredir.
Bir satır bir SPT noktası; saha ve yapı bilgisi saha_id ile bağlanır. Aralıklar ve kaynaklar: AYAR ve
veri/sentetik/VERI_KARTI.md. Aralıklar Azra'nın belgesindeki "tipik ders kitabı" değerleridir.

Korelasyonlar (ters yönde kullanılır, yani parametreden N üretilir):
  kil  : cu = k · N60, k ~ U(3,5; 6,5) eğitim, U(2,5; 3,5) ∪ U(6,5; 8) doğrulama (Stroud 1974 türü)
  kum  : (a) Hatanaka ve Uchida (1996): φ′ = √(20 (N1)60) + 20
         (b) Peck, Hanson ve Thornburn (1974) türü: φ′ = 27,1 + 0,3 N60 − 0,00054 N60²
         her sahada biri seçilir; doğrulamada φ′'ye ±2° sistematik kayma eklenir
  gürültü: N60 × LN(0, σ), σ ~ U(0,20; 0,35); derinlikle N60 × (1 + a z), a ~ U(0; 0,02)
  ham N = N60 · 60 / ER, ER ~ U(45; 90) %; %30'unda ER "bilinmiyor"
Kusurlar: %3 deney yapılamamış (N boş); ham N > 50 ise refü ("50/x", penetrasyon cm ayrı sütunda);
  ilk su ölçümü %15 eksik; laboratuvar değerleri (γ, LL, PL, ince dane, w) her biri %50 eksik.
  Eksikler doldurulmaz; her biri için *_eksik bayrağı.
Etiketler: nokta düzeyinde gerçek cu / φ′ / Es / mv ve birim temel qa (B = 1, D = 0,5, GS = 3);
  saha düzeyinde karar4 sınıfı, qa_tekil, qa_radye, oturmalar, sıvılaşma FS.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from karar4 import karar4  # noqa: E402
from mekanik import PA, gerilme, qa  # noqa: E402

# tür: (USCS seçenekleri, N60 bilgi aralığı, γ, parametre, parametre aralığı, ince dane %, iri/ince, ağırlık)
TURLER = {
    "yumusak_kil": (["CH", "CL"], (16.0, 18.0), "cu", (10, 35), (60, 100), "ince", 0.14),
    "orta_kil":    (["CH", "CL"], (17.5, 19.0), "cu", (35, 90), (55, 95), "ince", 0.16),
    "sert_kil":    (["CH", "CL"], (19.0, 21.0), "cu", (90, 300), (50, 95), "ince", 0.16),
    "silt":        (["ML", "MH"], (17.0, 19.5), "phi", (26, 32), (50, 90), "iri", 0.10),
    "gevsek_kum":  (["SP", "SM"], (17.0, 18.5), "phi", (28, 32), (3, 35), "iri", 0.14),
    "siki_kum":    (["SP", "SM", "SW"], (19.0, 20.5), "phi", (34, 40), (3, 25), "iri", 0.16),
    "cakil":       (["GP", "GM", "GC"], (20.0, 22.0), "phi", (36, 42), (2, 20), "iri", 0.14),
}
# Es (MPa) ve kil için mv = 1 / (km · cu), km ~ U(60; 150) (ön değer, kaynaklı değil; ekip gözden geçirmeli)
ES_MPA = {"silt": (5, 20), "gevsek_kum": (10, 25), "siki_kum": (35, 80), "cakil": (60, 150)}
KM = (60, 150)
AYAR = {"katman": (2, 6), "dolgu": (0.3, 3.0), "yasu": (0.5, 20.0), "kuru_oran": 0.15, "ER": (45, 90),
        "ER_bilinmiyor": 0.30, "su_eksik": 0.15, "lab_eksik": 0.50, "deney_yok": 0.03, "sondaj": (15, 30),
        "kat": (1, 15), "kat_yuk": (10, 16), "ek_yuk": 15, "pga": (0.10, 0.60), "Mw": (6.0, 7.8),
        "k_egitim": (3.5, 6.5), "k_dogrulama": ((2.5, 3.5), (6.5, 8.0)), "phi_kayma_dogrulama": 2.0}


def _phi_den_n1(phi, yontem, rng):
    if yontem == "hatanaka":
        return (phi - 20) ** 2 / 20                           # (N1)60
    # Peck türü: N60 için ikinci dereceden denklemin küçük kökü
    a, b, c = -0.00054, 0.3, 27.1 - phi
    d = b * b - 4 * a * c
    return max(1.0, (-b + np.sqrt(max(d, 0))) / (2 * a)) if d >= 0 else 60.0


def saha_uret(sid, rng, kume="egitim"):
    ad = list(TURLER)
    w = np.array([TURLER[t][6] for t in ad])
    n_kat = int(rng.integers(AYAR["katman"][0], AYAR["katman"][1] + 1))
    dolgu = float(rng.uniform(*AYAR["dolgu"]))
    sondaj = float(rng.uniform(*AYAR["sondaj"]))
    sinir = np.sort(rng.uniform(dolgu + 0.5, sondaj, n_kat - 2)) if n_kat > 2 else np.array([])
    altlar = list(sinir) + [sondaj + 5]
    turler = list(rng.choice(ad, size=len(altlar), p=w / w.sum()))

    # katman parametreleri
    kat = []
    for t in turler:
        uscs, g_ar, par, p_ar, fc_ar, sinif, _ = TURLER[t]
        k = {"tur_ad": t, "uscs": str(rng.choice(uscs)), "gama": float(rng.uniform(*g_ar)), "sinif": sinif,
             "FC": float(rng.uniform(*fc_ar))}
        if par == "cu":
            k["cu"] = float(np.exp(rng.uniform(np.log(p_ar[0]), np.log(p_ar[1]))))
            k["mv"] = 1.0 / (rng.uniform(*KM) * k["cu"])
            k["PL"] = float(rng.uniform(15, 30)); k["PI"] = float(rng.uniform(10, 50))
            li = {"yumusak_kil": (0.6, 1.0), "orta_kil": (0.3, 0.6), "sert_kil": (0.0, 0.3)}[t]
            k["w"] = k["PL"] + rng.uniform(*li) * k["PI"]
        else:
            k["phi"] = float(rng.uniform(*p_ar)); k["Es"] = float(rng.uniform(*ES_MPA[t])) * 1000
            k["PI"] = float(rng.uniform(0, 7)) if t == "silt" else 0.0
            k["PL"] = float(rng.uniform(15, 30)) if t == "silt" else np.nan
            k["w"] = float(rng.uniform(15, 35) if t == "silt" else rng.uniform(5, 25))
        k["LL"] = k["PL"] + k["PI"] if not np.isnan(k["PL"]) else np.nan
        kat.append(k)

    # korelasyon ve gürültü (saha başına)
    if kume == "egitim":
        k_cu = float(rng.uniform(*AYAR["k_egitim"])); phi_kay = 0.0
    else:
        ar = AYAR["k_dogrulama"][int(rng.integers(0, 2))]
        k_cu = float(rng.uniform(*ar)); phi_kay = float(rng.choice([-1, 1]) * AYAR["phi_kayma_dogrulama"])
    phi_yontem = str(rng.choice(["hatanaka", "peck"]))
    sig = float(rng.uniform(0.20, 0.35)); egim = float(rng.uniform(0, 0.02))
    ER = float(rng.uniform(*AYAR["ER"])); er_bilinmiyor = bool(rng.random() < AYAR["ER_bilinmiyor"])
    kuru = bool(rng.random() < AYAR["kuru_oran"])
    yasu = None if kuru else float(rng.uniform(*AYAR["yasu"]))
    su_okunan = None if (kuru or rng.random() < AYAR["su_eksik"]) else yasu + float(rng.uniform(-0.5, 0.5))

    # yapı ve deprem
    n_kat_yapi = int(rng.integers(AYAR["kat"][0], AYAR["kat"][1] + 1))
    bodrum = int(rng.choice([0, 1, 2], p=[0.5, 0.35, 0.15]))
    D = float(np.clip(3.0 * bodrum + rng.uniform(0.5, 1.5) if bodrum else rng.uniform(0.5, 1.5), 0.5, 5.0))
    q = n_kat_yapi * float(rng.uniform(*AYAR["kat_yuk"])) + AYAR["ek_yuk"]
    pga = float(rng.uniform(*AYAR["pga"])); Mw = float(rng.uniform(*AYAR["Mw"]))

    # SPT noktaları
    g_alt = [dolgu] + altlar
    g_gam = [float(rng.uniform(16, 18))] + [k["gama"] for k in kat]
    satir, nokta = [], []
    for j, z in enumerate(np.arange(1.5, sondaj + 1e-9, 1.5)):
        z = float(round(z, 2))
        if z <= dolgu:
            kk = None
        else:
            kk = kat[int(np.searchsorted(np.array(altlar), z))]
        sv, se = gerilme(z, g_alt, g_gam, yasu)
        if kk is None:
            n60 = float(rng.uniform(2, 15))
        elif "cu" in kk:
            n60 = kk["cu"] / k_cu
        else:
            phi = kk["phi"] - phi_kay
            n1 = _phi_den_n1(phi, phi_yontem, rng)
            cn = min(1.7, (PA / max(se, 1.0)) ** 0.5)
            n60 = n1 / cn if phi_yontem == "hatanaka" else n1
        n60 = max(1.0, n60 * float(np.exp(rng.normal(0, sig))) * (1 + egim * z))
        ham = n60 * 60 / ER
        refu, pen = False, np.nan
        if ham > 50:
            refu, pen = True, float(np.clip(round(45 * 50 / ham), 1, 44))   # 3. aralıkta 50 darbede giren cm
            ham = 50.0
        yapilmadi = bool(rng.random() < AYAR["deney_yok"])
        r = {"saha_id": sid, "kuyu_id": f"{sid}-1", "z": z, "N_ham": np.nan if yapilmadi else round(ham),
             "refu": refu and not yapilmadi, "refu_cm": pen if refu and not yapilmadi else np.nan,
             "ER": np.nan if er_bilinmiyor else ER, "ER_bilinmiyor": er_bilinmiyor,
             "dolgu": kk is None, "sinif": "dolgu" if kk is None else kk["sinif"],
             "uscs": "" if kk is None else kk["uscs"], "tur_ad": "dolgu" if kk is None else kk["tur_ad"],
             "su_okunan": su_okunan, "su_eksik": su_okunan is None and not kuru, "kuru": kuru,
             "sigma_v_gercek": sv, "sigma_v_eff_gercek": se, "N60_gercek": n60}
        for lab in ("gama", "LL", "PL", "FC", "w"):
            v = np.nan if kk is None else (kk["gama"] if lab == "gama" else kk[lab])
            eksik = kk is None or np.isnan(v) or bool(rng.random() < AYAR["lab_eksik"])
            r[lab] = np.nan if eksik else round(float(v), 1)
            r[lab + "_eksik"] = eksik
        # etiketler
        r["cu_gercek"] = np.nan if kk is None or "cu" not in kk else kk["cu"]
        r["phi_gercek"] = np.nan if kk is None or "phi" not in kk else kk["phi"]
        r["Es_gercek"] = np.nan if kk is None or "Es" not in kk else kk["Es"]
        r["mv_gercek"] = np.nan if kk is None or "mv" not in kk else kk["mv"]
        if kk is not None:
            r["qa_birim"] = qa(1.0, 1.0, 0.5, kk["gama"], yasu, cu=kk.get("cu"),
                               phi=kk.get("phi") if "cu" not in kk else None)
            nokta.append({"z": z, "tur": kk["sinif"], "gama": kk["gama"], "cu": kk.get("cu"), "phi": kk.get("phi"),
                          "mv": kk.get("mv"), "Es": kk.get("Es"), "N60": n60, "FC": kk["FC"], "pi": kk["PI"]})
        else:
            r["qa_birim"] = np.nan
        r.update({"k_cu": k_cu, "phi_yontem": phi_yontem, "gurultu_sigma": sig})
        satir.append(r)

    yapi = {"kat": n_kat_yapi, "bodrum": bodrum, "D": D, "q": q, "pga": pga, "Mw": Mw, "yasu_gercek": yasu}
    try:
        c = karar4(nokta, q, D, yasu, pga, Mw)
        et = {"sinif4": c["sinif"], "qa_tekil": c["qa_tekil"], "qa_radye": c["qa_radye"], "s_tekil": c["s_tekil"],
              "s_radye": c["s_radye"], "fs_min": c["fs_min"], "sivi_derin": c["sivi_derin"]}
    except ValueError:
        et = {"sinif4": None}
    for r in satir:
        r.update(yapi); r.update(et)
    return satir


def uret(n_saha, tohum, kume="egitim"):
    rng = np.random.default_rng(tohum)
    rows = []
    for i in range(n_saha):
        rows.extend(saha_uret(f"{kume[0]}{tohum}-{i:06d}", rng, kume))
    return pd.DataFrame(rows)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--saha", type=int, default=1000)
    p.add_argument("--tohum", type=int, default=1)
    p.add_argument("--kume", choices=["egitim", "dogrulama"], default="egitim")
    p.add_argument("--cikti", required=True)
    a = p.parse_args()
    d = uret(a.saha, a.tohum, a.kume)
    Path(a.cikti).parent.mkdir(parents=True, exist_ok=True)
    d.to_csv(a.cikti, index=False)
    json.dump({"saha": a.saha, "tohum": a.tohum, "kume": a.kume, "ayar": AYAR, "satir": len(d)},
              open(Path(a.cikti).with_suffix(".json"), "w"), ensure_ascii=False, indent=1, default=str)
    print(len(d), "satır,", d.saha_id.nunique(), "saha ->", a.cikti)
    print(d.drop_duplicates("saha_id").sinif4.value_counts(normalize=True).round(3).to_string())


if __name__ == "__main__":
    main()
