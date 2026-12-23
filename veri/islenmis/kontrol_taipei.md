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

## Faz 2, Adım 2: `asama1_taipei.csv`
Dönüşüm betiği `kod/taipei_sema_donustur.py`. `taipei_spt.csv` değişmedi, yeni dosya Tablo A şemasında.
- **KL0001, 1.05 m:** `spt_n` ham dosyada boştu. Ölçülen darbelerden hesaplandı (`darbe_ham` = 16|16|9, `spt_n` = 16 + 9 = 25). Gerekçe: `spt_n = darbe_2 + darbe_3` kuralı karşılaştırılabilen 493 satırın hepsinde tutuyor. Yalnızca `asama1_taipei.csv`'de, `taipei_spt.csv`'de boş kalıyor.
- "NP" → `pi` = 0 olarak kaldı (146 satır). `pi` boş: 10 satır.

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

## Faz 2 Kişi 1 bayrak ve tutarlılık
Girdi `taipei_spt.csv`, çıktı `asama1_taipei.csv` (üreten betik `kod/taipei_sema_donustur.py`). Bu adımda hiçbir değer değiştirilmedi, doldurulmadı, satır silinmedi. `fold` boş.

### Bayrak toplamları
| Bayrak | Koşul | Toplam | Beklenen |
|---|---|---|---|
| `pi_eksik` | `pi` boş | 10 | 10 |
| `e_eksik` | `enerji_orani_pct` boş | 270 | 270 |
| `gama_eksik` | `birim_hacim_agirlik` boş | 6 | 6 |

`pi` = 0 olan 146 satır ("NP") eksik sayılmadı.

### Eksik satırların örtüşmesi
- `pi` boş satırlar `uscs` boş satırlarla birebir aynı (10 satır). `iri_ince`, `kum_pct`, `silt_pct`, `kil_pct` de aynı 10 satırda boş.
- Bu 10 satırda `spt_n` hepsinde dolu. `birim_hacim_agirlik` 4'ünde dolu, 6'sında boş. `kum/silt/kil` hepsinde boş. `enerji_orani_pct` yalnızca TD0001 13.05 m'de dolu (76).
- 10 satır: DH0001 2.55 / 4.05, DH0002 4.05, GS0003 5.55, KL0002 1.05 / 7.05, NH0001 29.55, NH0002 1.05, TD0001 13.05, YP0002 2.55. Üçü refü (`spt_n` = 50): KL0002 1.05, NH0001 29.55, YP0002 2.55.
- `gama_eksik` = 1 olan 6 satırın 6'sı da bu 10 satırın içinde.
- `e_eksik` sahaya göre (boş / toplam): BL 23/40, CM 20/53, DH 12/40, DJ 26/39, GS 31/52, HJ 13/40, KL 24/53, MS 25/53, MT 19/40, NH 20/50, SZ 28/40, TD 16/40, YP 13/40. Hiçbir sahada ya da sondajda hepsi boş değil (en yüksek oran SZ %70).

### Tutarlılık kontrolleri
| Kontrol | Sonuç |
|---|---|
| Yüzde sütunları 0–100 | Tamam. `kum` 0–93, `silt` 3–79, `kil` 1–65 |
| `kum + silt + kil` | 570 satır, 40–100. **49 satır 95'in altında**, 105 üstü yok. Çakıl eklenince 10 satıra düşüyor (aşağıda) |
| `spt_n` | Negatif yok. min 0, max 56, medyan 4 |
| `pi` | 0–37 |
| PI > 0 ve `uscs` SM / SP-SM / SW-SM | **7 satır, hepsi SM**: HJ0002 20.55 (2) ve 25.05 (5), MS0002 5.55 (2), MS0003 5.55 (3), MT0001 8.55 (1), NH0001 14.55 (3), YP0002 22.05 (3). SP-SM ve SW-SM'de yok |
| `birim_hacim_agirlik` | 14.72–20.31 kN/m³, 12'nin altı ve 24'ün üstü yok |
| `yasu_derinligi_m` | 0.2–6.0 m. `derinlik_m` < `yasu_derinligi_m` (su üstü) 62 satır, 26 sondajda. Eşit olan yok |
| `iri_ince` ile `uscs` | Tutarlı: G/S → iri dışı 0, M/C → ince dışı 0, `uscs` boşken `iri_ince` dolu 0 |
| Derinlik sırası | Her sondajda artan, dosyada sondajlar ardışık. (sondaj, derinlik) tekrarı 0 |

