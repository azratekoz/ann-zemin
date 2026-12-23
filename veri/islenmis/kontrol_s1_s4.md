# Kontrol notu: S1 ve S4, sentetik temel geometrisi ve qu etiketi (Faz 3)

Betik: `kod/sentetik_temel_uret.py`. Girdi: `veri/islenmis/asama1_etiketli.csv` (580 satır), `sonuclar/formul_hata_116.csv` (gürültü ölçeği).
Çıktı: `veri/islenmis/sentetik_temel.csv` (110 satır, 19 sütun, şema `SENTETIK_TEMEL`).

## Yöntem

- **S1 (geometri):** uygun satırlar `id`'ye göre sıralanır, satır başına tek geometri: B ~ U(0,3; 3,0) m, D ~ U(0; 0,9) m, L/B ~ U(1; 6). 3 ondalığa yuvarlanır, qu yuvarlanmış değerlerle hesaplanır.
- **S4, iri:** `qu_terzaghi(B, D, L_B, γ_eff, φ)`; yeraltı suyu derinliği ≤ D + B ise γ_eff = γ − 9,81, değilse γ.
- **S4, ince:** `qu_terzaghi_ince(cu, B, D, L_B, γ)` = 5,7 · cu · (1 + 0,3/L_B) + γ·D.
- **Gürültü:** ln(qu) = ln(qu_formül) + N(0, s²). Ortalama sapma düzeltmesi yok.
- `gama_kNm3` sütunu `gama_kullanilan` değeridir (γ_eff değil).

## Uygunluk filtresi

| Adım | Kalan satır |
|---|---|
| Girdi | 580 |
| `test_mi = 0` | 580 |
| `iri_ince` dolu (USCS boş 10 satır çıkar) | 570 |
| `derinlik_m` ≤ 6 m | 114 |
| ince satırda `cu_kpa` > 0 (1 satır çıkar) | 113 |
| iri satırda 15 ≤ φ ≤ 50 (3 satır çıkar) | **110** |

Çıkan satırlar: `TPE_GS_GS0001_3` (cu = 0); `TPE_CM_CM0001_1` (φ = 58,52°), `TPE_KL_KL0003_1` (φ = 60,55°), `TPE_YP_YP0001_2` (φ = 57,45°).

## Sayılar

| Fold | İnce | İri | Toplam |
|---|---|---|---|
| 0 | 14 | 7 | 21 |
| 1 | 16 | 7 | 23 |
| 2 | 17 | 4 | 21 |
| 3 | 16 | 8 | 24 |
| 4 | 15 | 6 | 21 |
| **Toplam** | **78** | **32** | **110** |

- `phi_aralik_disi = 1`: **19** iri satır (18'i φ < 32°, 1'i φ > 44,8°).
- Yeraltı suyu düzeltmesi: **7** iri satır. Su derinliği boş satır: 0.
- Gerçek etiket payı: 116 / (116 + 110) = **%51,3**.

## Gürültü ölçeği

s = ln(qu_gerçek / qu_terzaghi) standart sapması (ddof = 1). Betik çalışma anında hesaplar.

| Alt küme | Satır | s | Ortalama |
|---|---|---|---|
| **B > 0,3 m (kullanılan)** | **52** | **0,3476** | 0,087 |
| B ≥ 0,3 m | 53 | 0,347 | 0,082 |
| Tümü | 116 | 0,277 | 0,057 |

Neden B > 0,3 m: S1 yalnız saha ölçeğine yakın geometri üretir; makalenin ve projenin küçük ölçek tanımı B ≤ 0,3 m'dir (`olcek_model = 1`). Küçük ölçekli model deneylerinin saçılımı daha dardır ve sentetik aralığı temsil etmez.

## qu_kPa dağılımı (sağduyu kontrolü)

| Küme | n | min | medyan | maks |
|---|---|---|---|---|
| Sentetik iri | 32 | 73,5 | 414,0 | 31 422,7 |
| Sentetik ince | 78 | 13,1 | 122,3 | 565,0 |
| Gerçek, tümü | 116 | 52,0 | 214,0 | 2 847,0 |
| Gerçek, B > 0,3 m | 52 | 109,0 | 536,0 | 2 847,0 |

**Belirgin uyumsuzluklar:**
- **Bir uç değer:** `SYN_TPE_KL_KL0001_1` = 31 423 kPa, gerçek en büyük değerin yaklaşık 11 katı. φ = 49,44° (1,05 m'de N = 25, N1,70 = 41,3), B = 1,625 m, D = 0,844 m; formül 18 777 kPa, gürültü çarpanı 1,67. 116 deneyde φ en çok 44,8°'dir. Satır `phi_aralik_disi = 1` ile işaretlidir ve silinmedi.
- 2 iri satır gerçek en büyük değerin (2 847 kPa) üstünde (diğeri 3 056 kPa).
- 12 ince satır gerçek en küçük değerin (52 kPa) altında. 116 deney kum deneyidir, ince zeminle doğrudan karşılaştırılamaz.

## Bilinen sınırlamalar

- `qu_terzaghi` şekil ve derinlik faktörsüzdür, ince formülde şekil faktörü vardır (tutarsızlık).
- Ortalama sapma düzeltilmedi; formül 116 deneyin tümünde ortalamada yaklaşık %6 düşük tahmin eder (B > 0,3 m alt kümesinde yaklaşık %9).
- Gürültü ölçeği s kumlu deneylerden gelir; ince zeminde kalibrasyon yoktur.
- φ ve cu zayıf etikettir (bkz. `kontrol_s2_s3.md`).
- S1 aralıkları 116 deneyin gerçek aralığı içindedir; D > 0,9 m olan temeller kapsam dışıdır. Geometri numune derinliğinden bağımsız çekilir.
- S1 aralığı B = 0,3 m'yi içerir, gürültü kalibrasyon alt kümesi (B > 0,3 m, 52 satır) içermez. Pratik etkisi küçüktür.
- Yeraltı suyu düzeltmesi basitleştirilmiştir: su D + B içindeyse γ_eff hem γ·D hem γ·B terimine uygulanır. İnce satırlarda toplam γ kullanılır.
- Sentetik satırlar yalnız Faz 5'teki gerçek + sentetik deneyinin eğitim kısmında kullanılacak; teste ve doğrulamaya girmez.

## Tekrarlanabilirlik

Tohum 42, tek `numpy.random.default_rng` (önce tüm geometriler, sonra gürültü). Betik iki kez çalıştırıldı, `sentetik_temel.csv` MD5'i iki seferde de `6f91fac15850656b6c2719cee1f26fe0`.
`python veri/dogrula.py veri/islenmis/sentetik_temel.csv --tablo SENTETIK_TEMEL --kaynak veri/islenmis/asama1_etiketli.csv`: GEÇTİ (0 hata, 0 uyarı).
