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
- **Aynı 1/3 darbeleri için N bazen 0.67, bazen 1.** Kaynaktaki tutarsızlık, düzeltilmedi.
- N = 50 refü satırları ölçülen 30 cm darbe sayısı değildir. Faz 2'de ayrıca ele alınmalı.

## Sayfa notları
- **GS0003:** `S-4` numarası iki kez var (5.55–6.00 m ve 6.50–6.95 m). İkisi de tutuldu. Anahtar (saha, sondaj, derinlik); numune numarası CSV'ye alınmadı.
- **DJ0002:** Numaralar `S-2`'den başlıyor (2.55 m), `S-1` yok. Satır eklenmedi.
- **YP0001:** `GWL(m)` hücresi diğer sayfalardaki gibi `Sample` sütununda değil, `H23`'te. Metne göre arandı, değer 3.7 m.
- **HJ0001, 20.55 m:** USCS `CML` yazılmış, standart sembol değil. Olduğu gibi bırakıldı (`iri_ince` = ince, ilk harf C).

## Alınan kararlar
- `kaynak` = `taipei`, `saha` = dosya adı (ör. `KL`), `sondaj` = sayfa adı (ör. `KL0001`).
- `test_mi` = 0, `sentetik` = 0.
- `PI`: "NP" → 0.
- `darbe_1..3`: sayıya çevrilebilen metin sayı oldu; "1/2", "6/50", "-" gibi olanlar boş.
- `ince_yuzde` = `silt` + `kil`. Silt ya da kilden biri boşsa boş (veride yalnızca birinin boş olduğu satır yok).
- `iri_ince`: USCS ilk harfi G/S → iri, M/C → ince; çift sembolde de ilk harf.
- `yasu_derinligi`: sayfanın GWL değeri, o sondajın tüm satırlarına.
- Başka hiçbir değer düzeltilmedi, doldurulmadı ya da hesaplanmadı.

## Açık konular (ekiple)
- `veri_sozlugu.md` güncellenmeli: `derinlik` tanımı ("Numune derinliği" yazıyor), `iri_ince` tanımı, yeni sütunlar (`derinlik_bitis`, `darbe_1..3`, `cakil`, `kum`, `silt`, `kil`, `ince_yuzde`, `enerji_orani`).
- Sözlükteki `n60`, `LL`, `PL`, `temel_genislik`, `temel_derinlik`, `phi`, `qu`, `temel_tipi` sütunları bu dosyada **yok**. Birleştirmede boş (NaN) eklenecek.
