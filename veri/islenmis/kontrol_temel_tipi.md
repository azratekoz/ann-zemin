# Kontrol notu: temel tipi sınıflandırması (5F)

Betik: `kod/deney_temel_tipi.py`. Çıktılar: `sonuclar/temel_tipi.csv`, `temel_tipi_karisiklik.csv`.
116 gerçek deney, yayın bazlı 5 kat, tohumlar 42–46. Kural: `veri_sozlugu.md`, Karar 3.

**Etiket ölçülen qu'dan kuralla türetilir; öğrenen model kuralı geri öğrenir.** 116 deneyde yeraltı suyu
sütunu olmadığından su kuralı uygulanmadı. Sınıflar: yeterli 44, radye 36, kazıklı 36.

İki yol karşılaştırıldı: (a) sınıfı doğrudan öğrenen modeller (`mlp_softmax_basi`, lojistik, RF, çoğunluk);
(b) `kural_*`: önce qu tahmin edilir, sonra kural uygulanır. Ana model sonuçlardan önce `mlp_softmax_basi`
olarak sabitlendi (yol haritası 5F: ortak gizli katmanlar, regresyon ve softmax başı, α = 1, dengeli sınıf
ağırlığı). Ayar araması yok. `mlp_softmax_basi` ve regresyon başı dış eğitimin yaklaşık %80'iyle eğitildi.

| model | alt küme | n | doğruluk | precision | recall | makro F1 | F1 yeterli | F1 radye | F1 kazıklı |
|---|---|---|---|---|---|---|---|---|---|
| cogunluk | tumu | 116 | 0,250 | 0,115 | 0,221 | 0,148 ± 0,000 | 0,412 | 0,033 | 0,000 |
| cogunluk | B<=0.3 | 64 | 0,125 | 0,042 | 0,333 | 0,074 ± 0,000 | 0,222 | 0,000 | 0,000 |
| cogunluk | B>0.3 | 52 | 0,404 | 0,252 | 0,222 | 0,229 ± 0,000 | 0,625 | 0,061 | 0,000 |
| lojistik | tumu | 116 | 0,603 | 0,580 | 0,584 | 0,581 ± 0,000 | 0,854 | 0,377 | 0,513 |
| lojistik | B<=0.3 | 64 | 0,516 | 0,468 | 0,479 | 0,472 ± 0,000 | 0,353 | 0,440 | 0,623 |
| lojistik | B>0.3 | 52 | 0,712 | 0,391 | 0,398 | 0,394 ± 0,000 | 0,972 | 0,210 | 0,000 |
| random_forest | tumu | 116 | 0,724 | 0,743 | 0,716 | 0,718 ± 0,021 | 0,867 | 0,618 | 0,671 |
| random_forest | B<=0.3 | 64 | 0,666 | 0,605 | 0,567 | 0,576 ± 0,006 | 0,308 | 0,649 | 0,770 |
| random_forest | B>0.3 | 52 | 0,796 | 0,484 | 0,563 | 0,509 ± 0,067 | 0,967 | 0,521 | 0,040 |
| mlp_softmax_basi | tumu | 116 | 0,591 | 0,554 | 0,571 | 0,554 ± 0,106 | 0,851 | 0,311 | 0,500 |
| mlp_softmax_basi | B<=0.3 | 64 | 0,512 | 0,511 | 0,518 | 0,496 ± 0,122 | 0,527 | 0,376 | 0,584 |
| mlp_softmax_basi | B>0.3 | 52 | 0,689 | 0,385 | 0,400 | 0,382 ± 0,089 | 0,927 | 0,105 | 0,114 |
| kural_terzaghi | tumu | 116 | 0,862 | 0,864 | 0,852 | 0,855 ± 0,000 | 0,926 | 0,771 | 0,866 |
| kural_terzaghi | B<=0.3 | 64 | 0,859 | 0,823 | 0,889 | 0,821 ± 0,000 | 0,696 | 0,800 | 0,967 |
| kural_terzaghi | B>0.3 | 52 | 0,865 | 0,521 | 0,667 | 0,573 ± 0,000 | 1,000 | 0,720 | 0,000 |
| kural_mlp_ag2 | tumu | 116 | 0,679 | 0,680 | 0,665 | 0,666 ± 0,042 | 0,872 | 0,508 | 0,618 |
| kural_mlp_ag2 | B<=0.3 | 64 | 0,637 | 0,666 | 0,603 | 0,596 ± 0,090 | 0,472 | 0,582 | 0,732 |
| kural_mlp_ag2 | B>0.3 | 52 | 0,731 | 0,429 | 0,458 | 0,440 ± 0,077 | 0,958 | 0,287 | 0,075 |
| kural_rf_regresyon | tumu | 116 | 0,764 | 0,752 | 0,753 | 0,751 ± 0,023 | 0,875 | 0,616 | 0,763 |
| kural_rf_regresyon | B<=0.3 | 64 | 0,613 | 0,582 | 0,625 | 0,593 ± 0,035 | 0,550 | 0,523 | 0,707 |
| kural_rf_regresyon | B>0.3 | 52 | 0,950 | 0,936 | 0,948 | 0,942 ± 0,011 | 0,964 | 0,861 | 1,000 |
| kural_mlp_regresyon_basi | tumu | 116 | 0,667 | 0,662 | 0,653 | 0,650 ± 0,063 | 0,879 | 0,475 | 0,598 |
| kural_mlp_regresyon_basi | B<=0.3 | 64 | 0,603 | 0,635 | 0,571 | 0,570 ± 0,066 | 0,506 | 0,513 | 0,692 |
| kural_mlp_regresyon_basi | B>0.3 | 52 | 0,746 | 0,491 | 0,498 | 0,490 ± 0,206 | 0,961 | 0,343 | 0,167 |

## Okuma

- Softmax başı zayıf: doğruluk 0,59, makro F1 0,55; lojistik regresyon (0,58) düzeyinde, Random Forest'ın (0,72) gerisinde.
- En iyi sonuç Terzaghi qu'suna kuralı uygulamak (doğruluk 0,86, makro F1 0,85).
- Temel tipi önerisi için pratik yol sınıflandırıcı değil, tahmin edilen qu'ya kuraldır. Bu tercih sonuç görüldükten sonra yapılmıştır.
- B > 0,3 m'de radye (9) ve kazıklı (7) çok az; bu alt kümenin makro F1'i oynaktır.

Ortam: Python 3.13.18, numpy 2.5.5, pandas 3.1.1, scikit-learn 1.9.1, Linux-6.18.44-fc-v5796-x86_64-with-glibc2.39. Colab'da değil, ayrı bir Linux ortamında koşuldu.
