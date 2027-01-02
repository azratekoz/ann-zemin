# A Ağı: sentetik ön eğitim ve gerçek ince ayar

Sentetik: 50000 eğitim sahası (675980 nokta), 5000 doğrulama sahası (farklı korelasyon katsayıları). 5 tohumlu topluluk. Gerçek: Mbarak 230 ölçülmüş cu, 5 katlı çapraz doğrulama; İngiltere ve Ankara hiç eğitime girmedi.

kat_1_5: tahmini ölçülenin 1,5 katı içinde kalan oran. kapsama_80: %80 aralığın ölçüleni kapsama oranı (hedef 0,80). ort_oran > 1: fazla tahmin (güvensiz yön).

| veri            | yontem                              |   log_rmse |   r2_log |   rmse_kpa |   kat_1_5 |   ort_oran | kapsama_80   |
|:----------------|:------------------------------------|-----------:|---------:|-----------:|----------:|-----------:|:-------------|
| Mbarak (5 kat)  | Yalnız sentetik                     |       0.5  |     0.5  |       44   |      0.61 |       1.28 | 0.67         |
| Mbarak (5 kat)  | Yalnız gerçek                       |       0.46 |     0.58 |       42.9 |      0.65 |       1.11 | 0.79         |
| Mbarak (5 kat)  | Sentetik + gerçek                   |       0.45 |     0.59 |       42.6 |      0.65 |       1.11 | 0.79         |
| Mbarak (5 kat)  | Sentetik + gerçek, ilk katman donuk |       0.45 |     0.59 |       43.7 |      0.66 |       1.11 | 0.81         |
| Mbarak (5 kat)  | Stroud (formül)                     |       0.57 |     0.34 |       46.3 |      0.54 |       1.16 |              |
| Mbarak (5 kat)  | Doğrusal, yeniden uydurulan         |       0.5  |     0.51 |       45.2 |      0.6  |       1.25 |              |
| Mbarak (5 kat)  | Random Forest (N60, PI, w)          |       0.47 |     0.56 |       42.1 |      0.66 |       1.23 |              |
| Ankara (4)      | Yalnız sentetik                     |       0.92 |   -12.63 |       74.3 |      0.25 |       2.32 | 0.25         |
| Ankara (4)      | Yalnız gerçek                       |       1.05 |   -16.85 |       95.8 |      0.25 |       2.84 | 0.25         |
| Ankara (4)      | Sentetik + gerçek                   |       1.12 |   -19.42 |      107.3 |      0.25 |       3.04 | 0.25         |
| Ankara (4)      | Doğrusal (Mbarak ile)               |       0.25 |    -0.03 |       14.1 |      1    |       1.1  |              |
| İngiltere (135) | Yalnız sentetik                     |       0.49 |    -0.2  |       52.8 |      0.6  |       1.27 | 0.63         |
| İngiltere (135) | Yalnız gerçek                       |       0.88 |    -2.82 |      132.1 |      0.27 |       2.38 | 0.64         |
| İngiltere (135) | Sentetik + gerçek                   |       0.58 |    -0.64 |       67.6 |      0.61 |       1.57 | 0.69         |
| İngiltere (135) | Doğrusal (Mbarak ile)               |       0.5  |    -0.25 |       54.5 |      0.65 |       1.34 |              |

## Sentetik doğrulama kümesinde kafa başına (formül ezberleme kontrolü)

|     n |   log_rmse |   r2_log |   rmse_kpa |   kat_1_5 |   ort_oran |   kapsama_80 | kafa   |     mae |
|------:|-----------:|---------:|-----------:|----------:|-----------:|-------------:|:-------|--------:|
| 30530 |      0.412 |    0.811 |     40.212 |     0.652 |      1.125 |        0.618 | ln_cu  | nan     |
| 30530 |      0.487 |    0.755 |   5091.28  |     0.584 |      1.172 |        0.685 | ln_M   | nan     |
| 36448 |    nan     |  nan     |    nan     |   nan     |    nan     |        0.666 | phi    |   1.625 |
| 36448 |      0.436 |    0.766 |  24316.9   |     0.686 |      1.117 |        0.795 | ln_Es  | nan     |


