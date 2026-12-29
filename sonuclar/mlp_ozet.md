# MLP özeti (Faz 5)

Metrikler: MdAPE (%), RMSE, R², MAE; 5 tohumun (42–46) ortalaması ± standart sapması. Kat dışı tahminler birleştirilerek hesaplandı.

## Ağ 1: φ ve cu (Taipei)

Kaynak: `sonuclar/mlp_ag1.csv`, `mlp_ag1_kiyas.csv`, `mlp_ag1_kat.csv`; ayrıntı `veri/islenmis/kontrol_mlp_ag1.md`.

**Etiketler ölçüm değildir.** φ ve cu, SPT'den korelasyonla hesaplanıp gürültü eklenerek üretildi. Skorlar gerçek φ/cu tahmin başarısını değil, formülün ne kadar geri öğrenildiğini gösterir.

Ayarlar dış testten önce, yalnız iç doğrulamayla kilitlendi: bir gizli katman, 8 nöron, tanh, Xavier; Adam, η = 0,01, batch 16.

- **MLP (ana sonuç):** L2 1e-2, 500 epoch, dış eğitimin tamamı.
- **MLP, erken durdurma (ikincil):** sabır 50, dış eğitimin yaklaşık %80'i.

### A seti (ham ölçümler), dış test

RMSE ve MAE birimi φ için derece, cu için kPa. Formül satırı gürültüsüz korelasyondur.

| Görev | Model | MdAPE % | RMSE | R² | MAE |
|---|---|---|---|---|---|
| phi_tumu | Formül | 3,06 | 1,57 | 0,916 | 1,23 |
| phi_tumu | Ridge | 3,91 ± 0,00 | 2,89 ± 0,00 | 0,716 ± 0,000 | 1,98 ± 0,00 |
| phi_tumu | RF | 4,24 ± 0,20 | 2,86 ± 0,05 | 0,720 ± 0,009 | 1,95 ± 0,03 |
| phi_tumu | GB | 4,69 ± 0,04 | 2,37 ± 0,05 | 0,808 ± 0,008 | 1,83 ± 0,02 |
| phi_tumu | **MLP** | 3,73 ± 0,09 | 2,06 ± 0,03 | 0,855 ± 0,005 | 1,57 ± 0,03 |
| phi_tumu | MLP, erken durdurma | 4,39 ± 0,33 | 2,62 ± 0,36 | 0,762 ± 0,065 | 1,96 ± 0,17 |
| phi_aralik_ici | Formül | 2,89 | 1,61 | 0,635 | 1,27 |
| phi_aralik_ici | Ridge | 3,80 ± 0,00 | 2,17 ± 0,00 | 0,337 ± 0,000 | 1,63 ± 0,00 |
| phi_aralik_ici | RF | 3,95 ± 0,22 | 1,90 ± 0,02 | 0,489 ± 0,010 | 1,54 ± 0,03 |
| phi_aralik_ici | GB | 4,12 ± 0,18 | 1,93 ± 0,02 | 0,477 ± 0,009 | 1,58 ± 0,01 |
| phi_aralik_ici | **MLP** | 3,37 ± 0,12 | 1,92 ± 0,04 | 0,481 ± 0,023 | 1,51 ± 0,03 |
| phi_aralik_ici | MLP, erken durdurma | 3,50 ± 0,14 | 1,91 ± 0,12 | 0,483 ± 0,067 | 1,50 ± 0,08 |
| cu | Formül | 9,05 | 5,18 | 0,954 | 3,18 |
| cu | Ridge | 25,15 ± 0,00 | 36,13 ± 0,00 | −1,212 ± 0,000 | 11,00 ± 0,00 |
| cu | RF | 13,63 ± 0,29 | 7,67 ± 0,06 | 0,900 ± 0,002 | 4,58 ± 0,03 |
| cu | GB | 12,66 ± 0,00 | 7,82 ± 0,01 | 0,896 ± 0,000 | 4,58 ± 0,01 |
| cu | **MLP** | 13,22 ± 0,19 | 7,07 ± 0,15 | 0,915 ± 0,004 | 4,50 ± 0,05 |
| cu | MLP, erken durdurma | 13,69 ± 0,63 | 7,71 ± 0,51 | 0,899 ± 0,013 | 4,73 ± 0,30 |

### B seti (formülün kendi girdileri): üst sınır referansı

