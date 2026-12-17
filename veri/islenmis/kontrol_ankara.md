# kontrol_ankara.md

Çıktı: `veri/islenmis/ankara_test.csv`  |  Hazırlayan: Ceren (faz1-ceren)

## Kaynak
Ankara, Yenimahalle, 63049 Ada 1-3 Parsel. Özel Jeoteknik sondaja dayalı ön zemin raporu (Şubat 2015), SK-1 ve SK-2 sondaj logları ve laboratuvar raporu (LAB NO 15.01.0142). Ham dosyalar `veri/ham/ankara/` altında (git'e girmez). **Kullanım: yalnızca test (`test_mi=1`), eğitime girmez.**

## Sayımlar
- Satır: **32** (SK-1: 16, SK-2: 16). Rapor metni "31 SPT" diyor, tabloda ve loglarda 32 var. Loglar esas alındı.
- `test_mi` = 1 (32/32), `sentetik` = 0 (32/32).
- `spt_n` boş: 3 satır (RF): SK-1 24,00 m; SK-2 22,50 m; SK-2 24,00 m.
- Laboratuvar eşleşen satır: 12 (12 numunenin tamamı yerleşti).

## Kurallar
- **derinlik:** SPT aralığının başlangıcı (1,50-1,95 m → 1,50). Tüm 32 SPT aralığı tam 45 cm, yani bitiş = başlangıç + 0,45 m (ayrı sütun gerekmedi). Not: SPT'de N, son 30 cm'den (1,65-1,95 m) hesaplanır.
- **spt_n:** N = 2. + 3. 15 cm darbesi. Rapor tablosundaki N sütunuyla 31 satırda birebir aynı. RF satırlarda boş, ham darbeler `darbe_1..3` sütunlarında.
- **yasu_derinligi:** 5,0 m (loglarda "5 M", raporun sonuç bölümü de 5 m diyor). Rapor 2.4 bölümündeki "rastlanılmamıştır" cümlesi bu ikisiyle çelişiyor, yazım hatası kabul edildi.
- **zemin_grubu:** Laboratuvar USCS sınıfı varsa o, yoksa log'daki katman tanımından. Katman üst sınırı o katmana dahil (SK-1 18,00 m → GM; SK-2 9,00 m → GC, 12,00 m → CI, 15,00 m → GM, 19,50 m → SM). Laboratuvar sınıfı ile katman tanımı 12 numunenin hepsinde aynı çıktı.
  - SK-1: 0-1,50 dolgu (SPT yok), 1,50-18,00 CI, 18,00-23,00 GM, 23,00-25,00 CH
  - SK-2: 0-1 dolgu (SPT yok), 1-6 GC, 6-9 GW-GM, 9-12 GC, 12-15 CI, 15-19 GM, 19-22 SM, 22-25 CH
- **LL, PL, PI, w, ince_yuzde (#200 elekten geçen):** Laboratuvar raporundan, numune bazında. NP numunelerde LL ve PL boş, PI = 0.
- **birim_hacim_agirlik:** t/m³ × 9,81 → kN/m³. Yalnızca 4 UD numunesinde var (19,52; 18,54; 19,42; 19,13).
- **cu_uu, phi_uu:** UU deneyinden. c: kg/cm² × 98,0665 → kPa (64,7; 69,6; 43,1; 39,2). φ_uu: 5, 6, 8, 9 derece. UU φ drenajsız parametredir, ortak şemadaki `phi` (etkin sürtünme açısı) sütunu bilerek boş bırakıldı.
- **lab_numune:** Hangi laboratuvar numunesinin hangi satıra bağlandığı.
- **UD numuneleri:** SPT aralığıyla çakışmıyor, hemen üstündeki UD, 0,5 m aşağıdaki SPT satırına yazıldı (SK-1 3,00-3,50 UD → 3,50 SPT; SK-1 6,00-6,50 → 6,50; SK-2 5,00-5,50 → 5,50; SK-2 10,00-10,50 → 10,50).
- **Boş bırakılanlar:** n60 (yöntem belirlenmedi), temel_genislik, temel_derinlik, phi, qu, temel_tipi. Rapordaki qem değerleri ölçüm değil, Terzaghi formülüyle hesaplanmış ve B = 20-30 m gibi bizim aralığımızın çok dışında girdilerle. Bu yüzden `qu` olarak kullanılmadı.

## Doğrulama
- Rapor tablosu (32 SPT) ile SK-1 ve SK-2 logları karşılaştırıldı, darbe sayıları aynı.
- Laboratuvar raporundaki 12 numune metinden okundu ve görselle karşılaştırıldı.
- Rapordaki ortalamalar (LL 44,99; PL 20,5; w 20,59) numune değerlerinden yeniden hesaplanınca tutuyor. LL ve PL ortalaması yalnızca 8 plastik numuneden, w ortalaması 12 numunenin hepsinden.

## Raporun kendi içinde bulduğumuz tutarsızlıklar
1. **SK-2 22,50 m:** Rapor tablosunda N = 43, ham darbeler (12-20-32) 2.+3. toplamı 52 veriyor, log'da RF yazıyor. Log esas alındı: `spt_n` boş.
2. **SPT sayısı:** Rapor "31" yazıyor, gerçekte 32.
3. **Yeraltı suyu:** Bkz. yukarıda, 5 m alındı.
4. **Rapordaki taşıma gücü hesabı:** SK-1 3,00 m için qu önce 5,26, sonra 5,43 yazılmış. Bu değerler veride kullanılmıyor.

## Sınırlar
- Eğitimde kullanılan ya da test edilen herhangi bir qu etiketi yok. Ankara, ağın cu, φ tahminini ve SPT/indeks girdilerini test etmek için kullanılacak.
- Laboratuvar değerleri satırların yalnızca 12'sinde dolu. Diğer 20 satırda sadece SPT ve USCS var.
- Kişisel veri: rapordaki T.C. kimlik numarası bu dosyalara yazılmadı.

## Kapanan konu
- **`derinlik` tanımı Taipei ile aynı.** `kontrol_taipei.md`'ye göre Taipei'de de `derinlik` SPT aralığının başlangıcı (`derinlik_bitis` ayrı sütun), aralıklar çoğunlukla 0,45 m. Dönüşüm gerekmiyor. Tanım `veri_sozlugu.md`'ye yazıldı.

## Ortak şemaya uyum notları (Faz 2 / `veri_sozlugu.md` güncellemesi için)
- **Sözlükte olmayan ek sütunlar** (`veri_sozlugu.md`'ye eklendi): `darbe_1`, `darbe_2`, `darbe_3` (ham SPT darbeleri, darbe/15 cm), `w` (doğal su içeriği, %), `ince_yuzde` (No.200 elekten geçen, %), `cu_uu` (UU deneyi c, kPa), `phi_uu` (UU deneyi φ, derece), `lab_numune` (satıra bağlanan laboratuvar numunesi). Taipei'de de N1/N2/N3 ve ince madde yüzdeleri var, ortak adlandırma Faz 2'de belirlenmeli.
- **kaynak sütunu:** Bu dosyada `Ankara 63049`. Sözlükteki örnek `ankara` kısa kodudur. Veri seti kodu gerekirse ayrı bir `veri_seti` sütunuyla çözülür.
- **Diğer sütun adları** sözlükle aynı (`derinlik`, `spt_n`, `n60`, `yasu_derinligi`, `zemin_grubu`, `LL`, `PL`, `PI`, `birim_hacim_agirlik`, `phi`, `qu`, `temel_*`, `test_mi`, `sentetik`).

## Faz 2: Tablo A şemasına uyum
Betik: `veri/ankara_sema.py` (`ankara_test.csv` yerinde güncellenir, tekrar çalıştırılabilir; eski sürüm git geçmişinde)  |  Hazırlayan: Ceren (faz2-ceren)

- **kaynak:** `Ankara 63049` yerine `ankara` (veri seti kodu, Taipei'deki `taipei` gibi). Saha bilgisi `saha` sütununda `Ankara 63049` olarak kalır.
- **id:** `ankara_<sondaj>_<sıra>` (örn. `ankara_SK-1_01`), sıra sondaj içinde derinliğe göre. 32 satırda benzersiz.
- **Taipei ile ortak sütunlar eklendi:** `derinlik_bitis` (= `derinlik` + 0,45, 32 SPT aralığının hepsi 45 cm), `darbe_ham` (`darbe_1|darbe_2|darbe_3`, Taipei ile aynı biçim), `iri_ince` (USCS'in ilk harfi G veya S ise iri, M veya C ise ince, Taipei ile aynı kural: 16 iri, 16 ince). Bu üçü Faz 1 notunda boş bırakılmıştı; artık türetilebildiği için dolduruldu.
- **Boş bırakılanlar** (Ankara'da veri yok): `cakil`, `kum`, `silt`, `kil` (yalnızca `ince_yuzde` var), `enerji_orani`, `fold` (Ankara test seti, kata girmez). `n60` hâlâ boş (yöntem belirlenmedi).
- **Değişmeyenler:** Diğer tüm değerler Faz 1 dosyasıyla birebir aynı (karşılaştırıldı). 32 satır, `test_mi` = 1 (32/32), `sentetik` = 0 (32/32), `spt_n` boş 3 satır (RF), laboratuvar eşleşen 12 satır.
- **Doğrulama:** Beren'in `dogrula.py`'sinden geçirilecek (henüz hazır değil).
