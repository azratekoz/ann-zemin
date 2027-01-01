# Faz 4 Kişi 3: Ağ 2, gerçek + sentetik eğitim

Betik: `kod/baseline_sentetik.py`. Çıktı: `sonuclar/baseline_ag2_sentetik.csv`.
Karşılaştırma: `sonuclar/baseline_ag2.csv` (Kişi 1, yalnız gerçek).

## Yöntem
- Modeller: Ridge ve Random Forest (scikit-learn varsayılanları, ayar yok), hedef ln(qu).
- Girdiler: phi_deg, gama_kNm3, B_m, D_m, L_B. Tohumlar `degerlendirme.TOHUMLAR` (5 tohum).
- Katlar: 116 deneyin yayın bazlı katları. Değerlendirme yalnız 116 gerçek satırda.
- Eğitime eklenen satırlar: `sentetik_temel.csv` içinde iri_ince = iri ve phi_aralik_disi = 0. Sayı: **13**.
- Sentetik satırlar her turda eğitime eklendi (kat atlanmadı). Gerekçe: sentetik satırların `fold` değeri Taipei saha katı, 116 deneyin katı yayın katı; numaralar aynı şeyi göstermez. Sentetik satırlar Taipei'den türediği için 116 deneyle ortak satır yok, sızıntı yok.
- Ölçekleyici her turda yalnız eğitim satırlarından (gerçek + eklenen) öğrenildi.

## Sonuç (MdAPE %, R²)
| model | alt küme | yalnız gerçek MdAPE | gerçek+sentetik MdAPE | yalnız gerçek R² | gerçek+sentetik R² |
|---|---|---|---|---|---|
| ridge | tümü | 25,19 | 38,68 | 0,364 | -1,068 |
| ridge | B<=0,3 | 25,97 | 68,74 | 0,436 | -1,231 |
| ridge | B>0,3 | 23,07 | 33,40 | 0,086 | -1,959 |
| random_forest | tümü | 24,25 | 33,56 | 0,600 | 0,244 |
| random_forest | B<=0,3 | 27,90 | 77,86 | 0,409 | -16,930 |
| random_forest | B>0,3 | 15,32 | 15,79 | 0,432 | 0,362 |

Sentetik satır eklemek iki modelde de sonucu iyileştirmedi, tüm alt kümelerde kötüleştirdi. En büyük kayıp B<=0,3 alt kümesinde. B>0,3 alt kümesinde Random Forest'ta fark küçük (15,32 → 15,79).

## Tanı
Sentetik etiketlerin Terzaghi ile tutarlılığı (ln(qu / Terzaghi)):
| grup | n | ortalama | std |
|---|---|---|---|
| sentetik (kullanılan 13) | 13 | -0,155 | 0,383 |
| gerçek B>0,3 | 52 | 0,087 | 0,344 |
| gerçek B<=0,3 | 64 | 0,032 | 0,201 |
Yayılım kalibre edilen gürültüyle (s = 0,348) uyumlu. Ortalamadaki yaklaşık 0,24'lük fark 13 satırla gürültüden ayırt edilemiyor.

## Sınırlamalar
- Yalnız 13 sentetik satır kullanılabildi: 32 iri satırın 19'u phi_aralik_disi = 1 olduğu için hariç.
- Kullanılan 13 satırın hepsi arazi ölçeğinde (B 0,74-2,60 m); küçük ölçekli deneyleri (B<=0,3, 64 satır) temsil eden sentetik satır yok.
- İnce (cu) satırlar kullanılamadı: Ağ 2 girdisi phi_deg ve bu satırlarda boş.
- Kötüleşmenin nedeni bu deneyle doğrulanmadı; yalnız gözlem olarak raporlanır. Sonuç tek veri bölünmesi ve 13 satıra dayanır.
- Hiperparametre ayarı yapılmadı.

## İnce zemin satırları için Ağ 2 girdi tasarımı (öneri, ekip karar verir)
Durum: Ağ 2 girdisi phi_deg; ince satırlarda phi yok, cu_kpa var. 116 gerçek deneyin hepsi kumlu ve Tablo B'de cu sütunu yok: gerçek ince zemin qu verisi yok.

**Seçenek A, ortak girdi sütunları (phi_deg, cu_kpa; kumda cu = 0, kilde phi = 0), tek model.** Gerçek 116 satırda cu hep 0 olacağı için cu'nun etkisi gerçek veriden öğrenilemez; ince zemin bilgisi yalnız 78 sentetik satırdan gelir. Ana modelin "yalnız 116 gerçek deneyle eğitilir" kararıyla (Karar 1) çelişir ve gerçek-sentetik karışımını ana modele sokar. Bu deneyde 13 sentetik satır bile sonucu kötüleştirdi.

**Seçenek B, ayrı ince zemin modeli.** Girdiler cu_kpa, gama_kNm3, B_m, D_m, L_B; hedef ln(qu); eğitim yalnız sentetik ince satırlar (78), katlar sentetik satırın fold sütunu (Taipei saha katı). Ana model değişmez. Karşılaştırma ölçütü qu_terzaghi_ince formülüdür. Sonuç raporda "yalnız sentetik" grup olarak ayrı raporlanır.

**Öneri: Seçenek B.** Ana modelin gerçek veriyle eğitilip değerlendirilmesini korur ve ince grubun zayıf etiketli olduğu raporda açık kalır.

Sınırlama (B için): ince satırların qu etiketi formülden geldiği için model formülün davranışını öğrenir; gerçek ince zemin taşıma gücünü doğrulayan veri yoktur. Karar Faz 5 başında verilir.

## Ortam
Sonuçlar yerel bilgisayarda (Colab kullanılmadı) üretildi.
- Python 3.13.9
- numpy 2.5.5
- pandas 3.1.1
- scikit-learn 1.9.1
- Platform: macOS 27.2.1, arm64 (Apple silicon)
- Tohumlar: `degerlendirme.TOHUMLAR`; çalıştırma: `python kod/baseline_sentetik.py`, `python kod/grafik_baseline_ag2.py`
