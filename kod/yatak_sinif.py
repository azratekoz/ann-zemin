"""Faz 6 iş 7: yatak katsayısı (ön değer) ve yerel zemin sınıfı (TBDY 2018, Tablo 16.1, SPT ile).

Yatak katsayısı: ks = 40 x GS x qa (Bowles). qa kPa, GS = 3 (qa = qu / 3) -> ks kN/m³. Yalnız ön değer:
  gerçek ks temel boyutuna ve oturmaya bağlıdır; statik hesapta mühendis belirler.
Yerel zemin sınıfı: temel tabanından aşağı 30 m için (N60)30 = toplam kalınlık / toplam (h_i / N60_i)
  (TBDY 2018 Madde 16.4.2'deki katman ağırlıklı ortalama; denklem metinden ayrıca doğrulanmadı).
  (N60)30 > 50: ZC, 15-50: ZD, < 15: ZE (Tablo 16.1). ZA, ZB (kaya) ve ZF (sıvılaşabilir, çok yumuşak
  kil vb.) SPT ile belirlenmez; ZF koşulları ayrıca incelenmelidir.
  Her SPT, komşu SPT'lerle arasındaki orta noktalara kadar olan katmanı temsil eder. N en çok 50 (refü).
  Sondaj tabanın altında 30 m'ye ulaşmıyorsa sınıf yalnız "ön değer" olarak döner (kesin = False).
"""
import numpy as np

GS = 3.0
KN_T = 9.81
N_UST = 50


def yatak_katsayisi(qa, gs=GS):
    """(ks kN/m³, ks t/m³). qa kPa."""
    if not qa > 0:
        raise ValueError("qa pozitif olmalı")
    ks = 40.0 * gs * qa
    return ks, ks / KN_T


def sinif_n60(n60_30):
    return "ZC" if n60_30 > 50 else "ZD" if n60_30 >= 15 else "ZE"


def yerel_zemin_sinifi(z, n60, D=0.0, sondaj_sonu=None):
    """{"sinif", "n60_30", "kalinlik", "kesin", "uyarilar"}. z: SPT derinlikleri (m), n60: N60 değerleri.

    sondaj_sonu: sondajın bittiği derinlik (m); verilmezse son SPT'nin 0,75 m altı (yarım aralık) alınır.
    """
    z, n = np.asarray(z, float), np.minimum(np.asarray(n60, float), N_UST)
    k = ~np.isnan(z) & ~np.isnan(n) & (n > 0)
    z, n = z[k], n[k]
    i = np.argsort(z)
    z, n = z[i], n[i]
    al = z >= D
    z, n = z[al], n[al]
    u = ["ZF koşulları (sıvılaşma, kalın yumuşak kil vb.) SPT'den belirlenmez, ayrıca incelenmeli."]
    if len(z) == 0:
        return {"sinif": None, "n60_30": None, "kalinlik": 0.0, "kesin": False,
                "uyarilar": ["Temel tabanının altında SPT yok."] + u}
    son = sondaj_sonu if sondaj_sonu is not None else z[-1] + 0.75
    alt = min(son, D + 30.0)
    sinir = np.concatenate([[D], (z[:-1] + z[1:]) / 2, [alt]])
    h = np.clip(np.diff(np.clip(sinir, D, alt)), 0, None)
    kal = float(h.sum())
    n30 = kal / float((h / n).sum())
    kesin = kal >= 30.0 - 1e-9
    if not kesin:
        u.insert(0, f"Sondaj temel tabanının altında yalnız {kal:.1f} m; 30 m gerekir. Sınıf yalnız ön değer.")
    return {"sinif": sinif_n60(n30), "n60_30": n30, "kalinlik": kal, "kesin": kesin, "uyarilar": u}
