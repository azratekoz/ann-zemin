"""Faz 4 ve 5 ortak değerlendirme: metrikler, B alt kümeleri, katlar, sonuç tablosu.

Üç kişi de bu dosyayı kullanır. Değişiklik gerekirse Kişi 1'e söylenir.

Kullanım (Ağ 2 örneği):

    from degerlendirme import TOHUMLAR, capraz_tahmin, sonuc_satirlari, kaydet

    tahminler = [np.exp(capraz_tahmin(lambda: Ridge(), X, np.log(qu), df["fold"]))
                 for tohum in TOHUMLAR]
    satirlar = sonuc_satirlari("ag2", "qu_kPa", "gercek", "ridge",
                               qu, tahminler, B=df["B_m"])
    kaydet(satirlar, "sonuclar/baseline_ag2.csv")

Metrikler katların dışarıda kalan tahminleri birleştirilerek hesaplanır (kat
boyutları çok farklı olduğu için kat ortalaması alınmaz). Her tohum için ayrı
hesaplanır, tabloya ortalama ve standart sapma (ddof=1) yazılır.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler

TOHUMLAR = (42, 43, 44, 45, 46)
B_SINIRI = 0.3  # m; B <= 0,3 küçük ölçek (olcek_model = 1)
SUTUNLAR = ["ag", "hedef", "veri", "model", "alt_kume", "n", "tohum_sayisi",
            "mdape_ort", "mdape_std", "rmse_ort", "rmse_std", "r2_ort", "r2_std",
            "mae_ort", "mae_std"]  # Faz 5: yeni sütunlar sona eklenir


def metrikler(y_gercek, y_tahmin, mdape=True):
    """MdAPE (%), RMSE, R² ve MAE. Ağ 2'de değerler kPa olmalıdır, ln(qu) değil."""
    y = np.asarray(y_gercek, dtype=float)
    t = np.asarray(y_tahmin, dtype=float)
    if y.shape != t.shape or y.size < 2:
        raise ValueError("gerçek ve tahmin aynı boyda ve en az 2 elemanlı olmalı")
    if not (np.isfinite(y).all() and np.isfinite(t).all()):
        raise ValueError("boş veya sonsuz değer var")
    hata = t - y
    sonuc = {"mdape": np.nan,
             "rmse": float(np.sqrt(np.mean(hata ** 2))),
             "r2": float(1 - np.sum(hata ** 2) / np.sum((y - y.mean()) ** 2)),
             "mae": float(np.mean(np.abs(hata)))}
    if mdape:
        if np.any(y == 0):
            raise ValueError("gerçek değer 0 iken MdAPE hesaplanamaz (mdape=False)")
        sonuc["mdape"] = float(np.median(np.abs(hata) / np.abs(y)) * 100)
    return sonuc


def alt_kumeler(B=None):
    """Alt küme adı -> satır maskesi. B verilmezse yalnız 'tumu' döner."""
    if B is None:
        return {"tumu": slice(None)}
    B = np.asarray(B, dtype=float)
    return {"tumu": slice(None),
            "B<=0.3": B <= B_SINIRI,
            "B>0.3": B > B_SINIRI}


def kat_ayir(fold):
    """Dosyadaki 'fold' sütunundan (kat, eğitim_indisi, test_indisi) üretir.

    Katlar Faz 2'de atandı (Ağ 1: saha bazlı, Ağ 2: yayın bazlı GroupKFold),
    burada yeniden üretilmez.
    """
    fold = np.asarray(fold, dtype=float)
    if np.isnan(fold).any():
        raise ValueError("fold boş olamaz (Ankara test seti katlara girmez)")
    for k in np.unique(fold):
        yield int(k), np.flatnonzero(fold != k), np.flatnonzero(fold == k)


