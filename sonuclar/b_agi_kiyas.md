# Kıyas tablosu: temel sınıfı (sentetik test sahaları, farklı korelasyon katsayıları)

Eğitim 30000 saha, test 2000 saha (uret(..., 3, 'dogrulama')). Güvensiz: gerçeğinden hafif temel.
Etiket, gerçek parametrelerle karar4; hiçbir yöntem gerçek parametreyi görmez.

| yontem                                                |    n |   dogruluk |   makro_f1 |   guvensiz |
|:------------------------------------------------------|-----:|-----------:|-----------:|-----------:|
| Yedek formül kuralı (bütün sahalar)                   | 2000 |      0.83  |      0.688 |      0.094 |
| Random Forest (saha özeti)                            | 2000 |      0.73  |      0.555 |      0.149 |
| B Ağı (uçtan uca)                                     | 2000 |      0.637 |      0.559 |      0.215 |
| Hibrit, karar verilen sahalar (karar verilemez %32.5) | 1351 |      0.823 |      0.71  |      0.073 |
| B Ağı, yalnız hibritin karar verdiği sahalar          | 1351 |      0.637 |      0.558 |      0.218 |
| Yedek formül, yalnız hibritin karar verdiği sahalar   | 1351 |      0.825 |      0.693 |      0.1   |


