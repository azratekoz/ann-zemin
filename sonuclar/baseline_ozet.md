# Baseline özeti (Faz 4)

Bu dosya `python kod/ozet_baseline.py` ile üretilir; elle değiştirilmez.
Öğrenen modellerde değerler 5 tohumun (42–46) ortalamasıdır; formüller eğitimsizdir. Hiperparametre ayarı yoktur.

## Ağ 1: φ ve cu (Taipei, saha bazlı 5 kat)

Etiketler ölçüm değildir (korelasyon + gürültü). RMSE birimi φ için derece, cu için kPa.
A seti ham ölçümlerdir; B seti etiketi üreten formülün kendi girdileridir ve yalnız üst sınır referansıdır.

| Görev | Girdi seti | Model | n | MdAPE % | RMSE | R² |
| --- | --- | --- | --- | --- | --- | --- |
| phi_tumu | – | Formül | 153 | 3,06 | 1,57 | 0,916 |
| phi_tumu | A | Ridge | 153 | 3,91 | 2,89 | 0,716 |
| phi_tumu | A | Random Forest | 153 | 4,24 | 2,86 | 0,721 |
| phi_tumu | A | Gradient Boosting | 153 | 4,69 | 2,37 | 0,808 |
| phi_tumu | B | Ridge | 153 | 4,05 | 2,28 | 0,823 |
| phi_tumu | B | Random Forest | 153 | 3,89 | 1,97 | 0,868 |
| phi_tumu | B | Gradient Boosting | 153 | 3,50 | 1,91 | 0,876 |
| phi_aralik_ici | – | Formül | 95 | 2,89 | 1,61 | 0,635 |
| phi_aralik_ici | A | Ridge | 95 | 3,80 | 2,17 | 0,337 |
| phi_aralik_ici | A | Random Forest | 95 | 3,97 | 1,90 | 0,489 |
| phi_aralik_ici | A | Gradient Boosting | 95 | 4,12 | 1,93 | 0,477 |
| phi_aralik_ici | B | Ridge | 95 | 3,19 | 1,59 | 0,643 |
| phi_aralik_ici | B | Random Forest | 95 | 3,13 | 1,60 | 0,637 |
| phi_aralik_ici | B | Gradient Boosting | 95 | 3,25 | 1,72 | 0,580 |
| cu | – | Formül | 407 | 9,05 | 5,18 | 0,954 |
| cu | A | Ridge | 407 | 25,15 | 36,13 | −1,212 |
| cu | A | Random Forest | 407 | 13,64 | 7,67 | 0,900 |
| cu | A | Gradient Boosting | 407 | 12,66 | 7,82 | 0,896 |
| cu | B | Ridge | 407 | 23,04 | 30,08 | −0,533 |
| cu | B | Random Forest | 407 | 11,41 | 6,17 | 0,935 |
| cu | B | Gradient Boosting | 407 | 10,38 | 5,90 | 0,941 |

Ayrıntı: `veri/islenmis/kontrol_baseline_ag1.md`.

## Ağ 2: qu (116 gerçek deney, yayın bazlı GroupKFold)

Değerlendirme her satırda yalnız gerçek deneyler üzerindedir.

| Alt küme | Eğitim verisi | Model | n | MdAPE % | RMSE kPa | R² |
| --- | --- | --- | --- | --- | --- | --- |
| tümü | gerçek | Terzaghi | 116 | 16,39 | 247,2 | 0,776 |
| tümü | gerçek | Meyerhof | 116 | 23,83 | 221,6 | 0,820 |
| tümü | gerçek | Vesić | 116 | 22,25 | 232,9 | 0,801 |
| tümü | gerçek | Ridge | 116 | 25,19 | 416,4 | 0,364 |
| tümü | gerçek | Random Forest | 116 | 24,25 | 330,0 | 0,600 |
| tümü | gerçek | Gradient Boosting | 116 | 26,59 | 292,4 | 0,686 |
| tümü | gerçek + sentetik | Ridge | 116 | 38,68 | 750,7 | −1,068 |
| tümü | gerçek + sentetik | Random Forest | 116 | 33,56 | 453,7 | 0,244 |
| B ≤ 0,3 m | gerçek | Terzaghi | 64 | 14,16 | 41,4 | 0,805 |
| B ≤ 0,3 m | gerçek | Meyerhof | 64 | 28,42 | 103,5 | −0,221 |
| B ≤ 0,3 m | gerçek | Vesić | 64 | 24,36 | 67,7 | 0,477 |
| B ≤ 0,3 m | gerçek | Ridge | 64 | 25,97 | 70,4 | 0,436 |
| B ≤ 0,3 m | gerçek | Random Forest | 64 | 27,90 | 71,9 | 0,409 |
| B ≤ 0,3 m | gerçek | Gradient Boosting | 64 | 27,69 | 66,9 | 0,489 |
| B ≤ 0,3 m | gerçek + sentetik | Ridge | 64 | 68,74 | 140,0 | −1,231 |
| B ≤ 0,3 m | gerçek + sentetik | Random Forest | 64 | 77,86 | 396,3 | −16,930 |
| B > 0,3 m | gerçek | Terzaghi | 52 | 18,44 | 366,4 | 0,678 |
| B > 0,3 m | gerçek | Meyerhof | 52 | 22,88 | 310,5 | 0,769 |
| B > 0,3 m | gerçek | Vesić | 52 | 21,66 | 339,6 | 0,723 |
| B > 0,3 m | gerçek | Ridge | 52 | 23,07 | 617,1 | 0,086 |
| B > 0,3 m | gerçek | Random Forest | 52 | 15,32 | 486,3 | 0,432 |
| B > 0,3 m | gerçek | Gradient Boosting | 52 | 23,99 | 430,3 | 0,555 |
| B > 0,3 m | gerçek + sentetik | Ridge | 52 | 33,40 | 1110,4 | −1,959 |
| B > 0,3 m | gerçek + sentetik | Random Forest | 52 | 15,79 | 515,3 | 0,362 |

Ayrıntı: `veri/islenmis/kontrol_baseline_ag2.md` ve `kontrol_baseline_sentetik.md`.

## Okuma notları

- Tüm 116 deneyde en düşük MdAPE Terzaghi'de, en yüksek R² Meyerhof'tadır.
- B > 0,3 m'de Random Forest'ın MdAPE'si Terzaghi'den düşüktür, ama R²'si daha kötüdür.
- Sentetik satır eklemek iki modelde de sonucu iyileştirmedi.
- İnce zemin qu, temel tipi ve zemin sınıfı Faz 5 deneyleridir: `ince_qu.csv`, `temel_tipi.csv`, `zemin_sinifi.csv`.