def ic_dogrulama_ayir(grup, egitim, tohum, oran=0.2):
    """Dış eğitim katını iç eğitim ve iç doğrulama olarak ayırır (Faz 5, 5E).

    grup   : tüm satırların grup etiketi (Ağ 1: saha, Ağ 2: kaynak_yayin)
    egitim : kat_ayir'ın verdiği dış eğitim indisleri
    Bir grup ikiye bölünmez. Gruplar tohuma göre karıştırılır ve doğrulama
    satır sayısını hedefe (oran * eğitim satırı) yaklaştıran gruplar alınır.
    Grup boyları farklı olduğu için oran tam tutmayabilir.
    Dönüş: (ic_egitim, ic_dogrulama) indisleri.
    """
    grup = np.asarray(grup)
    egitim = np.asarray(egitim)
    adlar, sayilar = np.unique(grup[egitim], return_counts=True)
    if len(adlar) < 2:
        raise ValueError("iç doğrulama için eğitimde en az 2 grup olmalı")
    hedef = oran * len(egitim)
    secilen, n = [], 0
    for i in np.random.default_rng(tohum).permutation(len(adlar)):
        if abs(n + sayilar[i] - hedef) < abs(n - hedef):
            secilen.append(i)
            n += sayilar[i]
    if not secilen:  # her grup hedefin iki katından büyükse en küçüğü al
        secilen = [int(np.argmin(sayilar))]
    dogrulama = np.isin(grup[egitim], adlar[secilen])
    return egitim[~dogrulama], egitim[dogrulama]


def capraz_tahmin(model_uret, X, y, fold, ek=None):
    """Her satırın, o satırı görmeyen modelden tahmini.

    model_uret : parametresiz, yeni bir model döndüren fonksiyon
    ek         : yalnız eğitime eklenecek satırlar, (X_ek, y_ek) veya
                 (X_ek, y_ek, fold_ek). fold_ek verilirse test katıyla aynı
                 numaralı ek satırlar o turda eğitime girmez.
    Ölçekleyici her turda yalnız eğitim satırlarından öğrenilir.
    """
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float)
    tahmin = np.full(len(y), np.nan)
    for k, egitim, test in kat_ayir(fold):
        X_eg, y_eg = X[egitim], y[egitim]
        if ek is not None:
            X_ek = np.asarray(ek[0], dtype=float)
            y_ek = np.asarray(ek[1], dtype=float)
            al = np.ones(len(y_ek), bool) if len(ek) < 3 else np.asarray(ek[2]) != k
            X_eg = np.vstack([X_eg, X_ek[al]])
            y_eg = np.concatenate([y_eg, y_ek[al]])
        olcek = StandardScaler().fit(X_eg)
        model = model_uret()
        model.fit(olcek.transform(X_eg), y_eg)
        tahmin[test] = model.predict(olcek.transform(X[test]))
    return tahmin


def sonuc_satirlari(ag, hedef, veri, model, y_gercek, tahminler, B=None, mdape=True):
    """Sonuç tablosu satırları (alt küme başına bir satır).

    tahminler : tohum başına bir tahmin dizisi. Rastgelelik içermeyen
                yöntemlerde (formüller) tek elemanlı liste verilir.
    """
    y = np.asarray(y_gercek, dtype=float)
    satirlar = []
    for ad, maske in alt_kumeler(B).items():
        m = pd.DataFrame([metrikler(y[maske], np.asarray(t)[maske], mdape)
                          for t in tahminler])
        satir = {"ag": ag, "hedef": hedef, "veri": veri, "model": model,
                 "alt_kume": ad, "n": len(y[maske]), "tohum_sayisi": len(m)}
        for olcu in ("mdape", "rmse", "r2", "mae"):
            satir[f"{olcu}_ort"] = m[olcu].mean()
            satir[f"{olcu}_std"] = m[olcu].std(ddof=1) if len(m) > 1 else 0.0
        satirlar.append(satir)
    return satirlar


def kaydet(satirlar, yol):
    """Satırları sabit sütun sırasıyla CSV'ye yazar."""
    yol = Path(yol)
    yol.parent.mkdir(parents=True, exist_ok=True)
    tablo = pd.DataFrame(satirlar, columns=SUTUNLAR).round(4)
    tablo.to_csv(yol, index=False)
    return tablo
