# Öneri: temel tipi kuralının bina yükü ve temel derinliğine göre genelleştirilmesi

Durum: **ekip onayladı (2027-01-01), iki eklemeyle:** qa her zaman B = 1 m, D = 0,5 m ile hesaplanır
(gerçek D yalnız 6 m'lik aralığı ve su kontrolünü belirler); aralıkta doğal zeminde SPT yoksa
"veri yetersiz". Kat sayısına bodrumlar dahil; raporda t/m² varsa × 9,81. Geçerli metin:
`veri_sozlugu.md`, Karar 3.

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

## Etkisi (yeni aralık, B = 1 m, D = 0,5 m)
| sondaj | en düşük qa (kPa) | "yeterli" en çok | "radye" en çok |
|---|---|---|---|
| Ankara SK-1 | 123 (eski aralıkta 215) | 4 kat | 9 kat |
| Ankara SK-2 | 136 | 5 kat | 10 kat |

Ekip notundaki örnek (SK-2, qa = 277 kPa): q = 275 ile **radye** (sınırda), raporda yazan q = 332 ile
**kazıklı**. Bugünkü kural "yeterli" diyor.

## Sınırlılıklar
- Yalnız taşıma gücü. Oturma veya sıvılaşma uyarısı olan raporda düz "yeterli" yazılmamalı.
- Radyenin kendi B'si ile qu yeniden hesaplanmıyor; qa tekil temel boyutuyla bulunuyor.
- qa, hesap için sabitlenen B = 1 m, D = 0,5 m'ye bağlıdır; daha geniş veya derin temelin kazancı sayılmaz.
- 12,5 kPa/kat kaba bir varsayımdır.

## Sayfaya ekleme (Azra)
- qu'yu her zaman B = 1, D = 0,5 ile hesapla (su düzeltmesi dahil).
- `tip(qu, D, su, q)`: `s = qa>=2*q ? 0 : qa>=q ? 1 : 2`; su kontrolü gerçek D ile.
- Satır seçimi: `c.z<=6` yerine `c.z>=Math.max(D,dolgu) && c.z<=D+6`; satır yoksa "veri yetersiz".
- Girişe bina yükü (kPa veya t/m²) ya da kat sayısı (bodrumlar dahil).
- Ekrandaki "50 ve 100 kPa" yazıları q'ya göre değişmeli.

Python karşılığı: `kod/temel_tipi.py` → `bina_yuku`, `bina_karari`.
