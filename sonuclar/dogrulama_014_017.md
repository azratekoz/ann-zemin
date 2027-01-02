# 014-017 test raporlarıyla doğrulama (son test değil)

Protokol ve varsayımlar `kod/dogrulama_014_017.py` başında. Deprem ivmesi raporlarda yok: esas PGA 0.4 g, Mw 7.0 (varsayım); 0,20 ve 0,60 g duyarlılık için.

SPT satırı: 203 (6 deney yapılamamış, 8 refü).

## Saha sonucu

|   rapor |   pga | hibrit            | yedek             | dogru_cevap       | hibrit_sonuc     | yedek_sonuc      |
|--------:|------:|:------------------|:------------------|:------------------|:-----------------|:-----------------|
|     014 |   0.2 | kazikli           | radye+iyilestirme | radye+iyilestirme | temkinli (ağır)  | doğru            |
|     014 |   0.4 | radye+iyilestirme | radye+iyilestirme | radye+iyilestirme | doğru            | doğru            |
|     014 |   0.6 | radye+iyilestirme | radye+iyilestirme | radye+iyilestirme | doğru            | doğru            |
|     015 |   0.2 | karar verilemez   | kazikli           | radye+iyilestirme | karar verilemez  | temkinli (ağır)  |
|     015 |   0.4 | karar verilemez   | kazikli           | radye+iyilestirme | karar verilemez  | temkinli (ağır)  |
|     015 |   0.6 | karar verilemez   | kazikli           | radye+iyilestirme | karar verilemez  | temkinli (ağır)  |
|     016 |   0.2 | yuzeysel          | yuzeysel          | yuzeysel          | doğru            | doğru            |
|     016 |   0.4 | yuzeysel          | yuzeysel          | yuzeysel          | doğru            | doğru            |
|     016 |   0.6 | yuzeysel          | yuzeysel          | yuzeysel          | doğru            | doğru            |
|     017 |   0.2 | yuzeysel          | yuzeysel          | radye+iyilestirme | GÜVENSİZ (hafif) | GÜVENSİZ (hafif) |
|     017 |   0.4 | kazikli           | kazikli           | radye+iyilestirme | temkinli (ağır)  | temkinli (ağır)  |
|     017 |   0.6 | kazikli           | kazikli           | radye+iyilestirme | temkinli (ağır)  | temkinli (ağır)  |

## Kuyu ayrıntısı (PGA 0.4 g)

|   rapor | kuyu   | hibrit            | yedek             |   qa_tekil |   qa_radye |   s_radye |   fs_min |   sivi_derin | neden                                                                                                                    |
|--------:|:-------|:------------------|:------------------|-----------:|-----------:|----------:|---------:|-------------:|:-------------------------------------------------------------------------------------------------------------------------|
|     014 | SK-1   | radye+iyilestirme | radye+iyilestirme |      169.9 |      131.2 |      37.1 |      0.8 |          9   | Sıvılaşma: FS < 1.1 (7.5-9 m), iyileştirme sınırı 15 m içinde.                                                           |
|     014 | SK-2   | radye+iyilestirme | radye+iyilestirme |      124.7 |       97.8 |      40.8 |      0.5 |          9   | Sıvılaşma: FS < 1.1 (7.5-9 m), iyileştirme sınırı 15 m içinde.                                                           |
|     014 | SK-3   | radye+iyilestirme | radye+iyilestirme |      117.5 |       92.5 |      52.7 |      0.5 |          9   | Sıvılaşma: FS < 1.1 (9-9 m), iyileştirme sınırı 15 m içinde.                                                             |
|     014 | SK-4   | radye+iyilestirme | radye+iyilestirme |      168.2 |      129.9 |      36.3 |      1   |          7.5 | Sıvılaşma: FS < 1.1 (7.5-7.5 m), iyileştirme sınırı 15 m içinde.                                                         |
|     015 | SK-1   | karar verilemez   | kazikli           |       73.1 |       53.6 |      61.1 |      0.6 |         21   | 6 m: FC eğitim aralığının dışında | Karar verilemez: mühendis değerlendirmesi gerekli. Yedek hesap yalnız bilgi içindir. |
|     015 | SK-2   | karar verilemez   | radye+iyilestirme |       84.5 |       54.4 |      64   |      0.5 |         16.5 | 6 m: FC eğitim aralığının dışında | Karar verilemez: mühendis değerlendirmesi gerekli. Yedek hesap yalnız bilgi içindir. |
|     015 | SK-3   | radye+iyilestirme | radye+iyilestirme |      105.8 |       58.9 |      38.3 |      0.4 |         16.5 | Sıvılaşma: FS < 1.1 (15-16.5 m), iyileştirme sınırı 15 m içinde.                                                         |
|     015 | SK-4   | karar verilemez   | kazikli           |       68.5 |       52.4 |      72.2 |      0.7 |         19.5 | 6 m: FC eğitim aralığının dışında | Karar verilemez: mühendis değerlendirmesi gerekli. Yedek hesap yalnız bilgi içindir. |
|     016 | SK-1   | yuzeysel          | yuzeysel          |      245.2 |      186.8 |      12.4 |    nan   |        nan   |                                                                                                                          |
|     016 | SK-2   | yuzeysel          | yuzeysel          |      273.6 |      206.1 |      11.9 |    nan   |        nan   |                                                                                                                          |
|     016 | SK-3   | yuzeysel          | yuzeysel          |      212.7 |      162.8 |      12.4 |    nan   |        nan   |                                                                                                                          |
|     017 | SK-1   | radye+iyilestirme | radye+iyilestirme |     1218.4 |     1599.6 |      28.7 |      0.9 |         15   | Sıvılaşma: FS < 1.1 (15-15 m), iyileştirme sınırı 15 m içinde.                                                           |
|     017 | SK-2   | radye+iyilestirme | radye+iyilestirme |     1319   |     1730.9 |      22.8 |      1.1 |         15   | Sıvılaşma: FS < 1.1 (15-15 m), iyileştirme sınırı 15 m içinde.                                                           |
|     017 | SK-3   | kazikli           | kazikli           |     1236.5 |     1628.9 |      25.4 |      0.9 |         21   | Sıvılaşma 21 m'ye iniyor, iyileştirme sınırının altında.                                                                 |

