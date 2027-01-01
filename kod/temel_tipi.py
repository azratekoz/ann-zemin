"""Karar 3: temel tipi kuralı (veri_sozlugu.md) ve sınıflandırma metrikleri."""
import numpy as np
from sklearn.metrics import accuracy_score, confusion_matrix, precision_recall_fscore_support

SINIFLAR = ("yeterli", "radye", "kazikli")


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
