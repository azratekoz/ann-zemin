# Kontrol notu: Ağ 1 MLP, dış test sonucu (5E)

Betik: `kod/degerlendir_mlp_ag1.py`. Ayarlar koşudan önce, yalnız iç doğrulamayla kilitlendi (5B-5D):
tanh 8, Xavier, Adam, η = 0.01, batch 16. Tohumlar [42, 43, 44, 45, 46], saha bazlı 5 dış kat.

- `MLP` (ana sonuç): L2 0.01, sabit 500 epoch, dış eğitimin tamamı.
- `MLP_erken_durdurma` (ikincil): L2 yok, sabır 50, dış eğitimin yaklaşık %80'i. Medyan en iyi epoch: {'phi_tumu_A': 42.0, 'phi_tumu_B': 195.0, 'phi_aralik_ici_A': 36.0, 'phi_aralik_ici_B': 13.0, 'cu_A': 91.0, 'cu_B': 170.0}.

## Sonuçlar (tohum ortalaması ± std)

RMSE ve MAE birimi φ için derece, cu için kPa.

| Görev | Girdi | Model | n | MdAPE % | RMSE | R² | MAE |
|---|---|---|---|---|---|---|---|
| phi_tumu | – | Formül | 153 | 3.06 ± 0.00 | 1.57 ± 0.00 | 0.916 ± 0.000 | 1.23 ± 0.00 |
| phi_tumu | A | Ridge | 153 | 3.91 ± 0.00 | 2.89 ± 0.00 | 0.716 ± 0.000 | 1.98 ± 0.00 |
| phi_tumu | A | RF | 153 | 4.24 ± 0.20 | 2.86 ± 0.05 | 0.720 ± 0.009 | 1.95 ± 0.03 |
| phi_tumu | A | GB | 153 | 4.69 ± 0.04 | 2.37 ± 0.05 | 0.808 ± 0.008 | 1.83 ± 0.02 |
| phi_tumu | A | MLP | 153 | 3.73 ± 0.09 | 2.06 ± 0.03 | 0.855 ± 0.005 | 1.57 ± 0.03 |
| phi_tumu | A | MLP_erken_durdurma | 153 | 4.39 ± 0.33 | 2.62 ± 0.36 | 0.762 ± 0.065 | 1.96 ± 0.17 |
| phi_tumu | B | Ridge | 153 | 4.05 ± 0.00 | 2.28 ± 0.00 | 0.823 ± 0.000 | 1.74 ± 0.00 |
| phi_tumu | B | RF | 153 | 3.89 ± 0.08 | 1.97 ± 0.02 | 0.868 ± 0.003 | 1.56 ± 0.02 |
| phi_tumu | B | GB | 153 | 3.50 ± 0.00 | 1.91 ± 0.00 | 0.876 ± 0.000 | 1.49 ± 0.00 |
| phi_tumu | B | MLP | 153 | 3.08 ± 0.05 | 1.69 ± 0.02 | 0.902 ± 0.002 | 1.31 ± 0.01 |
| phi_tumu | B | MLP_erken_durdurma | 153 | 3.19 ± 0.07 | 1.88 ± 0.15 | 0.879 ± 0.019 | 1.38 ± 0.06 |
| phi_aralik_ici | – | Formül | 95 | 2.89 ± 0.00 | 1.61 ± 0.00 | 0.635 ± 0.000 | 1.27 ± 0.00 |
| phi_aralik_ici | A | Ridge | 95 | 3.80 ± 0.00 | 2.17 ± 0.00 | 0.337 ± 0.000 | 1.63 ± 0.00 |
| phi_aralik_ici | A | RF | 95 | 3.95 ± 0.22 | 1.90 ± 0.02 | 0.489 ± 0.010 | 1.54 ± 0.03 |
| phi_aralik_ici | A | GB | 95 | 4.12 ± 0.18 | 1.93 ± 0.02 | 0.477 ± 0.009 | 1.58 ± 0.01 |
| phi_aralik_ici | A | MLP | 95 | 3.37 ± 0.12 | 1.92 ± 0.04 | 0.481 ± 0.023 | 1.51 ± 0.03 |
| phi_aralik_ici | A | MLP_erken_durdurma | 95 | 3.50 ± 0.14 | 1.91 ± 0.12 | 0.483 ± 0.067 | 1.50 ± 0.08 |
| phi_aralik_ici | B | Ridge | 95 | 3.19 ± 0.00 | 1.59 ± 0.00 | 0.643 ± 0.000 | 1.29 ± 0.00 |
| phi_aralik_ici | B | RF | 95 | 3.13 ± 0.13 | 1.60 ± 0.02 | 0.637 ± 0.007 | 1.31 ± 0.02 |
| phi_aralik_ici | B | GB | 95 | 3.25 ± 0.00 | 1.72 ± 0.00 | 0.580 ± 0.000 | 1.38 ± 0.00 |
| phi_aralik_ici | B | MLP | 95 | 2.68 ± 0.09 | 1.45 ± 0.01 | 0.702 ± 0.004 | 1.16 ± 0.01 |
| phi_aralik_ici | B | MLP_erken_durdurma | 95 | 2.70 ± 0.20 | 1.44 ± 0.02 | 0.705 ± 0.007 | 1.14 ± 0.01 |
| cu | – | Formül | 407 | 9.05 ± 0.00 | 5.18 ± 0.00 | 0.954 ± 0.000 | 3.18 ± 0.00 |
| cu | A | Ridge | 407 | 25.15 ± 0.00 | 36.13 ± 0.00 | -1.212 ± 0.000 | 11.00 ± 0.00 |
| cu | A | RF | 407 | 13.63 ± 0.29 | 7.67 ± 0.06 | 0.900 ± 0.002 | 4.58 ± 0.03 |
| cu | A | GB | 407 | 12.66 ± 0.00 | 7.82 ± 0.01 | 0.896 ± 0.000 | 4.58 ± 0.01 |
| cu | A | MLP | 407 | 13.22 ± 0.19 | 7.07 ± 0.15 | 0.915 ± 0.004 | 4.50 ± 0.05 |
| cu | A | MLP_erken_durdurma | 407 | 13.69 ± 0.63 | 7.71 ± 0.51 | 0.899 ± 0.013 | 4.73 ± 0.30 |
| cu | B | Ridge | 407 | 23.04 ± 0.00 | 30.08 ± 0.00 | -0.533 ± 0.000 | 10.74 ± 0.00 |
| cu | B | RF | 407 | 11.42 ± 0.15 | 6.17 ± 0.03 | 0.935 ± 0.001 | 3.87 ± 0.02 |
| cu | B | GB | 407 | 10.38 ± 0.01 | 5.90 ± 0.01 | 0.941 ± 0.000 | 3.63 ± 0.01 |
| cu | B | MLP | 407 | 10.64 ± 0.38 | 5.66 ± 0.23 | 0.946 ± 0.004 | 3.55 ± 0.10 |
| cu | B | MLP_erken_durdurma | 407 | 9.55 ± 0.20 | 5.47 ± 0.19 | 0.949 ± 0.004 | 3.35 ± 0.06 |

