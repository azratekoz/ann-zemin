# kontrol_taipei.md

Çıktı: `veri/islenmis/taipei_spt.csv`  |  Hazırlayan: Kişi 1 (faz1-kisi1)  |  Üreten betik: `kod/taipei_uret.py`

## Kaynak
Mendeley v7frv3k2d3, 13 xlsx (`veri/ham/taipei/`, git'e girmez). Her sayfa bir sondaj. Yalnızca SPT bloğu alındı; sütunlar harfe göre değil başlık metnine göre bulundu (`kod/taipei_okuyucu.py`).

## Derinlik kararı
**`derinlik` = SPT aralığının başlangıcı**, `derinlik_bitis` = aralığın sonu. Ham dosyada iki sütun tek bir "Rang of depth (m)" başlığını (birleşik hücre, "Range" yazım hatalı) paylaşıyor. Sol sütunun başlangıç olduğu başlıkta yazmıyor, **değerlerden çıkarıldı** (örnek: 1.05 → 1.5). Ankara dosyası da başlangıcı kullanıyor.

## Doğrulama sonuçları
| Kontrol | Sonuç | Beklenen |
|---|---|---|
| Satır / sondaj / saha | 580 / 31 / 13 | 580 / 31 / 13 |
| Boş `spt_n` | 1 | 1 |
| Boş `zemin_grubu` (USCS) | 10 | 10 |
| Boş `birim_hacim_agirlik` | 6 | 6 |
| Boş `kum` / `silt` / `kil` | 10 / 10 / 10 | 10 |
| Boş `enerji_orani` | 270 | 270 |
| `derinlik_bitis` <= `derinlik` | 0 | |
| Ortalama aralık uzunluğu | 0.4475 m (0.03–0.45; 4 satır 0.45'ten kısa) | |
| `spt_n` ≠ `darbe_2 + darbe_3` | 0 (karşılaştırılan 493) | |
| Karşılaştırılamayan satır | 87 | |
| Birden fazla `yasu_derinligi` olan sondaj | 0 | 0 |
| Tekrarlı (saha, sondaj, derinlik) | 0 | 0 |

Boş sayılarının hepsi beklenenle aynı. Boşlar ham dosyadaki boş hücrelerden geliyor.

- `cakil`, `PI` ve `ince_yuzde` de 10 boş; USCS'si boş olan satırlarla aynı.
- `darbe_1` / `darbe_2` / `darbe_3` boş: 84 / 86 / 80 (sayıya çevrilemeyen metinler).
- `enerji_orani` 31 sondajın hepsinde kısmen boş. Dolu değerler 37–96.
- `PI` = 0 olan 146 satır (ham "NP").
- `iri_ince`: ince 417, iri 153, boş 10.

### `spt_n` ve darbeler
Üç değer de sayı olan 493 satırda `spt_n = darbe_2 + darbe_3`. Kalan 87 satırda en az biri boş:

| Ham N1, N2, N3 | Ham N | Satır |
|---|---|---|
| 1/2, 1/2, 1/2 (ve benzeri 1/2'li) | 1 | 45 |
| 1/3, 1/3, 1/3 | 0.67 | 13 |
| 1/3, 1/3, 1/3 | 1 | 12 |
| 0/45, -, - | 0 | 10 |
| Refü (ör. 50/3cm, 6/50, 13/50) | 50 | 6 |
| 16, 16, 9 (KL0001, 1.05 m) | boş | 1 |

- `spt_n` ham N sütunudur, değiştirilmedi. Bu yüzden tam sayı olmayan değer (0.67) içerir.

## Sayfa notları
- **GS0003:** `S-4` numarası iki kez var (5.55–6.00 m ve 6.50–6.95 m). İkisi de tutuldu. Anahtar (saha, sondaj, derinlik); numune numarası CSV'ye alınmadı.
- **DJ0002:** Numaralar `S-2`'den başlıyor (2.55 m), `S-1` yok. Satır eklenmedi.
- **YP0001:** `GWL(m)` hücresi diğer sayfalardaki gibi `Sample` sütununda değil, `H23`'te. Metne göre arandı, değer 3.7 m.
- **HJ0001, 20.55 m:** USCS `CML` yazılmış, standart sembol değil. Olduğu gibi bırakıldı (`iri_ince` = ince, ilk harf C).

## Alınan kararlar
- `kaynak` = `taipei`, `saha` = dosya adı (ör. `KL`), `sondaj` = sayfa adı (ör. `KL0001`).
- `test_mi` = 0, `sentetik` = 0.
- `PI`: "NP" → 0.
- `darbe_ham`: N1, N2, N3 ham değerleri `|` ile birleşik (ör. `1/3|1/3|1/3`); boş hücre boş parça olur.
- Sütun sırası: `ankara_test.csv` başlığıyla aynı (`veri_sozlugu.md`'nin 20 sütununun hepsi var), Taipei'ye özgü sütunlar sonda. `n60`, `LL`, `PL`, `temel_genislik`, `temel_derinlik`, `phi`, `qu`, `temel_tipi` Taipei'de yok, boş. Ankara'ya özgü `w`, `cu_uu`, `phi_uu`, `lab_numune` alınmadı.
- `darbe_1..3`: sayıya çevrilebilen metin sayı oldu; "1/2", "6/50", "-" gibi olanlar boş.
- `ince_yuzde` = `silt` + `kil`. Silt ya da kilden biri boşsa boş (veride yalnızca birinin boş olduğu satır yok).
- `iri_ince`: USCS ilk harfi G/S → iri, M/C → ince; çift sembolde de ilk harf.
- `yasu_derinligi`: sayfanın GWL değeri, o sondajın tüm satırlarına.
- Başka hiçbir değer düzeltilmedi, doldurulmadı ya da hesaplanmadı.

## Faz 2'de karar gerekir
- **`darbe_ham` sütunu:** `1/2`, `1/3`, `-`, refü gibi değerler `darbe_1..3` içinde boş kaldığı için ham bilgi kaybolmasın diye eklendi. Bu satırların nasıl yorumlanacağı belirlenmeli.
- **`1/3|1/3|1/3` tutarsızlığı:** Aynı darbeler için kaynak 13 satırda N = 0.67, 12 satırda N = 1 veriyor. Düzeltilmedi.
- **Refü:** 6 satırda N = 50. Bu ölçülmüş bir 30 cm darbe sayısı değil (KL0002 1.05; KL0003 1.05; NH0001 29.55; TD0001 30.0; YP0001 2.55; YP0002 2.55 m).
- **HJ0001, 20.55 m:** USCS `CML`, standart sembol değil. Olduğu gibi bırakıldı.
- **`veri_sozlugu.md` güncellemesi:** `derinlik` tanımı ("Numune derinliği" yazıyor), `iri_ince` tanımı, yeni sütunlar (`derinlik_bitis`, `darbe_1..3`, `darbe_ham`, `cakil`, `kum`, `silt`, `kil`, `ince_yuzde`, `enerji_orani`).
- **Depo notu (karar gerektirmez):** `4c2f73a` commit'ine yanlışlıkla giren `src/` kopyaları `f5d54b9` ile kaldırıldı.

## Elle doğrulama
5 satır, her biri farklı sahadan, sabit tohumla seçildi (`random.Random(481)`). "CSV satırı", başlık dahil dosyadaki satır numarasıdır. Ham hücreyi açıp CSV değeriyle karşılaştır, uyuyorsa kutucuğu işaretle.

### 1. SZ0002, derinlik 14.55 m
Dosya `SZ.xlsx`, sayfa `SZ0002`, ham satır 12, CSV satırı 491

| Alan | CSV değeri | Ham hücre | Doğru |
|---|---|---|---|
| derinlik | 14.55 | H12 | ☐ |
| derinlik_bitis | 15.0 | I12 | ☐ |
| darbe_1 | 4 | J12 | ☐ |
| darbe_2 | 2 | K12 | ☐ |
| darbe_3 | 3 | L12 | ☐ |
| darbe_ham | 4\|2\|3 | J12, K12, L12 | ☐ |
| spt_n | 5.0 | M12 | ☐ |
| PI | 0.0 | N12 | ☐ |
| birim_hacim_agirlik | 18.9333 | O12 | ☐ |
| zemin_grubu | SM | P12 | ☐ |
| cakil | 4.0 | Q12 | ☐ |
| kum | 72.0 | R12 | ☐ |
| silt | 17.0 | S12 | ☐ |
| kil | 7.0 | T12 | ☐ |
| enerji_orani | 65.0 | U12 | ☐ |
| yasu_derinligi | 3.1 | G24 | ☐ |
| ince_yuzde | 24.0 | S12 + T12 | ☐ |
| iri_ince | iri | P12 ilk harf | ☐ |

### 2. TD0001, derinlik 30.0 m
Dosya `TD.xlsx`, sayfa `TD0001`, ham satır 22, CSV satırı 521

| Alan | CSV değeri | Ham hücre | Doğru |
|---|---|---|---|
| derinlik | 30.0 | H22 | ☐ |
| derinlik_bitis | 30.45 | I22 | ☐ |
| darbe_1 | 17 | J22 | ☐ |
| darbe_2 | (boş) | K22 | ☐ |
| darbe_3 | (boş) | L22 | ☐ |
| darbe_ham | 17\|13/50\|- | J22, K22, L22 | ☐ |
| spt_n | 50.0 | M22 | ☐ |
| PI | 0.0 | N22 | ☐ |
| birim_hacim_agirlik | 19.3257 | O22 | ☐ |
| zemin_grubu | SM | P22 | ☐ |
| cakil | 0.0 | Q22 | ☐ |
| kum | 74.0 | R22 | ☐ |
| silt | 19.0 | S22 | ☐ |
| kil | 7.0 | T22 | ☐ |
| enerji_orani | 77.0 | U22 | ☐ |
| yasu_derinligi | 2.7 | G24 | ☐ |
| ince_yuzde | 26.0 | S22 + T22 | ☐ |
| iri_ince | iri | P22 ilk harf | ☐ |

### 3. MS0002, derinlik 14.55 m
Dosya `MS.xlsx`, sayfa `MS0002`, ham satır 12, CSV satırı 348

| Alan | CSV değeri | Ham hücre | Doğru |
|---|---|---|---|
| derinlik | 14.55 | H12 | ☐ |
| derinlik_bitis | 15.0 | I12 | ☐ |
| darbe_1 | 9 | J12 | ☐ |
| darbe_2 | 10 | K12 | ☐ |
| darbe_3 | 10 | L12 | ☐ |
| darbe_ham | 9\|10\|10 | J12, K12, L12 | ☐ |
| spt_n | 20.0 | M12 | ☐ |
| PI | 0.0 | N12 | ☐ |
| birim_hacim_agirlik | 18.4428 | O12 | ☐ |
| zemin_grubu | SP-SM | P12 | ☐ |
| cakil | 0.0 | Q12 | ☐ |
| kum | 91.0 | R12 | ☐ |
| silt | 8.0 | S12 | ☐ |
| kil | 1.0 | T12 | ☐ |
| enerji_orani | 50.0 | U12 | ☐ |
| yasu_derinligi | 6.0 | G24 | ☐ |
| ince_yuzde | 9.0 | S12 + T12 | ☐ |
| iri_ince | iri | P12 ilk harf | ☐ |

### 4. KL0002, derinlik 30.0 m
Dosya `KL.xlsx`, sayfa `KL0002`, ham satır 22, CSV satırı 305

| Alan | CSV değeri | Ham hücre | Doğru |
|---|---|---|---|
| derinlik | 30.0 | H22 | ☐ |
| derinlik_bitis | 30.45 | I22 | ☐ |
| darbe_1 | 3 | J22 | ☐ |
| darbe_2 | 3 | K22 | ☐ |
| darbe_3 | 6 | L22 | ☐ |
| darbe_ham | 3\|3\|6 | J22, K22, L22 | ☐ |
| spt_n | 9.0 | M22 | ☐ |
| PI | 16.0 | N22 | ☐ |
| birim_hacim_agirlik | 18.2466 | O22 | ☐ |
| zemin_grubu | CL | P22 | ☐ |
| cakil | 0.0 | Q22 | ☐ |
| kum | 32.0 | R22 | ☐ |
| silt | 43.0 | S22 | ☐ |
| kil | 25.0 | T22 | ☐ |
| enerji_orani | 63.0 | U22 | ☐ |
| yasu_derinligi | 0.2 | G24 | ☐ |
| ince_yuzde | 68.0 | S22 + T22 | ☐ |
| iri_ince | ince | P22 ilk harf | ☐ |

### 5. DH0001, derinlik 19.05 m
Dosya `DH.xlsx`, sayfa `DH0001`, ham satır 15, CSV satırı 107

| Alan | CSV değeri | Ham hücre | Doğru |
|---|---|---|---|
| derinlik | 19.05 | H15 | ☐ |
| derinlik_bitis | 19.5 | I15 | ☐ |
| darbe_1 | 5 | J15 | ☐ |
| darbe_2 | 7 | K15 | ☐ |
| darbe_3 | 5 | L15 | ☐ |
| darbe_ham | 5\|7\|5 | J15, K15, L15 | ☐ |
| spt_n | 12.0 | M15 | ☐ |
| PI | 8.0 | N15 | ☐ |
| birim_hacim_agirlik | 18.9333 | O15 | ☐ |
| zemin_grubu | CL | P15 | ☐ |
| cakil | 0.0 | Q15 | ☐ |
| kum | 34.0 | R15 | ☐ |
| silt | 38.0 | S15 | ☐ |
| kil | 28.0 | T15 | ☐ |
| enerji_orani | 71.0 | U15 | ☐ |
| yasu_derinligi | 5.5 | G24 | ☐ |
| ince_yuzde | 66.0 | S15 + T15 | ☐ |
| iri_ince | ince | P15 ilk harf | ☐ |
