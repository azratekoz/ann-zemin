# Ankara vakası, Aşama 1 kuralıyla

Bina sonucu (iki sondajın en olumsuzu). Kat başına yük 12,5 kPa (varsayım, kaynağı yok). Raporda kat sayısı ve temel derinliği yok. `*` = hesaplar aynı sonucu vermiyor (en temkinli olanı yazıldı).

|   kat | bodrumsuz, 12,5 (varsayım)   | bodrumsuz, 12,5-15 (eski, 15 kaynaksız)   | bodrumlu, 12,5 (varsayım)   | bodrumlu, 12,5-15 (eski, 15 kaynaksız)   |
|------:|:-----------------------------|:------------------------------------------|:----------------------------|:-----------------------------------------|
|     1 | yeterli                      | yeterli                                   | yeterli                     | yeterli                                  |
|     2 | yeterli                      | yeterli                                   | yeterli                     | yeterli                                  |
|     3 | yeterli                      | radye*                                    | yeterli                     | radye*                                   |
|     4 | radye*                       | radye*                                    | radye*                      | radye*                                   |
|     5 | radye*                       | radye*                                    | radye*                      | radye*                                   |
|     6 | radye                        | kazikli*                                  | radye                       | kazikli*                                 |
|     7 | radye                        | kazikli*                                  | radye                       | kazikli*                                 |
|     8 | kazikli*                     | kazikli*                                  | kazikli*                    | kazikli*                                 |
|     9 | kazikli*                     | kazikli*                                  | kazikli*                    | kazikli*                                 |
|    10 | kazikli*                     | kazikli*                                  | kazikli*                    | kazikli*                                 |
|    11 | kazikli                      | kazikli                                   | kazikli                     | kazikli                                  |
|    12 | kazikli                      | kazikli                                   | kazikli                     | kazikli                                  |

## Kararın değiştiği bina yükü (kPa)

Bina yükü esik_radye'yi geçerse radye, esik_kazikli'yi geçerse kazıklı. kat_* = 12,5 kPa/kat ile karşılık gelen kat sayısı (yalnız varsayım altında).

| sondaj   | bodrum   |   D |   qa_min |   rapor_qa |   esik_radye |   esik_kazikli |   kat_radye |   kat_kazikli |
|:---------|:---------|----:|---------:|-----------:|-------------:|---------------:|------------:|--------------:|
| SK-1     | False    | 1.5 |     88.8 |      102   |         44.4 |           88.8 |         3.6 |           7.1 |
| SK-2     | False    | 1   |    134.2 |      112.8 |         56.4 |          112.8 |         4.5 |           9   |
| SK-1     | True     | 3   |     88.8 |      102   |         44.4 |           88.8 |         3.6 |           7.1 |
| SK-2     | True     | 3   |    134.2 |      112.8 |         56.4 |          112.8 |         4.5 |           9   |

