# Kil ağı: ölçülmüş veriyle karşılaştırma (Mbarak vd., 230 satır)

5 katlı çapraz doğrulama, kat dışı tahminler. RMSE ve MdAPE kPa / % cinsinden, ± tohumlar arası std.
Mbarak'ın yayımlanmış formülü bu veriyle uydurulduğu için testte iyimserdir.

| model                                  | girdi    | alt_kume            |   n | r2          | rmse       | mdape      |
|:---------------------------------------|:---------|:--------------------|----:|:------------|:-----------|:-----------|
| Stroud (formül)                        | N60+PI   | tümü                | 230 | 0.50 ± 0.00 | 46.3 ± 0.0 | 36.2 ± 0.0 |
| Stroud (formül)                        | N60+PI   | sert kil (N60 > 21) |  82 | 0.22 ± 0.00 | 63.8 ± 0.0 | 33.8 ± 0.0 |
| Mbarak doğrusal (yayımlanmış, iyimser) | N60      | tümü                | 230 | 0.47 ± 0.00 | 47.5 ± 0.0 | 32.6 ± 0.0 |
| Mbarak doğrusal (yayımlanmış, iyimser) | N60      | sert kil (N60 > 21) |  82 | 0.11 ± 0.00 | 68.5 ± 0.0 | 32.0 ± 0.0 |
| Doğrusal (yeniden uydurulan)           | N60      | tümü                | 230 | 0.52 ± 0.00 | 45.1 ± 0.0 | 31.4 ± 0.0 |
| Doğrusal (yeniden uydurulan)           | N60      | sert kil (N60 > 21) |  82 | 0.23 ± 0.00 | 63.6 ± 0.0 | 34.0 ± 0.0 |
| Random Forest                          | N60+PI+w | tümü                | 230 | 0.59 ± 0.00 | 41.9 ± 0.2 | 26.3 ± 0.6 |
| Random Forest                          | N60+PI+w | sert kil (N60 > 21) |  82 | 0.35 ± 0.00 | 58.2 ± 0.2 | 23.9 ± 0.3 |
| MLP                                    | N60+PI+w | tümü                | 230 | 0.55 ± 0.02 | 43.8 ± 0.8 | 30.7 ± 0.8 |
| MLP                                    | N60+PI+w | sert kil (N60 > 21) |  82 | 0.26 ± 0.03 | 62.2 ± 1.2 | 32.2 ± 1.1 |
| Random Forest                          | N60+PI   | tümü                | 230 | 0.45 ± 0.01 | 48.2 ± 0.2 | 30.3 ± 0.2 |
| Random Forest                          | N60+PI   | sert kil (N60 > 21) |  82 | 0.12 ± 0.01 | 68.0 ± 0.4 | 30.2 ± 0.4 |
| MLP                                    | N60+PI   | tümü                | 230 | 0.47 ± 0.04 | 47.2 ± 2.0 | 32.9 ± 0.7 |
| MLP                                    | N60+PI   | sert kil (N60 > 21) |  82 | 0.15 ± 0.10 | 66.8 ± 3.8 | 33.6 ± 1.2 |

**Sonuç:** en iyi ağ (N60+PI+w) RMSE 43.8 ± 0.8 kPa; en iyi formül 45.1 kPa; Random Forest 41.9 kPa. Ağ formülle aynı düzeyde: fark 1.3 kPa, ağın kendi sonucu eğitimden eğitime ±0.8 kPa oynuyor. Yalnız N60+PI ile ağ formülden kötü (47.2 kPa); çoğu raporda su içeriği yok. Ağ, sayfada "formülden daha iyi" diye sunulmaz; dış veri için `kil_dis_test.md`.

Makaledeki test R² değerleri (kendi bölmeleriyle): basit doğrusal 0,55; en iyi model 0,73.

Python 3.13.18, numpy 2.4.6, pandas 2.2.3, scikit-learn 1.6.1.
