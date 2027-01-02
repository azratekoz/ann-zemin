# Hibrit karar: sentetik doğrulama sahalarında (farklı korelasyon katsayıları)

Karar verilemez oranı: %16.6

| | saha | doğruluk | makro F1 | güvensiz hata |
|---|---|---|---|---|
| hibrit (karar verilen sahalar) | 1667 | 0.824 | 0.705 | 0.068 |
| yedek formül (karar verilen sahalar) | 1667 | 0.834 | 0.698 | 0.093 |
| yedek formül (bütün sahalar) | 2000 | 0.830 | 0.688 | 0.093 |

Güvensiz hata: gerçeğinden daha hafif temel önerilen sahaların oranı.

Karmaşıklık matrisi (satır: etiket, sütun: hibrit, karar verilen sahalar):

| etiket            |   yuzeysel |   radye |   radye+iyilestirme |   kazikli |
|:------------------|-----------:|--------:|--------------------:|----------:|
| yuzeysel          |        604 |      55 |                  21 |        62 |
| radye             |         12 |      23 |                   1 |        23 |
| radye+iyilestirme |         36 |       2 |                 205 |        18 |
| kazikli           |         29 |      22 |                  12 |       542 |

