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

Kaynak: `sonuclar/mlp_ag2.csv`, `mlp_ag2_tur2.csv`; ayrıntı `veri/islenmis/kontrol_mlp_ag2*.md`.

116 gerçek deney, yayın bazlı GroupKFold, tohumlar 42–46 (formüllerde rastgelelik yok, ± yazılmadı). Hedef ln(qu), metrikler kPa cinsinden qu üzerinde.

### Tur 1: ham girdiler (φ, γ, B, D, L/B)

| Alt küme | n | Model | MdAPE % | RMSE | R² | MAE |
|---|---|---|---|---|---|---|
| tümü | 116 | Terzaghi | 16,39 | 247,2 | 0,776 | 111,7 |
| tümü | 116 | Meyerhof | 23,83 | 221,6 | 0,820 | 117,3 |
| tümü | 116 | Vesić | 22,25 | 232,9 | 0,801 | 120,7 |
| tümü | 116 | Ridge | 25,19 | 416,4 | 0,364 | 179,7 |
| tümü | 116 | RF | 24,25 ± 1,33 | 330,0 ± 9,7 | 0,600 ± 0,024 | 146,6 ± 3,4 |
| tümü | 116 | GB | 26,59 ± 0,87 | 292,4 ± 2,7 | 0,686 ± 0,006 | 148,8 ± 1,4 |
| tümü | 116 | **MLP** (kat başına mimari seçimi) | 34,17 ± 1,91 | 296,2 ± 23,4 | 0,676 ± 0,051 | 162,6 ± 11,6 |
| tümü | 116 | MLP, sabit tanh 8-8 | 34,20 ± 1,70 | 331,3 ± 62,3 | 0,586 ± 0,163 | 170,4 ± 22,4 |
| B ≤ 0,3 | 64 | Terzaghi | 14,16 | 41,4 | 0,805 | 28,7 |
| B ≤ 0,3 | 64 | Meyerhof | 28,42 | 103,5 | −0,221 | 67,0 |
| B ≤ 0,3 | 64 | Vesić | 24,36 | 67,7 | 0,477 | 48,1 |
| B ≤ 0,3 | 64 | Ridge | 25,97 | 70,4 | 0,436 | 54,7 |
| B ≤ 0,3 | 64 | RF | 27,90 ± 1,56 | 71,9 ± 5,3 | 0,409 ± 0,087 | 57,5 ± 3,2 |
| B ≤ 0,3 | 64 | GB | 27,69 ± 1,40 | 66,9 ± 3,3 | 0,489 ± 0,052 | 53,5 ± 2,1 |
| B ≤ 0,3 | 64 | **MLP** (kat başına mimari seçimi) | 34,64 ± 4,02 | 78,2 ± 13,9 | 0,285 ± 0,259 | 65,1 ± 11,6 |
| B ≤ 0,3 | 64 | MLP, sabit tanh 8-8 | 34,64 ± 4,02 | 78,2 ± 13,9 | 0,285 ± 0,259 | 65,1 ± 11,6 |
| B > 0,3 | 52 | Terzaghi | 18,44 | 366,4 | 0,678 | 213,7 |
| B > 0,3 | 52 | Meyerhof | 22,88 | 310,5 | 0,769 | 179,1 |
| B > 0,3 | 52 | Vesić | 21,66 | 339,6 | 0,723 | 210,1 |
| B > 0,3 | 52 | Ridge | 23,07 | 617,1 | 0,086 | 333,6 |
| B > 0,3 | 52 | RF | 15,32 ± 1,76 | 486,3 ± 14,9 | 0,432 ± 0,035 | 256,2 ± 4,6 |
| B > 0,3 | 52 | GB | 23,99 ± 2,25 | 430,3 ± 4,0 | 0,555 ± 0,008 | 266,1 ± 1,5 |
| B > 0,3 | 52 | **MLP** (kat başına mimari seçimi) | 33,28 ± 4,93 | 433,6 ± 36,5 | 0,546 ± 0,076 | 282,7 ± 28,9 |
| B > 0,3 | 52 | MLP, sabit tanh 8-8 | 32,53 ± 7,31 | 486,7 ± 94,5 | 0,414 ± 0,239 | 300,1 ± 54,2 |

