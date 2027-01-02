"""Faz 6 Aşama 1: SPT satırından yöntem adı -> qa (kPa) sözlüğü. Karar kuralı: temel_tipi.guvenli_karar.

Killi (ince) katman: iki cu formülü x iki taşıma gücü katsayısı = dört değer.
  Stroud (1974)     : cu = f1(PI) x N60; f1 PI 15'te 5,5, PI 50'de 4,5, arası doğrusal (korelasyon.py).
  Türkiye           : cu = 32,639 + 2,771 x N60 (Mbarak, Cinicioglu ve Cinicioglu, 2020, Front. Struct.
                      Civ. Eng. 14(1):185-198, DOI 10.1007/s11709-019-0591-x; basit doğrusal regresyon,
                      makalede test R2 0,55). Katsayılar ekip planından alındı, makaleden ayrıca okunmadı.
  qa = (K x cu + gama' x D) / 3, D = 0,5 m (Karar 3: qa hep B = 1 m, D = 0,5 m ile hesaplanır).
  K = 5,7 x 1,3 (Terzaghi, kare temel; sayfadaki hesap) ve 5,14 x 1,2 (Skempton/Vesić türü kare temel).
  gama': su temel tabanından B kadar aşağıya (1,5 m) veya daha yukarıya çıkıyorsa gama - 9,81 (sayfayla aynı).
Kumlu (iri) katman: bugünkü hesap kalır (Ağ 1 phi -> Terzaghi); değer dışarıdan verilir.

Ağ: Ağ 1 Taipei'de eğitildi. Killi zeminde en çok N = 21 gördü; daha sert kilde değeri karara girmez,
yalnız bilgi olarak döner. Kumda N aralığı 1-56; dışındaysa uyarı verilir ama karara girer.
N en çok 50 alınır. Enerji oranı bilinmiyorsa N60 = N kabul edilir ve bu yazılır.

Kil ağı (ekip kararı, 2027-01-02): Mbarak verisiyle eğitilen ağ (sonuclar/kil_agi_agirlik.json, girdiler N60, PI,
su içeriği w) kilde ek yöntemdir. İki koşulla karara girer: satırda w var ve girdiler eğitim aralığında
(N60 1-50 makaleye göre, PI 7-80, w veri setindeki aralık). w varsa ama aralık dışındaysa değer yalnız bilgidir;
w yoksa hesaplanmaz. cu -> qa formüllerle aynı iki katsayıyla. Ağ formülden "daha iyi" değildir: çapraz
doğrulamada aynı düzeyde, dış verilerde formülü geçemedi (sonuclar/kil_agi_ozet.md, kil_dis_test.md).
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from korelasyon import cu_stroud  # noqa: E402

HB, HD = 1.0, 0.5            # qa'nın hesaplandığı temel (Karar 3)
SU_GAMA = 9.81
N_UST = 50
K = {"5,7×1,3": 5.7 * 1.3, "5,14×1,2": 5.14 * 1.2}
TURKIYE = (32.639, 2.771)    # cu = a + b x N60
AG_ARALIK = {"ince": (0.67, 21.0), "iri": (1.0, 56.0)}  # Ağ 1 eğitim verisindeki SPT N aralığı
MEDYAN = {"ince": {"gama": 18.8352, "pi": 16.0}, "iri": {"gama": 18.8352, "pi": 0.0}}  # sayfayla aynı
AG = "Ağ"
KIL_AGI = "Kil ağı"
KIL_AGI_DOSYA = Path(__file__).resolve().parent.parent / "sonuclar" / "kil_agi_agirlik.json"
KIL_AGI_ARALIK = {"n60": (1.0, 50.0), "pi": (7.0, 80.0)}   # makaledeki aralık; w JSON'dan
_kil_agi = None


def kil_agi_cu(n60_, pi, w):
    """Kil ağının cu tahmini (kPa), 5 tohumun ortalaması. Sayfadaki hesapla aynı ileri geçiş."""
    global _kil_agi
    if _kil_agi is None:
        _kil_agi = json.load(open(KIL_AGI_DOSYA))
    x = np.array([n60_, pi, w], float)
    out = []
    for p in _kil_agi["tohumlar"]:
        a = (x - p["ort"]) / p["std"]
        for i, (W, b) in enumerate(zip(p["W"], p["b"])):
            a = np.asarray(W) @ a + b
            if i < len(p["W"]) - 1:
                a = np.tanh(a)
        out.append(np.exp(a[0] * p["sd"] + p["mu"]))
    return float(np.mean(out))


def kil_agi_araligi():
    global _kil_agi
    if _kil_agi is None:
        _kil_agi = json.load(open(KIL_AGI_DOSYA))
    return {**KIL_AGI_ARALIK, "w": tuple(_kil_agi["aralik"]["w_pct"])}


def _yaz(x):
    return f"{x:.2f}".rstrip("0").rstrip(".").replace(".", ",")


def n60(n, enerji=None):
    """(N60, not). N en çok 50 alınır. enerji: yüzde enerji oranı, None = bilinmiyor."""
    notlar = []
    if n > N_UST:
        notlar.append(f"N = {_yaz(n)}, {N_UST} ile sınırlandı.")
        n = N_UST
    if enerji is None:
        notlar.append("Enerji oranı bilinmiyor, N60 = N alındı.")
        return float(n), notlar
    if not enerji > 0:
        raise ValueError("enerji oranı pozitif olmalı")
    return min(float(n) * enerji / 60, N_UST), notlar


def cu_yontemleri(n60_, pi):
    """{"Stroud": cu, "Türkiye": cu} (kPa)."""
    return {"Stroud": float(cu_stroud(n60_, pi)), "Türkiye": TURKIYE[0] + TURKIYE[1] * n60_}


def etkin_gama(gama, su=None):
    """Su temel tabanından HB kadar aşağıya kadar çıkıyorsa batık birim hacim ağırlık. su None = su yok."""
    return gama - SU_GAMA if su is not None and su <= HD + HB else gama


def kil_qa(n60_, pi, gama, su=None):
    """Dört formül değeri: {"Stroud, K=5,7×1,3": qa, ...} (kPa)."""
    g = etkin_gama(gama, su)
    return {f"{ad}, K={k}": (kat * cu + g * HD) / 3
            for ad, cu in cu_yontemleri(n60_, pi).items() for k, kat in K.items()}


def satir_hesabi(z, n, tur, pi=None, gama=None, su=None, ag_qa=None, enerji=None, w=None):
    """Bir SPT satırı -> {"z", "qa": {yöntem: kPa}, "karar_disi": {yöntem}, "uyarilar": [...]}.

    tur: "ince" (kil, silt) veya "iri" (kum, çakıl). w: su içeriği (%), varsa kil ağı denenir. n None = N okunamadı (qa boş döner;
    guvenli_karar bunu "kesin öneri yok" sayar). ag_qa: sayfanın / Ağ 1'in bu satır için qa'sı.
    """
    if tur not in ("ince", "iri"):
        raise ValueError(f"zemin türü 'ince' veya 'iri' olmalı: {tur}")
    c = {"z": z, "qa": {}, "karar_disi": set(), "uyarilar": []}
    if n is None or (isinstance(n, float) and np.isnan(n)):
        return c
    if n < 0:
        raise ValueError("SPT N negatif olamaz")
    n_, notlar = n60(n, enerji)
    c["uyarilar"] += notlar
    lo, hi = AG_ARALIK[tur]
    disinda = not lo <= n_ <= hi

    if tur == "iri":
        if ag_qa is None:
            raise ValueError("kumlu satırda qa dışarıdan (Ağ 1 + Terzaghi) verilmeli")
        c["qa"][AG] = float(ag_qa)
        if disinda:
            c["uyarilar"].append(f"N60 = {_yaz(n_)} ağın kumda gördüğü aralığın ({_yaz(lo)}-{_yaz(hi)}) dışında; "
                                 "değer karara girdi, dikkatli okuyun.")
        return c

    for ad, v in (("PI", pi), ("gama", gama)):
        if v is None:
            c["uyarilar"].append(f"{ad} okunamadı, medyan ({_yaz(MEDYAN[tur][ad.lower()])}) kullanıldı.")
    pi_okundu = pi is not None
    pi = MEDYAN[tur]["pi"] if pi is None else pi
    gama = MEDYAN[tur]["gama"] if gama is None else gama
    c["qa"].update(kil_qa(n_, pi, gama, su))
    if w is not None and not (isinstance(w, float) and np.isnan(w)):
        ar = kil_agi_araligi()
        deger = {"n60": n_ if n <= N_UST else float(n), "pi": pi, "w": float(w)}
        disari = [k for k, (lo_, hi_) in ar.items() if not lo_ <= deger[k] <= hi_]
        if not pi_okundu:
            disari.append("PI okunamadı")
        cu = kil_agi_cu(n_, pi, w)
        g = etkin_gama(gama, su)
        for k, kat in K.items():
            ad = f"{KIL_AGI}, K={k}"
            c["qa"][ad] = (kat * cu + g * HD) / 3
            if disari:
                c["karar_disi"].add(ad)
        if disari:
            c["uyarilar"].append(f"Kil ağı yalnız bilgi, karara girmedi: {', '.join(disari)} eğitim aralığının dışında.")
    if ag_qa is not None:
        c["qa"][AG] = float(ag_qa)
        if disinda:
            c["karar_disi"].add(AG)
            c["uyarilar"].append(f"Ağ bu kadar sert kili görmedi (eğitimde en çok N = {_yaz(hi)}); "
                                 "değeri yalnız bilgi, karara girmedi.")
    return c
