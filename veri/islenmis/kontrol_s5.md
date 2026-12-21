# kontrol_s5.md

Çıktı: `veri/islenmis/asama1_hazir.csv`  |  Hazırlayan: Ceren (Faz 3, Kişi 1 rolü)  |  Üreten betik: `kod/s5_hazirlik.py`  |  Girdi: `veri/islenmis/asama1_taipei.csv`

## Ne yapıldı
S5: Taipei'nin eksik enerji oranı ve γ hücrelerinin doldurulması, ardından N60, etkin düşey gerilme (σ'v) ve N1,70. Orijinal 21 sütun metin olarak birebir korundu, sonuna 5 sütun eklendi: `enerji_orani_kullanilan`, `gama_kullanilan`, `n60`, `sigma_v_kpa`, `n1_70`. Satır sayısı ve sırası aynı (580). `dogrula.py --tablo A_HAZIR`: GEÇTİ (0 hata, 0 uyarı).

## Yöntem
| Sütun | Kural |
|---|---|
| `enerji_orani_kullanilan` | Ölçülmüşse kendisi; değilse aynı sahanın ölçülmüş satırlarının medyanı |
| `gama_kullanilan` | (1) ölçülmüşse kendisi, (2) değilse aynı USCS kodunun ölçülmüş medyanı, (3) USCS de boşsa aynı sahanın ölçülmüş medyanı |
| `n60` | `min(spt_n, 50) · enerji_orani_kullanilan / 60` |
| `sigma_v_kpa` | Her sondajda numuneler derinliğe göre sıralanır. Yüzeyden ilk numuneye kadar ilk numunenin γ'sı, sonraki her katman için üstteki numunenin γ'sı kullanılır, gerilme katman katman toplanır. Yeraltı suyunun altında 9,81 · (z − `yasu_derinligi_m`) çıkarılır. z = `derinlik_m` |
| `n1_70` | `CN · min(spt_n, 50) · enerji_orani_kullanilan / 70`, `CN = min(√(98 / sigma_v_kpa), 1,7)` |

- Medyanlar yalnızca ölçülmüş değerlerden hesaplanır (doldurulan hücre medyana girmez).
- Orijinal sütunlar değişmez. Doldurulan hücreler `e_eksik` (270) ve `gama_eksik` (6) bayraklarıyla birebir örtüşür.
- PI doldurulmadı. Boş `pi` (10) ve `uscs` (10) aynı satırlardır.
- N ≤ 50 ve N60 kararları `kontrol_taipei.md` "Faz 3 kararları (S5)" bölümünde.
- `spt_n` boş satır sayısı `asama1_taipei.csv`'de 0'dır (yol haritasındaki "1" eski `taipei_spt.csv` içindi): KL0001 1,05 m satırı Faz 2 dönüşümünde `darbe_2 + darbe_3 = 25` olarak doldurulmuştu.

## Doldurulan hücreler
- **Enerji oranı: 270 hücre** (saha medyanı). Sahaya göre: BL 23, CM 20, DH 12, DJ 26, GS 31, HJ 13, KL 24, MS 25, MT 19, NH 20, SZ 28, TD 16, YP 13. Saha medyanları (ölçülmüş): BL 72, CM 67, DH 72, DJ 58, GS 68, HJ 73, KL 68, MS 63,5, MT 66, NH 67, SZ 72, TD 70, YP 68. Hiçbir saha tamamen boş değil.
- **γ: 6 hücre**, hepsi USCS'i de boş satırlar. Hepsi kural 3 (saha medyanı) ile dolduruldu; kural 2 (USCS medyanı) hiç çalışmadı.

| id | Saha | γ (kN/m³) |
|---|---|---|
| TPE_DH_DH0001_2 | DH | 18,8352 |
| TPE_DH_DH0001_3 | DH | 18,8352 |
| TPE_GS_GS0003_4 | GS | 18,9333 |
| TPE_KL_KL0002_1 | KL | 18,6390 |
| TPE_NH_NH0001_19 | NH | 18,8352 |
| TPE_YP_YP0002_2 | YP | 18,8352 |