**Dikkat edilecekler (düzeltilmedi):**
- **Toplam < 95:** 49 satırın 39'u `cakil` sütununu eklediğinde 95–105'e giriyor; `cakil` Tablo A'da olmadığı için bu fark normal. `cakil` dahil hâlâ 95'in altında kalan 10 satır: GS0001 17.55 (94), KL0001 16.05 (94), TD0001'de 8 satır (toplam 40–93).
- **TD0001 `silt` = `kil`:** TD0001'in 10 satırında silt ve kil birebir eşit (ör. 18/18, 23/23, 5/5). Toplam 15 satırda eşitlik var (TD0001 10, KL0003 2, CM0003 1, MS0001 1, TD0002 1). Kaynakta ince kısım ikiye bölünmüş olabilir. `ince_yuzde` toplamı etkilenmez ama silt/kil ayrımı bu sondajda güvenilmez olabilir. Ham xlsx'e bakılmadı.
- **PI > 0 olan SM satırları:** PI 1–5 arası. Gerçek geçişli (SM-SC benzeri) zeminler olabilir, kaynak sınıflaması olduğu gibi bırakıldı.
- **Su üstü satırlar:** `yasu_derinligi_m` sondaj başına tek değer. Yağışlı dönem ölçümü olabilir, 62 satır su üstünde kalıyor.

### Sözlüğe eklenecek alanlar
`veri_sozlugu.md`'ye işlenmedi, Kişi 3'e iletilecek.
- **`id`:** Satır kimliği, `TPE_<saha>_<sondaj>_<sıra>` biçiminde. Sıra sondaj içinde derinliğe göre 1, 2, 3...
- **`pi_eksik`:** 1 ise `pi` ham veride gerçekten boş (PI = 0 "NP" satırları 0 sayılır, eksik değildir), değilse 0.
- **`e_eksik`:** 1 ise `enerji_orani_pct` ham veride boş, değilse 0.
- **`gama_eksik`:** 1 ise `birim_hacim_agirlik` ham veride boş, değilse 0.
- **`fold`:** Saha bazlı çapraz doğrulamada satırın ait olduğu kat numarası. Adım 4'te atanacak, şimdilik boş.
- **`iri_ince` (fiili tanım):** USCS sembolünün ilk harfinden türetilen etiket. G veya S ise `iri`, M veya C ise `ince`. Çift sembolde ilk harf geçerli (ör. SP-SM → iri, CL-ML → ince). `uscs` boşsa boş.
- **Yeniden adlandırmalar (Tablo A):** `derinlik`→`derinlik_m`, `yasu_derinligi`→`yasu_derinligi_m`, `PI`→`pi`, `kum/silt/kil`→`kum_pct/silt_pct/kil_pct`, `enerji_orani`→`enerji_orani_pct`, `zemin_grubu`→`uscs`.

## Kat bölme
Çıktılar: `fold` sütunu (`asama1_taipei.csv`) ve `bolme_taipei.csv` (saha başına özet). Üreten betikler: `kod/taipei_bolme.py` (bölme), `kod/taipei_sema_donustur.py` (çağırır). `test_mi` hâlâ 0; Taipei'de ayrı test seti yok, değerlendirme kat bazlı çapraz doğrulamayla yapılır.

### Ön kontrol: TD0001 silt/kil
Ham `TD.xlsx`, sayfa `TD0001` (salt okuma). Silt ve Clay sütunları kaynakta da birebir eşit, yani kopyalama hatası Faz 1'den gelmiyor: S-1 – S-8 satırlarında 18/18, 23/23, 39/39, 5/5, 5/5, 3/3, 4/4, 7/7, S-10'da 37/37, S-11'de 49/49 (toplam 10 satır). S-9'da ikisi de boş. S-12'den itibaren değerler farklı (50/46, 44/11, ...). Bu nedenle silt/kil ayrımı TD0001'in ilk 11 numunesinde güvenilmez olabilir. Hiçbir değer değiştirilmedi.

### Yöntem
- Saha bazlı: bir sahanın tüm sondaj ve satırları aynı katta. 13 saha, 5 kat, kat başına 3+3+3+2+2 saha.
- Seed 42 (`random.Random(42)`), 50.000 rastgele atama denendi; kısıtı sağlayan 27.800 farklı bölüm bulundu. Kısıt gevşetilmedi.
- Kısıt: her katta en az 10 iri satır.
- Skor (küçük iyi): Σ_k [((n_k − 116)/116)² + ((iri_oranı_k − genel_oran)/genel_oran)²]. Genel iri oranı 153 / 570 (USCS boş 10 satır hariç).
- Kat numaraları: katlar, ilk sahası alfabetik en küçük olandan başlayarak 0–4 numaralanır (deterministik).

