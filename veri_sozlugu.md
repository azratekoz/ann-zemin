# Veri Sözlüğü (TASLAK, Faz 0)

> Durum: taslak. Gerçek veri henüz işlenmedi. Bu dosya Faz 1–2'de veri rolü tarafından güncellenir.
> Kural: Eksik değerler `NaN`. Birimler: m, kPa, kN/m³, derece.

## 1. Kaynaklar

| Kaynak | İçerik | Durum | Kullanım |
|---|---|---|---|
| Taipei SPT/CPT/Vs | 13 saha, 31 sondaj, 580 SPT numunesi. Sütunlar: derinlik, N1/N2/N3, N, yeraltı suyu, birim hacim ağırlık, USCS, kum/silt/kil, PI, enerji oranı. **Taşıma gücü etiketi YOK.** | Elimizde | Eğitim/doğrulama |
| Sığ temel deney tablosu (Sci. Rep. 2025) | 116 satır. B, D, L/B, γ, φ → qu. Sadece kumlu zemin. **SPT YOK.** | Elimizde | Eğitim/doğrulama |
| Ankara 2 sondaj logu | 2 sondaj logu | Elimizde | **SADECE TEST** (`test_mi=1`), eğitime girmez |
| Zenodo 6600964 (Gomes 2022, CC BY 4.0) | 168 kazık yük testi (Brezilya). Qu (NBR 6122 yük testi), kazık boyu L ve çapı D, kazık boyunca ve uçta SPT, zemin tipi (Portekizce). Dq, Mey, Av, Tx sütunları dört yarı ampirik yöntemin tahminidir, modele girdi verilmez (sızıntı). Qu, L, D birimleri kaynakta belirtilmemiş. | İndirildi, `veri/islenmis/zenodo_kazik.csv` (168 satır, 27 sütun) | Kapsam kararına bağlı (karar 6). Kapasite kazığa ait, sığ temel qu'suna karıştırılmaz. Ayrıntı: `kontrol_zenodo.md` |
| Zenodo 11029735 | | Henüz indirilmedi, erişim doğrulandı | Düşük öncelik |
| Kore SPT verisi (국토교통부, data.go.kr 15148686) | 199.999 satır, 591 proje, 16.910 sondaj. Sütunlar: proje kodu, test derinliği (m), sondaj kodu, penetrasyon derinliği (cm), darbe sayısı. Zemin sınıfı, yeraltı suyu ve laboratuvar sütunu YOK. Dosya muhtemelen kesilmiş (200.000 satır). | İndirildi, `veri/ham/kore/` (git'e girmiyor) | KARAR BEKLİYOR. Zemin/tabaka tablosuna bağlanamazsa kullanılamaz. Darbe sayısı 50'de takılı satırlar için N dönüşümü gerekli. Ayrıntı: `kore_db_inceleme.md` |

### Kullanılmayacak kaynaklar

| Kaynak | Neden |
|---|---|
| PMC6126194 | Sıvılaşma verisi, amaçla ilgisiz |
| Mendeley fcnp96ssg6 | Simülasyon verisi |
| CBR Türkiye | Ham veri açık değil |

## 2. Ortak sütun sözleşmesi (taslak)

Tüm kaynaklar bu şemaya dönüştürülecek. Bir kaynakta olmayan sütun `NaN` kalır.

| Sütun | Tip | Birim | Açıklama |
|---|---|---|---|
| id | metin | n/a | Satır kimliği, tabloda benzersiz (116 deney tablosunda `sigtemel_001`–`sigtemel_116`; diğer tablolar için sondaj kodu + örnek sırası) |
| kaynak | metin | n/a | Verinin geldiği kaynak (ör. taipei, ankara). 116 deney tablosunda yayın etiketi (ör. `Gandhi 2003`), `fold` bu sütuna göre atanır |
| saha | metin | n/a | Saha kimliği (Taipei için 13 saha) |
| sondaj | metin | n/a | Sondaj kimliği |
| derinlik | sayı | m | **SPT aralığının başlangıç derinliği** (Taipei ve Ankara'da aynı tanım; aralık bitişi `derinlik_bitis`) |
| spt_n | sayı | darbe/30 cm | Ham SPT N değeri |
| n60 | sayı | darbe/30 cm | Enerji düzeltmeli N60. **Hesaplama yöntemi belirlenmedi** (bkz. Açık sorular) |
| yasu_derinligi | sayı | m | Yeraltı suyu derinliği |
| zemin_grubu | metin | n/a | USCS sınıfı |
| iri_ince | | | **Tanım belirlenmedi** (bkz. Açık sorular) |
| LL | sayı | % | Likit limit |
| PL | sayı | % | Plastik limit |
| PI | sayı | % | Plastisite indisi |
| birim_hacim_agirlik | sayı | kN/m³ | Birim hacim ağırlık (γ) |
| temel_genislik | sayı | m | Temel genişliği (B) |
| temel_derinlik | sayı | m | Temel derinliği (D) |
| L_B | sayı | oran | Temel uzunluğu / genişliği (L/B), 1–6 (116 deney tablosu) |
| phi | sayı | derece | İçsel sürtünme açısı (φ) |
| qu | sayı | kPa | Taşıma gücü (hedef, bkz. karar 1) |
| temel_tipi | kategorik | n/a | Temel tipi etiketi (kural: karar 3) |
| test_mi | 0/1 | n/a | 1 ise yalnızca test setinde kullanılır (Ankara) |
| sentetik | 0/1 | n/a | 1 ise sentetik üretilmiş satır (karar 4) |
| fold | tam sayı | n/a | Çapraz doğrulama katı (0–4). 116 deneyde yayına göre `GroupKFold` (bkz. `veri/islenmis/bolme_sig_temel.csv`), Taipei'de saha bazlı, Ankara'da boş |
| derinlik_bitis | sayı | m | SPT aralığının bitiş derinliği (Taipei'de `taipei_spt.csv`'de, Ankara'da `ankara_ayrintili.csv`'de, çoğunlukla derinlik + 0,45; Tablo A dosyalarında yok) |
| darbe_1, darbe_2, darbe_3 | sayı | darbe/15 cm | Ham SPT darbeleri (1., 2., 3. 15 cm) |
| darbe_ham | metin | n/a | Taipei'de N1\|N2\|N3 ham değerleri birleşik (1/2, refü gibi sayıya çevrilemeyenler dahil) |
| cakil, kum, silt, kil | sayı | % | Dane boyu yüzdeleri (Taipei) |
| ince_yuzde | sayı | % | No.200 elekten geçen yüzde (Taipei, Ankara) |
| enerji_orani | sayı | % | SPT enerji oranı (Taipei, kısmen boş) |
| w | sayı | % | Doğal su içeriği (Ankara) |
| cu_uu, phi_uu | sayı | kPa, derece | UU deneyi c ve φ, drenajsız (Ankara). `phi` ile karıştırılmamalı |
| lab_numune | metin | n/a | Satıra bağlanan laboratuvar numunesi (Ankara) |

## 3. Açık sorular (taslak şemaya dair)

- **L/B:** `L_B` sütunu olarak eklendi (Faz 2, yol haritası Tablo B'de de `L_B`). KARAR VERİLDİ.
- **iri_ince:** Taipei'de kum/silt/kil yüzdeleri var. Bu sütun ne olacak (iri/ince etiketi mi, ince yüzdesi mi, kum/silt/kil ayrı sütunlar mı)? KARAR BEKLİYOR Not: Faz 2'de Taipei ve Ankara dosyalarında pratikte USCS'in ilk harfi kullanıldı (G veya S: iri, M veya C: ince); ekip onayı bekleniyor.
- **n60:** Hangi enerji düzeltme formülü kullanılacak? Taipei'deki enerji oranı sütunu kullanılacak mı? KARAR BEKLİYOR
- **Taipei N1/N2/N3:** `spt_n` bunların toplamı mı (son iki 15 cm), yoksa "N" sütunu mu? Kaynak dokümantasyonuna bakılmalı. DOĞRULANMADI

## 4. Açık kararlar

| # | Karar | Durum |
|---|---|---|
| 1 | Hedef `qu` mu `qa` mı | KARAR BEKLİYOR |
| 2 | İki ana veri setini (SPT'li Taipei ve etiketli sığ temel tablosu) bağlama yöntemi: (a) SPT'den φ korelasyonu (sadece iri daneli), (b) SPT tabanlı yarı ampirik formülle zayıf etiket | KARAR BEKLİYOR |
| 3 | Temel tipi etiketi için kural eşikleri (qa, derinlik, yeraltı suyu) | KARAR BEKLİYOR |
| 4 | Sentetik veri kullanılacak mı. Kullanılırsa: önce böl sonra üret, test setine asla girmesin, ablasyon yap, `sentetik=1` işaretle | KARAR BEKLİYOR |
| 5 | Bölme stratejisi: Taipei'de saha bazlı çapraz doğrulama | KARAR BEKLİYOR |
| 6 | Kapsam: kumlu zeminde sığ temel mi, kazık dahil mi | KARAR BEKLİYOR |
| 7 | qu etiketi için formül (116 deneyde Terzaghi, Meyerhof ve Vesić karşılaştırması) | **KARAR VERİLDİ (Faz 2, kural gereği): Terzaghi.** Ortanca mutlak yüzde hata: Terzaghi %16,39, Vesić %22,25, Meyerhof %23,83 (ortanca oran 0,98 / 0,91 / 1,10). Fark 2 puan eşiğinin üstünde. Şekil/derinlik faktörü yok (makale Tablo 3); şekil faktörlü sürümde de aynı (%16,85). Kaynak: Sci. Rep. 15:40402 Tablo 3, Terzaghi 1943, Meyerhof 1963, Vesić 1973. Kod: `kod/formuller.py`, `kod/formul_hata.py`. Sonuçlar: `sonuclar/formul_hata_116.csv`. Ayrıntı ve rapora notlar: `veri/islenmis/kontrol_sig_temel.md`. Ekipten itiraz gelirse yeniden çalıştırılır. |

## 5. Sabit kurallar

- Ankara sondaj logları yalnızca test vakasıdır, eğitime girmez.
- Faz 0'da gerçek veri indirilmez, işlenmez, temizlenmez. Veri işi Faz 1–2.
- `veri/islenmis/ornek_veri.csv` **sahte**dir (`sentetik=1`), yalnızca kod yazmaya başlamak içindir.


## Faz 2 ortak şema (güncel, yol haritasıyla aynı)
Yukarıdaki sütun tablosu Faz 1 sözleşmesidir. Faz 2 çıktıları yol haritasındaki iki tabloya göre adlandırılır. Çelişki olursa bu bölüm geçerlidir.

**Tablo A** (`asama1_taipei.csv` ve `ankara_test.csv`, aynı 21 sütun, bu sırada):
`id, kaynak, saha, sondaj, derinlik_m, spt_n, yasu_derinligi_m, birim_hacim_agirlik, pi, kum_pct, silt_pct, kil_pct, enerji_orani_pct, uscs, iri_ince, pi_eksik, e_eksik, gama_eksik, sentetik, test_mi, fold`
- `derinlik_m` = SPT aralığının başı. `pi` "NP" = 0. `*_eksik` = ilgili hücre boş (0/1). Faz 2'de `sentetik` hep 0, `test_mi` yalnız Ankara'da 1. `fold` Taipei'de saha bazlı 0–4, Ankara'da boş.
- Tablo A'da olmayan ayrıntı sütunları (`derinlik_bitis`, `darbe_*`, `darbe_ham`, `cakil`, `ince_yuzde`, `enerji_orani`, `w`, `cu_uu`, `phi_uu`, `lab_numune`, `n60`, `LL`, `PL`...) ara dosyalarda kalır: Taipei için `taipei_spt.csv`, Ankara için `ankara_ayrintili.csv`. Yukarıdaki tabloda "Taipei'de var" denen bu sütunlar `asama1_taipei.csv`'de yoktur.

**Tablo B** (`asama2_sig_temel.csv`, 11 sütun):
`id, kaynak_yayin, B_m, D_m, L_B, gama_kNm3, phi_deg, qu_kPa, sentetik, test_mi, fold`
- `kaynak_yayin` = deneyin geldiği yayın (fold bu sütuna göre, `GroupKFold`). `qu_kPa` = ölçülmüş taşıma gücü. `id` = `sigtemel_001`–`sigtemel_116`.