### Tur 2: dönüşümlü girdiler (φ, γ, ln B, D/B, L/B)

Ham girdili baseline'lar Tur 1 ile aynı olduğu için tekrar yazılmadı; Terzaghi referans olarak duruyor.

| Alt küme | n | Model | MdAPE % | RMSE | R² | MAE |
|---|---|---|---|---|---|---|
| tümü | 116 | Terzaghi | 16,39 | 247,2 | 0,776 | 111,7 |
| tümü | 116 | Ridge (dönüşümlü girdi) | 33,86 | 358,3 | 0,529 | 200,2 |
| tümü | 116 | RF (dönüşümlü girdi) | 64,60 ± 1,34 | 920,8 ± 11,0 | −2,112 ± 0,074 | 690,8 ± 8,5 |
| tümü | 116 | GB (dönüşümlü girdi) | 63,70 ± 0,17 | 705,2 ± 7,9 | −0,825 ± 0,041 | 529,6 ± 7,1 |
| tümü | 116 | **MLP** (dönüşümlü girdi, kat başına mimari seçimi) | 40,70 ± 16,94 | 370,5 ± 65,3 | 0,484 ± 0,175 | 210,4 ± 52,8 |
| tümü | 116 | MLP, sabit tanh 8-8 (dönüşümlü girdi) | 40,92 ± 14,01 | 399,1 ± 72,9 | 0,400 ± 0,220 | 225,2 ± 45,8 |
| B ≤ 0,3 | 64 | Terzaghi | 14,16 | 41,4 | 0,805 | 28,7 |
| B ≤ 0,3 | 64 | Ridge (dönüşümlü girdi) | 37,67 | 193,4 | −3,260 | 118,4 |
| B ≤ 0,3 | 64 | RF (dönüşümlü girdi) | 601,66 ± 10,46 | 1134,3 ± 14,3 | −145,523 ± 3,669 | 1013,4 ± 12,5 |
| B ≤ 0,3 | 64 | GB (dönüşümlü girdi) | 408,74 ± 2,78 | 812,2 ± 12,8 | −74,127 ± 2,352 | 720,1 ± 12,4 |
| B ≤ 0,3 | 64 | **MLP** (dönüşümlü girdi, kat başına mimari seçimi) | 61,52 ± 48,44 | 200,3 ± 120,1 | −4,881 ± 6,203 | 137,9 ± 84,0 |
| B ≤ 0,3 | 64 | MLP, sabit tanh 8-8 (dönüşümlü girdi) | 64,84 ± 46,73 | 202,6 ± 117,7 | −4,937 ± 6,110 | 138,7 ± 81,7 |
| B > 0,3 | 52 | Terzaghi | 18,44 | 366,4 | 0,678 | 213,7 |
| B > 0,3 | 52 | Ridge (dönüşümlü girdi) | 29,62 | 490,2 | 0,423 | 300,9 |
| B > 0,3 | 52 | RF (dönüşümlü girdi) | 23,26 ± 1,10 | 554,8 ± 11,7 | 0,261 ± 0,031 | 293,7 ± 6,8 |
| B > 0,3 | 52 | GB (dönüşümlü girdi) | 23,99 ± 2,05 | 545,3 ± 1,7 | 0,286 ± 0,004 | 295,2 ± 5,1 |
| B > 0,3 | 52 | **MLP** (dönüşümlü girdi, kat başına mimari seçimi) | 31,06 ± 7,62 | 492,6 ± 97,8 | 0,399 ± 0,247 | 299,6 ± 61,1 |
| B > 0,3 | 52 | MLP, sabit tanh 8-8 (dönüşümlü girdi) | 33,85 ± 5,53 | 537,5 ± 121,0 | 0,278 ± 0,343 | 331,6 ± 61,3 |

### Yorum