## En iyi ML baseline ile kıyas

En iyi baseline, dış testteki RMSE'ye göre seçildi (MLP'nin aleyhine, temkinli bir kıyas).
Negatif fark MLP'nin daha iyi olduğunu gösterir. "Std", farkın tohumlar arası standart sapmasıdır; yalnız
model rastgeleliğini ölçer, saha veya veri belirsizliğini ölçmez.

| Görev | Girdi | Model | En iyi baseline | RMSE farkı (MLP − baseline) | İyi kat | Sonuç |
|---|---|---|---|---|---|---|
| phi_tumu | A | MLP | GB | -0.309 ± 0.080 | 5/5 | MLP iyi, std'yi aşıyor |
| phi_tumu | A | MLP_erken_durdurma | GB | +0.255 ± 0.364 | 2/5 | baseline iyi, std içinde |
| phi_tumu | B | MLP | GB | -0.216 ± 0.017 | 4/5 | MLP iyi, std'yi aşıyor |
| phi_tumu | B | MLP_erken_durdurma | GB | -0.026 ± 0.152 | 4/5 | MLP iyi, std içinde |
| phi_aralik_ici | A | MLP | RF | +0.016 ± 0.045 | 3/5 | baseline iyi, std içinde |
| phi_aralik_ici | A | MLP_erken_durdurma | RF | +0.009 ± 0.131 | 4/5 | baseline iyi, std içinde |
| phi_aralik_ici | B | MLP | Ridge | -0.137 ± 0.010 | 5/5 | MLP iyi, std'yi aşıyor |
| phi_aralik_ici | B | MLP_erken_durdurma | Ridge | -0.145 ± 0.018 | 5/5 | MLP iyi, std'yi aşıyor |
| cu | A | MLP | RF | -0.602 ± 0.164 | 4/5 | MLP iyi, std'yi aşıyor |
| cu | A | MLP_erken_durdurma | RF | +0.036 ± 0.488 | 3/5 | baseline iyi, std içinde |
| cu | B | MLP | GB | -0.242 ± 0.224 | 4/5 | MLP iyi, std'yi aşıyor |
| cu | B | MLP_erken_durdurma | GB | -0.431 ± 0.190 | 4/5 | MLP iyi, std'yi aşıyor |

## Sınırlılıklar

- Etiketler ölçüm değil, korelasyon + gürültüyle üretilmiş zayıf etiketlerdir; skorlar formülün geri öğrenilmesini gösterir. B seti üst sınır referansıdır.
- Ayarlar tüm katların iç doğrulama sonuçlarıyla seçildi; bir katın test satırları diğer katların eğitiminde olduğundan seçim tam iç içe (nested) değildir.
- Ayar araması phi_tumu ve cu için A setinde yapıldı; phi_aralik_ici ve B setine aynı ayarlar uygulandı.
- Baseline'larda hiperparametre ayarı yok (scikit-learn varsayılanları).

Ortam: Python 3.13.18, numpy 2.5.5, pandas 3.1.1, scikit-learn 1.9.1, matplotlib 3.11.2, Linux-6.6.159+-x86_64-with-glibc2.39.
Toplam süre: 315 s.