- **Kalan boş (yeni sütunlar): 0.** Orijinal sütunlarda kalan boş: `pi` 10, `uscs` 10.

## Yol haritasından sapmalar (ekip onayı)
1. **γ için saha medyanı yedeği (kural 3).** Yol haritası yalnızca "USCS grubu medyanı" diyor. Boş 6 satırın hepsinde USCS de boş olduğundan bu kural onları dolduramıyor. Bu satırların 5'i sondajın en üstünde (1–4. numune) ve altlarında 10–19 numune var; γ boş kalsaydı bu sondajların alt numuneleri σ'v'siz, dolayısıyla N1,70'siz kalacaktı. Ölçülmüş γ saha medyanlarının 13 sahanın hepsinde 18,64–18,93 aralığında olduğundan hangi yedeğin seçildiği sonucu pratikte değiştirmez. Bu 6 satır USCS boş olduğu için zaten S2–S4 etiketinden çıkıyor; doldurulan γ yalnızca altlarındaki numunelerin σ'v hesabına giriyor.
2. **N1 için referans gerilme 98 kPa** (yol haritası önerisi 100 kPa idi). Hatanaka ve Uchida (1996), ölçülen N değerini 98 kPa (1 kgf/cm²) etkin düşey gerilmeye Liao ve Whitman (1986) denklemiyle normalize eder ve φ = √(20·N1) + 20 bağıntısını N1 için kurar (kaynakta N1 aralığı 3,5–30). Fark yaklaşık %1 (en büyük mutlak fark 0,76 N birimi). `veri_sozlugu.md` n1_70 satırı bu doğrultuda güncellendi.
   - **Doğrulama sınırı:** Yalnızca makalenin özetine ulaşılabildi, tamamı okunamadı. CN tavanı 1,7 ve ER/70 düzeltmesi özette yok. Tavan NCEER/Youd vd. (2001) uygulamasıdır; ER/70 yol haritası önerisidir (Taipei'de ölçülmüş enerji oranı medyanları 58–73, yani 70'e yakın). Bunlar kaynaktan teyit edilmiş değildir.

## Sayılar
| Sütun | Min | Medyan | Maks | Boş |
|---|---|---|---|---|
| `n60` | 0,00 | 4,82 | 64,17 | 0 |
| `sigma_v_kpa` | 11,23 | 151,49 | 322,79 | 0 |
| `n1_70` (580 satır) | 0,00 | 3,50 | 82,57 | 0 |
| `n1_70` (iri, 153 satır) | 0,93 | 8,64 | 82,57 | 0 |

- CN tavanına (1,7) takılan satır: 31 (σ'v ≤ 33,9 kPa, sığ numuneler).
- Her sondajda σ'v derinlikle artıyor; hiçbir σ'v ≤ 0 değil.
- İri 153 satırdan N1,70 kaynağın aralığında (3,5–30) olan 136, altında 12, üstünde 5. Üstteki 5 satırda Hatanaka-Uchida φ'si yaklaşık 44,5°'yi aşar; bunlar φ kırpılmadan `phi_aralik_disi = 1` ile işaretlenecek (Kişi 3).
- `spt_n` ≥ 50 olan 7 satırda N, `min(N, 50)` ile hesaplanır (ayrıntı `kontrol_taipei.md`).

## Elle hesap (3 numune)
Hesap betikten bağımsız, satır satır yapıldı. CSV değerleriyle farklar yalnızca 6 ondalığa yuvarlamadan gelir (en çok 3,3e-7).

**1) TPE_KL_KL0001_1** (z = 1,05 m, N = 25, enerji oranı boş → saha medyanı 68, su 2,9 m; kapsanan kurallar: ilk katman, enerji doldurma, CN tavanı)
- σ'v = 16,1865 · 1,05 = 16,9958 kPa (su altında değil)
- n60 = 25 · 68 / 60 = 28,3333
- CN ham = √(98 / 16,9958) = 2,4013 → tavan 1,7; n1_70 = 1,7 · 25 · 68 / 70 = 41,2857
- CSV: n60 = 28,333333, σ'v = 16,995825, n1_70 = 41,285714
- Not: N = 25 bu satırda Faz 2'de `darbe_2 + darbe_3` ile dolduruldu.

