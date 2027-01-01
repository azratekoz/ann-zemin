# Ankara vakası, Aşama 1 kuralıyla

Konut, 12,5 kPa/kat (varsayım, kaynağı yok). Raporda kat sayısı ve temel derinliği yok; iki temel derinliği denendi. `*` = hesaplar aynı sonucu vermiyor (en temkinli olanı yazıldı).

|   kat | bodrumsuz, D = dolgu altı: BİNA   | bodrumsuz, D = dolgu altı: SK-1   | bodrumsuz, D = dolgu altı: SK-2   | bodrumlu, D = 3 m: BİNA   | bodrumlu, D = 3 m: SK-1   | bodrumlu, D = 3 m: SK-2   |
|------:|:----------------------------------|:----------------------------------|:----------------------------------|:--------------------------|:--------------------------|:--------------------------|
|     1 | yeterli                           | yeterli                           | yeterli                           | yeterli                   | yeterli                   | yeterli                   |
|     2 | yeterli                           | yeterli                           | yeterli                           | yeterli                   | yeterli                   | yeterli                   |
|     3 | yeterli                           | yeterli                           | yeterli                           | yeterli                   | yeterli                   | yeterli                   |
|     4 | radye*                            | radye*                            | yeterli                           | radye*                    | radye*                    | yeterli                   |
|     5 | radye*                            | radye*                            | radye*                            | radye*                    | radye*                    | radye*                    |
|     6 | radye                             | radye                             | radye                             | radye                     | radye                     | radye                     |
|     7 | radye                             | radye                             | radye                             | radye                     | radye                     | radye                     |
|     8 | kazikli*                          | kazikli*                          | radye                             | kazikli*                  | kazikli*                  | radye                     |
|     9 | kazikli*                          | kazikli*                          | radye                             | kazikli*                  | kazikli*                  | radye                     |
|    10 | kazikli*                          | kazikli*                          | kazikli*                          | kazikli*                  | kazikli*                  | kazikli*                  |
|    11 | kazikli                           | kazikli*                          | kazikli                           | kazikli                   | kazikli*                  | kazikli                   |
|    12 | kazikli                           | kazikli                           | kazikli                           | kazikli                   | kazikli                   | kazikli                   |

## Örnek: 4 kat, bodrumsuz

| sondaj   |   D | sonuc   |   qa_min |   qa_max |   rapor_qa | nedenler                                                                                                                                                                                          |
|:---------|----:|:--------|---------:|---------:|-----------:|:--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| SK-1     | 1.5 | radye   |     88.8 |    138.5 |      102   | Hesap yöntemi sonucu değiştiriyor: Stroud, K=5,14×1,2 88,8 kPa ile radye, Türkiye, K=5,7×1,3 138,5 kPa ile yeterli (yük 50 kPa). | Raporun kendi qa değeri 102 kPa; aynı kuralla yeterli çıkıyor. |
| SK-2     | 1   | yeterli |    134.2 |    134.2 |      112.8 |                                                                                                                                                                                                   |