### Seçilen atama (skor 0,08886)
| Kat | Sahalar | Satır | Sondaj | İri | İnce | İri oranı |
|---|---|---|---|---|---|---|
| 0 | BL, DJ, YP | 119 | 6 | 28 | 90 | 0,237 |
| 1 | CM, MS | 106 | 6 | 28 | 78 | 0,264 |
| 2 | DH, MT, SZ | 120 | 6 | 31 | 86 | 0,265 |
| 3 | GS, HJ, TD | 132 | 7 | 41 | 89 | 0,315 |
| 4 | KL, NH | 103 | 6 | 25 | 74 | 0,253 |

İkinci en iyi (skor 0,08916), karşılaştırma için: {BL,DJ,YP}, {CM,NH}, {DH,GS,TD}, {HJ,MT,SZ}, {KL,MS}. Satır sayıları 119/103/132/120/106, iri oranı 0,237–0,315. İki çözüm birbirine çok yakın; seçilen biraz daha dengeli.

### Sınırlamalar
- (a) 10 satırda USCS boş (`iri_ince` de boş). Bu satırlar sınıflandırma metriklerinden çıkarılmalı. Katlara dağılımı `bolme_taipei.csv`'deki `uscs_bos_sayisi` sütununda.
- (b) `spt_n` = 50 olan üç satır (KL0002 1.05, NH0001 29.55, YP0002 2.55) refü olabilir, ölçülmüş 30 cm darbe sayısı olmayabilir. Aynı üç satırda USCS de boş.
- (c) TD0001'de silt/kil ayrımı güvenilmez olabilir (yukarıdaki ön kontrol, kaynakta da eşit). TD sahası kat 3'te.
- (d) 49 satırda kum + silt + kil < 95 (çakıl dahil 10 satır).
- Kat 3 en büyük (132 satır) ve iri oranı en yüksek (0,315); kat 4 en küçük (103). Saha sayıları ve iri oranı sabit sahalardan geldiği için bunun altına inmek zor. Saha bazlı bölmede iri satırlar az sahada yoğun: DH, HJ, MS, NH, TD, YP iri satırların çoğunu taşıyor; BL, CM, DJ, GS, KL, MT, SZ'de 7'den az iri satır var.

## Faz 3 kararları (S5)
Bu bölüm Faz 3'te `asama1_hazir.csv` üretimi için alınan iki kararı kaydeder. Kararlar `veri_sozlugu.md`'ye de işlenmiştir; Kişi 1 sözlüğe dokunmaz.

### N = 50 refü kuralı
- N en çok 50 alınır: `N_kullanilan = min(spt_n, 50)`.
- Sebep: refü değerleri gerçek N değildir (penetrasyon tamamlanamadı), bu yüzden 50'nin üstü gerçek bir direnç ölçüsü olarak kullanılmaz.
- `spt_n` ≥ 50 olan 7 satır var (`asama1_taipei.csv`):
  - Tam 50 olan 6 satır: KL0002 1.05 m, KL0003 1.05 m, NH0001 29.55 m, TD0001 30.00 m, YP0001 2.55 m ve YP0002 2.55 m (id'ler: `TPE_KL_KL0002_1`, `TPE_KL_KL0003_1`, `TPE_NH_NH0001_19`, `TPE_TD_TD0001_20`, `TPE_YP_YP0001_2`, `TPE_YP_YP0002_2`).
  - 50'yi aşan 1 satır: `TPE_TD_TD0001_18` (26.55 m), `spt_n` = 56. Kural yalnız bu satırın N'sini değiştirir (56 → 50).
- Orijinal `spt_n` sütunu değişmez; kural yalnızca `n60` ve `n1_70` hesabında uygulanır.

### n60 kararı
- `N60 = min(N, 50) · ER / 60`, ER = enerji oranı, yüzde cinsinden (`enerji_orani_pct` / `enerji_orani_kullanilan`, değerler 37–96).
- Kullanılan ER: ölçülmüşse kendisi, değilse aynı sahanın ölçülmüş satırlarının medyanı (`e_eksik` bayrağı hangi hücrenin doldurulduğunu gösterir).