**2) TPE_DH_DH0001_4** (z = 5,55 m, N = 2, enerji oranı boş → saha medyanı 72, su 5,5 m; kapsanan kurallar: doldurulmuş γ'nın σ'v'ye girmesi, su altına yeni geçiş)
- Katmanlar: 16,1865 · 1,05 = 16,9958; 16,1865 · 1,50 = 24,2797; **18,8352** · 1,50 = 28,2528 (üstteki numune 2, γ doldurulmuş); **18,8352** · 1,50 = 28,2528 (üstteki numune 3, γ doldurulmuş). Toplam 97,7812
- Su basıncı = 9,81 · (5,55 − 5,5) = 0,4905; σ'v = 97,7812 − 0,4905 = 97,2907 kPa
- n60 = 2 · 72 / 60 = 2,4000
- CN = √(98 / 97,2907) = 1,0036; n1_70 = 1,0036 · 2 · 72 / 70 = 2,0646
- CSV: n60 = 2,4, σ'v = 97,290675, n1_70 = 2,064628

**3) TPE_BL_BL0001_7** (z = 10,05 m, N = 10, enerji oranı ölçülmüş 72, su 3,3 m, SM, iri; kapsanan kurallar: ölçülmüş enerji oranı, 7 katmanlı toplama, su altı)
- Katmanlar: 16,9958 + 24,2797 + 25,4569 + 26,4870 + 24,5740 + 30,1658 + 27,8114 = 175,7707
- Su basıncı = 9,81 · (10,05 − 3,3) = 66,2175; σ'v = 109,5532 kPa
- n60 = 10 · 72 / 60 = 12,0000
- CN = √(98 / 109,5532) = 0,9458; n1_70 = 0,9458 · 10 · 72 / 70 = 9,7283
- CSV: n60 = 12,0, σ'v = 109,553175, n1_70 = 9,728256

## Tekrarlanabilirlik
- Betik iki kez çalıştırıldı, `asama1_hazir.csv` bayt bayt aynı (sha256 `2caaa04e358d4122…`). Pandas 2.3.3 ve 3.1.1 ortamlarında üretilen dosyalar aynı çıktı. Orijinal sütunlar girdiden metin olarak kopyalanır, yeni sütunlar 6 ondalığa yuvarlanıp yazıldığı için ondalık okuma farkı çıktıyı etkilemez.
- Rastgelelik yok (medyan ve formül), tohum gerekmiyor.
- Çalıştırma: `python kod/s5_hazirlik.py` (depo kökünden).

## Sınırlamalar
- σ'v hesabında z = `derinlik_m`, yani SPT aralığının başlangıcı (ortalama aralık yaklaşık 0,45 m). Aralığın ortası alınsaydı σ'v yaklaşık 4 kPa daha yüksek çıkardı. Yol haritası `derinlik_m`'yi söylediği için buna uyuldu.
- Yüzeyden ilk numuneye kadar tüm katman ilk numunenin γ'sıyla hesaplanır (yol haritası kuralı); ilk numune 1,05 m'de olduğundan etkisi küçüktür.
- Yeraltı suyu sondaj başına tek değer (aralık 0,2–6,0 m) ve zamanla değişmediği varsayılır.
- Doldurulan 270 enerji oranı gerçek ölçüm değildir; n60 ve n1_70 bu satırlarda saha medyanına bağlıdır (`e_eksik = 1`).
- Taipei veri setinin indirme tarihi `ATIF.md`'de geçici (Azra'dan teyit bekleniyor).