- Tüm veride en düşük MdAPE Terzaghi'de (16,39); R² (0,820) ve RMSE'de (221,6) en iyisi Meyerhof.
- MLP (MdAPE 34,17 ± 1,91; R² 0,676) üç formülün de gerisinde.
- En iyi makine öğrenmesi baseline'ına göre: MdAPE'de RF (24,25) MLP'den yaklaşık 10 puan iyi, bu fark tohum standart sapmasının (1,91) çok üstünde. R²'de GB 0,686, MLP 0,676 ve RMSE'de GB 292,4, MLP 296,2; fark küçük. MLP baseline'ı ölçülür biçimde geçmediği için "anlamlı" denemez.
- Küçük ölçek (B ≤ 0,3, 64 satır) R²: MLP 0,285, Ridge 0,436, RF 0,409, GB 0,489, Terzaghi 0,805. Büyük ölçek (B > 0,3, 52 satır): MLP MdAPE 33,28, R² 0,546; RF'nin MdAPE'si (15,32) Terzaghi'nin (18,44) altında ama R²'si 0,432.
- Kat başına mimari seçimi ile sabit tanh 8-8, tüm veride MdAPE'de neredeyse aynı (34,17 / 34,20); R² (0,676 / 0,586) ve RMSE'de (296,2 / 331,3) seçimli MLP'nin ortalaması daha iyi, ama sabit mimarinin tohum oynaklığı yüksek (R² std 0,163).
- Dönüşümlü girdi tüm veride MdAPE'yi dört modelde de kötüleştirdi: Ridge 25,19 → 33,86, RF 24,25 → 64,60, GB 26,59 → 63,70, MLP 34,17 → 40,70. B > 0,3'te MLP'nin MdAPE'si 33,28 → 31,06 oldu, fark tohum standart sapmasının içinde. Tüm veride yalnız Ridge'in R²'si iyileşti (0,364 → 0,529). MLP'nin tohum standart sapması 16,9'a çıktı (Tur 1'de 1,9). B ≤ 0,3 alt kümesinde RF ve GB'nin MdAPE'si %601,7 ve %408,7'ye çıktı; nedeni bu özette incelenmedi.

### Ek karşılaştırmalar (Kişi 3)

- **Test φ'sine ±1,5° gürültü** (`mlp_ag2_phi_gurultu*.csv`, Tur 1, tümü, MdAPE %): Terzaghi 16,39 → 23,95, MLP 34,17 → 39,24, Ridge 25,19 → 30,67, RF 24,25 → 31,04. Modeller temiz φ ile eğitildi, gürültü yalnız test satırlarında. Hiçbir model Terzaghi'yi geçmedi.
- **Gerçek ve gerçek + sentetik** (`mlp_ag2_sentetik*.csv`) ve **doğrudan ve formül + artık** (`mlp_ag2_artik*.csv`): sonuçlar ve yorum ilgili kontrol notlarında (`kontrol_mlp_ag2_sentetik*.md`, `kontrol_mlp_ag2_artik*.md`).
- **Uçtan uca zincir, SPT → φ → qu** (`zincir_*.csv`, `zincir.png`, `kontrol_zincir.md`): doğruluk ölçülmedi, ölçülmüş qu yok. 32 Taipei satırının 24'ü Ağ 2'nin eğitim aralığı dışında. Aralık içindeki 8 satırda zincir Terzaghi'den ortanca %36,1 ayrılıyor.
- **Öğrenme eğrisi tanısı** (iki ağ, aynı kurallar): `sonuclar/mlp_tani.csv`, `veri/islenmis/kontrol_mlp_tani.md`.

### Sınırlılıklar

- 116 satır, katlar dengesiz; alt küme sonuçları (64 / 52 satır) oynaktır. Tohum standart sapması yalnız model rastgeleliğini gösterir, veri belirsizliğini değil.
- Test katları eğitimde görülmeyen yayınlardır; sonuç yeni bir çalışmaya genellemeyi ölçer. Yalnız kumlu zemin ve deneylerin aralığı (B yaklaşık 0,03–3,0 m, D en çok 0,89 m) için geçerlidir.
- Ortam bilgisi (Python ve kütüphane sürümleri) ilgili kontrol notlarında yazılıdır.
