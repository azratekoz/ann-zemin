# Kil dayanımı: dış test (eğitimde olmayan veri)

## İngiltere (Briggs 2025, ayrışmış çamurtaşı killeri, 135 çift)
PI ve su içeriği yok; yalnız N60 ile çalışan yöntemler. Hepsi Mbarak verisinin tamamıyla kuruldu.
ort_oran = ortalama (tahmin / ölçülen); 1'den büyükse yöntem dayanımı fazla tahmin ediyor.

| yontem                              | alt_kume    |   n |    r2 |   rmse |   mdape |   ort_oran |
|:------------------------------------|:------------|----:|------:|-------:|--------:|-----------:|
| Mbarak doğrusal (yayımlanmış)       | tümü        | 135 |  0    |   46.4 |    31.4 |       1.15 |
| Mbarak doğrusal (yayımlanmış)       | Charmouth   |  53 |  0.36 |   37.3 |    23.8 |       1.1  |
| Mbarak doğrusal (yayımlanmış)       | Oxford Clay |  70 | -0.2  |   51.8 |    35.3 |       1.17 |
| Mbarak doğrusal (yayımlanmış)       | Whitby      |  12 | -0.44 |   49.1 |    37   |       1.24 |
| Doğrusal (Mbarak verisiyle yeniden) | tümü        | 135 | -0.37 |   54.5 |    26.7 |       1.34 |
| Doğrusal (Mbarak verisiyle yeniden) | Charmouth   |  53 |  0.03 |   45.7 |    24.2 |       1.29 |
| Doğrusal (Mbarak verisiyle yeniden) | Oxford Clay |  70 | -0.54 |   58.6 |    27   |       1.36 |
| Doğrusal (Mbarak verisiyle yeniden) | Whitby      |  12 | -1.5  |   64.6 |    32.5 |       1.46 |
| Stroud, PI bilinmiyor (f1 = 5,0)    | tümü        | 135 | -0.84 |   63.1 |    27.5 |       1.41 |
| Stroud, PI bilinmiyor (f1 = 5,0)    | Charmouth   |  53 | -0.4  |   55   |    25.3 |       1.36 |
| Stroud, PI bilinmiyor (f1 = 5,0)    | Oxford Clay |  70 | -0.96 |   66.2 |    27.2 |       1.43 |
| Stroud, PI bilinmiyor (f1 = 5,0)    | Whitby      |  12 | -2.52 |   76.6 |    36   |       1.56 |
| Ağ (yalnız N60)                     | tümü        | 135 | -0.34 |   53.9 |    33   |       1.2  |
| Ağ (yalnız N60)                     | Charmouth   |  53 |  0.15 |   42.8 |    25.6 |       1.16 |
| Ağ (yalnız N60)                     | Oxford Clay |  70 | -0.59 |   59.5 |    35.8 |       1.2  |
| Ağ (yalnız N60)                     | Whitby      |  12 | -1.36 |   62.8 |    44.8 |       1.33 |
| Random Forest (yalnız N60)          | tümü        | 135 | -0.43 |   55.6 |    28.8 |       1.31 |
| Random Forest (yalnız N60)          | Charmouth   |  53 | -0.07 |   48.1 |    27.6 |       1.27 |
| Random Forest (yalnız N60)          | Oxford Clay |  70 | -0.47 |   57.4 |    29.3 |       1.3  |
| Random Forest (yalnız N60)          | Whitby      |  12 | -2.24 |   73.6 |    35.7 |       1.5  |

## Ankara (UD numunelerinde ölçülmüş 4 cu, kPa)
Metrik için az; tek tek. İki numune GC (killi çakıl). UU deneyinde phi de bulundu (5-9°), UD ile SPT derinlikleri 0,5-1 m farklı. Ağ, sayfaya girecek ağırlıklarla (`kil_agi_agirlik.json`) hesaplandı.

| id             | uscs   |   n60 |   pi |    w |   cu_olculen |   Ağ (N60, PI, w; sayfadaki) |   Random Forest (N60, PI, w) |   Stroud |   Mbarak doğrusal |
|:---------------|:-------|------:|-----:|-----:|-------------:|-----------------------------:|-----------------------------:|---------:|------------------:|
| ankara_SK-1_02 | CI     |    15 | 24.9 | 18.6 |         64.7 |                         80.6 |                        119.9 |     78.3 |              74.2 |
| ankara_SK-1_04 | CI     |     8 | 25.1 | 29.9 |         69.6 |                         44   |                         42.8 |     41.7 |              54.8 |
| ankara_SK-2_03 | GC     |     7 | 23.1 | 19.6 |         43.1 |                         52.3 |                         71.4 |     36.9 |              52   |
| ankara_SK-2_07 | GC     |     9 | 21.5 | 19.3 |         39.2 |                         57   |                         82.3 |     47.8 |              57.6 |


**Özet (ekip, 2027-01-02):** Ankara'daki 4 ölçümün dördünde de ağın hatası en iyi formülünkinden büyük; İngiltere'de bütün yöntemler dayanımı fazla tahmin ediyor. Rapor için: "Ağ formülle aynı düzeyde, Random Forest biraz daha iyi, gerçek dış verilerde hiçbiri formülü net geçemiyor."