| Görev | Model | MdAPE % | RMSE | R² | MAE |
|---|---|---|---|---|---|
| phi_tumu | Formül | 3,06 | 1,57 | 0,916 | 1,23 |
| phi_tumu | Ridge | 4,05 ± 0,00 | 2,28 ± 0,00 | 0,823 ± 0,000 | 1,74 ± 0,00 |
| phi_tumu | RF | 3,89 ± 0,08 | 1,97 ± 0,02 | 0,868 ± 0,003 | 1,56 ± 0,02 |
| phi_tumu | GB | 3,50 ± 0,00 | 1,91 ± 0,00 | 0,876 ± 0,000 | 1,49 ± 0,00 |
| phi_tumu | **MLP** | 3,08 ± 0,05 | 1,69 ± 0,02 | 0,902 ± 0,002 | 1,31 ± 0,01 |
| phi_tumu | MLP, erken durdurma | 3,19 ± 0,07 | 1,88 ± 0,15 | 0,879 ± 0,019 | 1,38 ± 0,06 |
| phi_aralik_ici | Formül | 2,89 | 1,61 | 0,635 | 1,27 |
| phi_aralik_ici | Ridge | 3,19 ± 0,00 | 1,59 ± 0,00 | 0,643 ± 0,000 | 1,29 ± 0,00 |
| phi_aralik_ici | RF | 3,13 ± 0,13 | 1,60 ± 0,02 | 0,637 ± 0,007 | 1,31 ± 0,02 |
| phi_aralik_ici | GB | 3,25 ± 0,00 | 1,72 ± 0,00 | 0,580 ± 0,000 | 1,38 ± 0,00 |
| phi_aralik_ici | **MLP** | 2,68 ± 0,09 | 1,45 ± 0,01 | 0,702 ± 0,004 | 1,16 ± 0,01 |
| phi_aralik_ici | MLP, erken durdurma | 2,70 ± 0,20 | 1,44 ± 0,02 | 0,705 ± 0,007 | 1,14 ± 0,01 |
| cu | Formül | 9,05 | 5,18 | 0,954 | 3,18 |
| cu | Ridge | 23,04 ± 0,00 | 30,08 ± 0,00 | −0,533 ± 0,000 | 10,74 ± 0,00 |
| cu | RF | 11,42 ± 0,15 | 6,17 ± 0,03 | 0,935 ± 0,001 | 3,87 ± 0,02 |
| cu | GB | 10,38 ± 0,01 | 5,90 ± 0,01 | 0,941 ± 0,000 | 3,63 ± 0,01 |
| cu | **MLP** | 10,64 ± 0,38 | 5,66 ± 0,23 | 0,946 ± 0,004 | 3,55 ± 0,10 |
| cu | MLP, erken durdurma | 9,55 ± 0,20 | 5,47 ± 0,19 | 0,949 ± 0,004 | 3,35 ± 0,06 |

### En iyi baseline ile kıyas (A seti, RMSE)

"Tohum std" farkın tohumlar arası sapmasıdır. "%95 aralık" sahalar yeniden örneklenerek bulundu (`kod/saha_bootstrap_ag1.py`); dış test görüldükten sonra eklendi, keşif amaçlıdır.

| Görev | Baseline | Fark (MLP − baseline) | Tohum std | %95 aralık (saha) | MLP'nin iyi olduğu saha |
|---|---|---|---|---|---|
| phi_tumu | GB | −0,309° | 0,080 | −0,68 … −0,06 | 11/13 |
| phi_aralik_ici | RF | +0,016° | 0,045 | −0,26 … +0,33 | 6/11 |
| cu | RF | −0,602 kPa | 0,164 | −1,15 … +0,04 | 10/13 |

### Yorum

- **phi_tumu:** MLP bütün metriklerde en iyi baseline'dan iyi, 5 katın 5'inde de RMSE'si daha düşük. Fark tohum sapmasını aşıyor ve saha aralığı sıfırı içermiyor.
- **cu:** MLP'nin RMSE'si 5 katın 4'ünde daha düşük ve fark tohum sapmasını aşıyor. Kanıt φ'dekinden zayıf: saha aralığı sıfıra değiyor ve MdAPE'de GB (12,66) MLP'den (13,22) iyi.
- **phi_aralik_ici:** RMSE'de üstünlük yok. Ayarlar bu görev için aranmadı; öğrenme eğrisi de aşırı öğrenme gösteriyor (iç doğrulama medyanı 0,163'ten 0,196'ya çıkıyor).
- **Erken durdurma tek başına baseline'ı geçemedi** (A seti) ve tohumlar arasında çok daha oynak (phi_tumu RMSE std 0,36'ya karşı 0,03). Eğitim verisinin beşte birini doğrulamaya ayırması ve durma anını 1–5 sahaya bakarak seçmesi olası nedenlerdir; ayrı sınanmadı.
- **Formül hâlâ daha iyi.** A setinde MLP hiçbir görevde Formül'ün RMSE'sine ulaşmadı. Korelasyon biliniyorsa ağa gerek yoktur; ağ, ham ölçümlerden bu ilişkiye ne kadar yaklaşılabildiğini gösterir.
- **phi_aralik_ici B'de MLP'nin Formül'ü geçmesi başarı sayılmaz.** Satırlar gürültülü etikete göre seçildiği için Formül bu alt kümede kesin bir tavan değildir.

### Öğrenme eğrisi (MLP, A seti, iç doğrulama, medyan)

| Görev | Eğitim, son | Doğrulama, son | Gözlem |
|---|---|---|---|
| phi_tumu | 0,051 | 0,089 | İki eğri de yataylaşıyor; aradaki açık kalıcı, bozulma yok |
| phi_aralik_ici | 0,112 | 0,196 | Doğrulama yaklaşık 90. epoch'tan sonra yükseliyor: aşırı öğrenme |
| cu | 0,032 | 0,036 | Eğriler yakın ve yatay: iyi uyum |

Bu gözlemler medyan eğriden, elle yazıldı. Ağ 2'deki kurallı tanı (`kontrol_mlp_ag2_tani.md`) Ağ 1'e henüz uygulanmadı.

### Sınırlılıklar

- Baseline'larda hiperparametre ayarı yapılmadı, MLP'de yapıldı; karşılaştırma bu yönden MLP'nin lehinedir. En iyi baseline'ın dış teste göre seçilmesi ise MLP'nin aleyhinedir.
- Ayar seçimi tam iç içe (nested) değildir: bir katın test satırları diğer katların eğitiminde yer aldı.
- 13 saha, tek bir 5 katlı bölme. Sonuç Taipei dışına genellenmez.

Ortam: Colab, Python 3.13.18, numpy 2.5.5, pandas 3.1.1, scikit-learn 1.9.1.

## Ağ 2: qu

Ceren'in sonuçlarından doldurulacak: `sonuclar/mlp_ag2.csv`, `mlp_ag2_tur2.csv`.
