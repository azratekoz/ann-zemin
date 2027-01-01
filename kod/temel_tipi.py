"""Karar 3: temel tipi kuralı (veri_sozlugu.md) ve sınıflandırma metrikleri."""
import numpy as np
from sklearn.metrics import accuracy_score, confusion_matrix, precision_recall_fscore_support

SINIFLAR = ("yeterli", "radye", "kazikli")
VERI_YETERSIZ = "veri yetersiz"
B_HESAP, D_HESAP = 1.0, 0.5  # qa her zaman bu temel boyutuyla hesaplanır (kumda qa B ve D ile büyür)
KAT_YUKU = 12.5              # kPa / kat (bodrumlar dahil)
VARSAYILAN_KAT = 4
PENCERE = 6.0                # temel tabanından aşağı bakılan derinlik (m)

# Aşama 1: kat başına yük tek sayı değil, aralık (alt, üst; kPa / kat).
# avm üst sınırı: gerçek bir AVM'nin üç statik raporu (katlar eşit sayılınca 14,9-20,4).
# konut üst sınırının KAYNAĞI YOK, öneridir; hocaya sorulacak.
KAT_YUKU_ARALIGI = {"konut": (12.5, 15.0), "avm": (12.5, 20.0)}
BODRUM_D = 3.0               # bodrumlu binada denenen en küçük temel derinliği (m)


def bina_yuku(rapor_kpa=None, rapor_t_m2=None, kat=None):
    """Bina taban basıncı q (kPa) ve kaynağı. Öncelik: rapordaki yük, kat sayısı, 4 kat varsayımı.

    kat: bodrumlar dahil toplam kat sayısı. rapor_t_m2: raporda t/m² yazıyorsa.
    """
    if rapor_kpa is not None:
        q, kaynak = float(rapor_kpa), "rapor"
    elif rapor_t_m2 is not None:
        q, kaynak = float(rapor_t_m2) * 9.81, "rapor"
    elif kat is not None:
        q, kaynak = float(kat) * KAT_YUKU, "kat"
    else:
        q, kaynak = VARSAYILAN_KAT * KAT_YUKU, "varsayim"
    if not q > 0:
        raise ValueError("bina yükü q pozitif olmalı")
    return q, kaynak


def yuk_araligi(rapor_kpa=None, rapor_t_m2=None, kat=None, tur=None):
    """Bina yükünün alt ve üst değeri (kPa) ve kaynağı: (alt, ust, kaynak).

    Raporda yük yazıyorsa alt = ust = o değer. Yoksa kat sayısı x KAT_YUKU_ARALIGI[tur].
    tur bilinmiyorsa (None) en geniş aralık alınır. Yük de kat da yoksa (None, None, "eksik"):
    bu durumda 4 kat VARSAYILMAZ, karar "Kesin öneri yok" olur.
    """
    if tur is not None and tur not in KAT_YUKU_ARALIGI:
        raise ValueError(f"bilinmeyen bina türü: {tur}")
    if rapor_kpa is not None or rapor_t_m2 is not None:
        q, kaynak = bina_yuku(rapor_kpa, rapor_t_m2)
        return q, q, kaynak
    if kat is None:
        return None, None, "eksik"
    if not kat > 0:
        raise ValueError("kat sayısı pozitif olmalı")
    aralik = KAT_YUKU_ARALIGI.values() if tur is None else [KAT_YUKU_ARALIGI[tur]]
    return float(kat) * min(a for a, _ in aralik), float(kat) * max(u for _, u in aralik), "kat"


def temel_derinlikleri(D, bodrum=False):
    """Denenecek temel derinlikleri ve uyarılar: ([D, ...], [uyarı, ...]).

    Bodrum varken D < 3 m gerçekçi değildir: D değiştirilmez, 3 m ile ikinci bir hesap eklenir.
    """
    if not D >= 0:
        raise ValueError("temel derinliği negatif olamaz")
    D = float(D)
    if bodrum and D < BODRUM_D:
        yazi = f"{D:g}".replace(".", ",")
        return [D, BODRUM_D], [f"Bina bodrumlu, ama temel derinliği {yazi} m görünüyor. "
                               f"Hesap {BODRUM_D:g} m ile de yapıldı."]
    return [D], []


def bina_karari(z, qa, D, yasu, q=VARSAYILAN_KAT * KAT_YUKU, dolgu=0.0):
    """Bir sondajın kararı: (sınıf adı veya VERI_YETERSIZ, en zayıf qa, derinliği).

    z, qa : SPT satırlarının derinliği (m) ve B_HESAP, D_HESAP ile bulunan qa'sı (kPa).
            SPT'siz satır qa = NaN verilir veya hiç verilmez.
    D     : gerçek temel derinliği; yalnız pencereyi (D ... D + 6 m) ve su kontrolünü belirler.
    dolgu : dolgunun alt derinliği; daha sığ satırlar doğal zemin sayılmaz.
    """
    z, qa = np.asarray(z, dtype=float), np.asarray(qa, dtype=float)
    al = (z >= max(D, dolgu)) & (z <= D + PENCERE) & ~np.isnan(qa)
    if not al.any():
        return VERI_YETERSIZ, None, None
    i = np.flatnonzero(al)[np.argmin(qa[al])]
    sinif = int(temel_tipi(3 * qa[i], D, yasu, q))
    return SINIFLAR[sinif], float(qa[i]), float(z[i])


def temel_tipi(qu, D=None, yasu=None, q=50.0):
    """0: yeterli, 1: radye, 2: kazıklı. qa = qu/3, q: binanın taban basıncı (kPa).

    qa >= 2q yeterli, q <= qa < 2q radye, qa < q kazıklı. Varsayılan q = 50 kPa
    (4 kat x 12,5) Karar 3'ün 100 / 50 eşiklerini aynen verir.
    Su tabanın üstündeyse en az radye.
    """
    qa = np.asarray(qu, dtype=float) / 3
    q = np.asarray(q, dtype=float)
    if np.any(~(q > 0)):
        raise ValueError("bina yükü q pozitif olmalı")
    s = np.where(qa >= 2 * q, 0, np.where(qa >= q, 1, 2))
    if D is not None and yasu is not None:
        s = np.where(np.asarray(yasu) < np.asarray(D), np.maximum(s, 1), s)
    return s


def sinif_metrikleri(gercek, tahmin, adlar):
    """Doğruluk, makro precision/recall/F1, sınıf başına skorlar ve karışıklık matrisi."""
    k = np.arange(len(adlar))
    p, r, f, n = precision_recall_fscore_support(gercek, tahmin, labels=k, zero_division=0)
    var = n > 0  # alt kümede hiç olmayan sınıf makro ortalamaya girmez
    m = {"dogruluk": accuracy_score(gercek, tahmin), "makro_precision": p[var].mean(),
         "makro_recall": r[var].mean(), "makro_f1": f[var].mean()}
    for i, ad in enumerate(adlar):
        m.update({f"precision_{ad}": p[i], f"recall_{ad}": r[i], f"f1_{ad}": f[i], f"n_{ad}": n[i]})
    return m, confusion_matrix(gercek, tahmin, labels=k)
