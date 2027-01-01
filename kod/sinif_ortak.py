"""Sınıflandırma betiklerinin ortak yazım kısmı ve ortam bilgisi."""
import platform
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn

from temel_tipi import sinif_metrikleri

KOK = Path(__file__).resolve().parent.parent


def ortam():
    return (f"Ortam: Python {platform.python_version()}, numpy {np.__version__}, pandas {pd.__version__}, "
            f"scikit-learn {sklearn.__version__}, {platform.platform()}.")


def tablola(ad, gercek, tahminler, siniflar, alt_kumeler):
    """tahminler: model -> tohum başına sınıf dizisi. Döner: metrik ve karışıklık tabloları."""
    olcu, matris = [], []
    for model, t in tahminler.items():
        for alt, i in alt_kumeler.items():
            s = [sinif_metrikleri(gercek[i], np.asarray(x)[i], siniflar) for x in t]
            m = pd.DataFrame([a for a, _ in s])
            satir = {"gorev": ad, "model": model, "alt_kume": alt, "n": len(gercek[i]), "tohum_sayisi": len(t)}
            for c in m.columns:
                satir[c] = m[c].mean()
            satir["makro_f1_std"] = m.makro_f1.std(ddof=1) if len(t) > 1 else 0.0
            olcu.append(satir)
            ort = np.mean([c for _, c in s], axis=0)
            for a, g in enumerate(siniflar):
                matris.append({"gorev": ad, "model": model, "alt_kume": alt, "gercek": g,
                               **{f"tahmin_{h}": ort[a, b] for b, h in enumerate(siniflar)}})
    return pd.DataFrame(olcu), pd.DataFrame(matris)
