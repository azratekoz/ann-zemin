# Hibrit karar: sentetik doğrulama sahalarında (farklı korelasyon katsayıları)

Karar verilemez oranı: %32.5

| | saha | doğruluk | makro F1 | güvensiz hata |
|---|---|---|---|---|
| hibrit (karar verilen sahalar) | 1351 | 0.823 | 0.710 | 0.073 |
| yedek formül (karar verilen sahalar) | 1351 | 0.825 | 0.693 | 0.100 |
| yedek formül (bütün sahalar) | 2000 | 0.830 | 0.688 | 0.093 |

Güvensiz hata: gerçeğinden daha hafif temel önerilen sahaların oranı.

Karmaşıklık matrisi (satır: etiket, sütun: hibrit, karar verilen sahalar):

| etiket            |   yuzeysel |   radye |   radye+iyilestirme |   kazikli |
|:------------------|-----------:|--------:|--------------------:|----------:|
| yuzeysel          |        493 |      39 |                  15 |        49 |
| radye             |         12 |      22 |                   1 |        20 |
| radye+iyilestirme |         30 |       2 |                 148 |        17 |
| kazikli           |         26 |      19 |                   9 |       449 |

