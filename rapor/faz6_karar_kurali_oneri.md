# Öneri: temel tipi kuralının bina yükü ve temel derinliğine göre genelleştirilmesi

Durum: **ÖNERİ, ekip onayı bekliyor** (2027-01-01). Karar 3 (`veri_sozlugu.md`) onaya kadar geçerlidir.

## Neden
Karar 3'ün 100 / 50 kPa eşikleri 4 katlı, yaklaşık 50 kPa yüklü bir bina varsayar. Daha ağır bir binada
aynı zemin için yanlışlıkla "yeterli" denebilir.

## Yeni kural
Bina taban basıncı `q` (kPa):
1. Raporda yük yazıyorsa o değer,
2. yazmıyorsa kat sayısı × 12,5,
3. ikisi de yoksa 50 (4 kat; ekranda "varsayım" diye gösterilir).

`qa = qu / 3`

| Koşul | Sınıf |
|---|---|
| qa ≥ 2q | yeterli |
| q ≤ qa < 2q | radye |
| qa < q | kazıklı (ön öneri) |

- Yeraltı suyu tabanın üstündeyse en az radye (değişmedi).
- q = 50 için eşikler bugünkünün aynısıdır (100 / 50).
- 2q: tekil temeller alanın %50'sini geçerse radye (Karar 3'teki dayanak). q sınırı ekibin çıkarımıdır.

## Temel derinliği (D)
- D, qu'nun içinde zaten hesaba giriyor (γ·D terimi) ve su kuralında kullanılıyor.
- **Değişiklik:** en zayıf katman bugün zeminin üstünden 6 m'ye kadar aranıyor. Öneri: temel tabanından
  aşağı, D ile D + 6 m arasında. Böylece bodrumlu yapıda kazılıp atılan katman kararı belirlemez.
- Kazılan toprağın ağırlığını yükten düşmek (net basınç, q − γ·D) **önerilmiyor**: sonucu daha iyimser yapar.

## Etkisi (eşiklerden hesaplandı; qa değerleri sabit tutuldu)
| qa (kPa) | "yeterli" en çok | "radye" en çok |
|---|---|---|
| 215 (Ankara SK-1, B = 1 m) | 8 kat | 17 kat |
| 136 (Ankara SK-2, B = 1 m) | 5 kat | 10 kat |

Ekip notundaki örnek (SK-2, qa = 277 kPa): q = 275 ile **radye** (sınırda), raporda yazan q = 332 ile
**kazıklı**. Bugünkü kural "yeterli" diyor.

## Sınırlılıklar
- Yalnız taşıma gücü. Oturma veya sıvılaşma uyarısı olan raporda düz "yeterli" yazılmamalı.
- Radyenin kendi B'si ile qu yeniden hesaplanmıyor; qa tekil temel boyutuyla bulunuyor.
- qa, seçilen B ve D'ye bağlıdır. Ağ 2'nin eğitim aralığı dışındaki D ve B için uyarı gösterilmeli.
- 12,5 kPa/kat kaba bir varsayımdır.

## Sayfaya ekleme (Azra)
- `tip(qu, D, su)` yerine `tip(qu, D, su, q)`: `const s = qa>=2*q ? 0 : qa>=q ? 1 : 2`.
- Girişe "bina yükü (kPa)" veya "kat sayısı" alanı.
- En zayıf katman penceresi: `c.z<=6` yerine `c.z>=t.D && c.z<=t.D+6`.
- Ekrandaki "50 ve 100 kPa" eşik yazıları q'ya göre değişmeli.

Python karşılığı: `kod/temel_tipi.py` → `temel_tipi(qu, D, yasu, q)`; varsayılan q = 50 eski sonuçları verir.
