# Kontrol notu: zemin sınıfı (iri / ince), yardımcı çıktı

Betik: `kod/deney_zemin_sinifi.py`. Çıktılar: `sonuclar/zemin_sinifi.csv`, `zemin_sinifi_karisiklik.csv`.
Taipei, 570 numune (ince 417, iri 153), saha bazlı 5 kat, tohumlar 42–46.

Tane boyu yüzdeleri ve USCS girdi değildir (sınıf onlardan türer). Ana set `saha`: SPT N, derinlik,
yeraltı suyu derinliği, γ. `saha_pi` PI ekler; PI sınıflandırmada kullanılan bir lab deneyi olduğundan
ana sonuç sayılmaz. MLP: [girdi, 8, 1], tanh, sigmoid çıkış, dengeli sınıf ağırlığı; ayar araması yok.

| girdi | model | doğruluk | precision | recall | makro F1 | F1 iri | F1 ince |
|---|---|---|---|---|---|---|---|
| saha | cogunluk | 0,732 | 0,366 | 0,500 | 0,422 ± 0,000 | 0,000 | 0,845 |
| saha | lojistik | 0,833 | 0,788 | 0,822 | 0,801 ± 0,000 | 0,720 | 0,881 |
| saha | random_forest | 0,832 | 0,786 | 0,813 | 0,797 ± 0,006 | 0,712 | 0,882 |
| saha | mlp | 0,831 | 0,787 | 0,825 | 0,800 ± 0,011 | 0,721 | 0,879 |
| saha_pi | cogunluk | 0,732 | 0,366 | 0,500 | 0,422 ± 0,000 | 0,000 | 0,845 |
| saha_pi | lojistik | 0,925 | 0,892 | 0,934 | 0,909 ± 0,000 | 0,872 | 0,947 |
| saha_pi | random_forest | 0,934 | 0,909 | 0,926 | 0,917 ± 0,003 | 0,880 | 0,954 |
| saha_pi | mlp | 0,919 | 0,885 | 0,927 | 0,902 ± 0,004 | 0,862 | 0,942 |

## Okuma

- Sahada bilinen dört girdiyle MLP doğruluk 0,83, makro F1 0,80. "Hep ince" demek 0,73 / 0,42.
- MLP, lojistik regresyon ve Random Forest aynı düzeyde; MLP'nin üstünlüğü yok.
- PI eklenince makro F1 0,90'a çıkıyor.
- Sonuç 13 Taipei sahasına aittir. MLP dış eğitimin yaklaşık %80'iyle, diğerleri tamamıyla eğitildi.

Ortam: Python 3.13.18, numpy 2.5.5, pandas 3.1.1, scikit-learn 1.9.1, Linux-6.18.44-fc-v5796-x86_64-with-glibc2.39. Colab'da değil, ayrı bir Linux ortamında koşuldu.
