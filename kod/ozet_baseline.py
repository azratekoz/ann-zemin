"""Faz 4: sonuclar/baseline_*.csv dosyalarini tek ozet tabloda toplar. Egitim yok.

Calistirma: python kod/ozet_baseline.py
Cikti: sonuclar/baseline_ozet.md
"""
from pathlib import Path

import pandas as pd

KOK = Path(__file__).resolve().parent.parent
S = KOK / "sonuclar"

MODEL = {"Formül": "Formül", "Ridge": "Ridge", "RF": "Random Forest", "GB": "Gradient Boosting",
         "terzaghi": "Terzaghi", "meyerhof": "Meyerhof", "vesic": "Vesić", "ridge": "Ridge",
         "random_forest": "Random Forest", "gradient_boosting": "Gradient Boosting"}
ALT = {"tumu": "tümü", "B<=0.3": "B ≤ 0,3 m", "B>0.3": "B > 0,3 m"}


def sayi(x, basamak):
    return "–" if pd.isna(x) else f"{x:.{basamak}f}".replace(".", ",").replace("-", "−")


def tablo(basliklar, satirlar):
    cizgi = ["---"] * len(basliklar)
    return "\n".join("| " + " | ".join(s) + " |" for s in [basliklar, cizgi, *satirlar])


def metrikler(r, rmse_basamak):
    return [sayi(r.mdape_ort, 2), sayi(r.rmse_ort, rmse_basamak), sayi(r.r2_ort, 3)]


def ag1():
    d = pd.read_csv(S / "baseline_ag1.csv")
    satirlar = []
    for r in d.itertuples():
        gorev, girdi = (r.veri[:-2], r.veri[-1]) if r.veri.endswith(("_A", "_B")) else (r.veri, "–")
        satirlar.append([gorev, girdi, MODEL[r.model], str(r.n), *metrikler(r, 2)])
    return tablo(["Görev", "Girdi seti", "Model", "n", "MdAPE %", "RMSE", "R²"], satirlar)


def ag2():
    gercek = pd.read_csv(S / "baseline_ag2.csv")
    karisik = pd.read_csv(S / "baseline_ag2_sentetik.csv")
    satirlar = []
    for alt in ALT:
        for d, egitim in ((gercek, "gerçek"), (karisik, "gerçek + sentetik")):
            for r in d[d.alt_kume == alt].itertuples():
                satirlar.append([ALT[alt], egitim, MODEL[r.model], str(r.n), *metrikler(r, 1)])
    return tablo(["Alt küme", "Eğitim verisi", "Model", "n", "MdAPE %", "RMSE kPa", "R²"], satirlar)


METIN = """# Baseline özeti (Faz 4)

Bu dosya `python kod/ozet_baseline.py` ile üretilir; elle değiştirilmez.
Öğrenen modellerde değerler 5 tohumun (42–46) ortalamasıdır; formüller eğitimsizdir. Hiperparametre ayarı yoktur.

## Ağ 1: φ ve cu (Taipei, saha bazlı 5 kat)

Etiketler ölçüm değildir (korelasyon + gürültü). RMSE birimi φ için derece, cu için kPa.
A seti ham ölçümlerdir; B seti etiketi üreten formülün kendi girdileridir ve yalnız üst sınır referansıdır.

{ag1}

Ayrıntı: `veri/islenmis/kontrol_baseline_ag1.md`.

## Ağ 2: qu (116 gerçek deney, yayın bazlı GroupKFold)

Değerlendirme her satırda yalnız gerçek deneyler üzerindedir.

{ag2}

Ayrıntı: `veri/islenmis/kontrol_baseline_ag2.md` ve `kontrol_baseline_sentetik.md`.

## Okuma notları

- Tüm 116 deneyde en düşük MdAPE Terzaghi'de, en yüksek R² Meyerhof'tadır.
- B > 0,3 m'de Random Forest'ın MdAPE'si Terzaghi'den düşüktür, ama R²'si daha kötüdür.
- Sentetik satır eklemek iki modelde de sonucu iyileştirmedi.
- İnce zemin qu, temel tipi ve zemin sınıfı Faz 5 deneyleridir: `ince_qu.csv`, `temel_tipi.csv`, `zemin_sinifi.csv`.
"""


def main():
    (S / "baseline_ozet.md").write_text(METIN.format(ag1=ag1(), ag2=ag2()), encoding="utf-8")
    print("Yazildi:", S / "baseline_ozet.md")


if __name__ == "__main__":
    main()
