# kontrol_sig_temel.md

Çıktı: `veri/islenmis/sig_temel_116.csv`  |  Hazırlayan: Ceren (faz1-ceren)

## Kaynak
Sci. Rep. 15:40402 (2025), https://doi.org/10.1038/s41598-025-22812-7. PDF'teki "Table 4. Database for prediction of the ultimate bearing capacity" tablosu `pdftotext -layout` ile okundu. Makalenin metni tabloya "Table 1" diyor, PDF'te başlık "Table 4". Aynı tablo.

## Sayımlar
- Satır: **116** (beklenen 116). Eksik değer: 0. Tekrarlı satır: 0.
- D = 0 olan satır: 31.
- Sütunlar: kaynak, B [m], D [m], L_B [-], gama [kN/m3], phi [derece], qu [kN/m2], sentetik (hepsi 0).

## Makale Tablo 5 ile karşılaştırma (min, max, ortalama, std)
| Değişken | min | max | ortalama | std | Tablo 5 ile uyuşuyor mu |
|---|---|---|---|---|---|
| B | 0,03 | 3,016 | 0,4451 | 0,6295 | evet |
| D | 0 | 0,89 | 0,1717 | 0,2306 | evet |
| L/B | 1 | 6 | 2,7560 | 2,1050 | evet |
| gama | 9,85 | 17,2 | 14,5270 | 2,5442 | evet |
| phi | 32 | 44,8 | 38,8905 | 3,3526 | evet |
| qu | 52 | 2847 | 441,8961 | 524,2588 | evet |

## Kaynak sütunu (grup bazlı bölme için anahtar)
| kaynak | satır | makaledeki atıf |
|---|---|---|
| Golder et al. 1941 | 2 | [90] Golder, H. et al. The ultimate bearing pressure of rectangular footings. J. Inst. Civ. Eng. 17, 161-174 (1941). |
| Eastwood 1951 | 7 | [91] Eastwood, W. A comparison of the bearing power of footings on dry and inundated sand. Struct. Eng. 29, 1-11 (1951). |
| Subrahmanyam 1967 | 3 | [92] Subrahmanyam, G. The effect of roughness of footings on bearing capacity. J. Int. Soc. Soil Mech. Found. Eng. 6, 33-45 (1967). |
| Muhs et al. 1969 | 5 | [93] Muhs, H., Elmiger, R. & Weiß, K. Sohlreibung und Grenztragfähigkeit unter lotrecht und schräg belasteten Einzelfundamenten. Ernst (1969). |
| Weiß 1970 | 11 | [94] Weiß K. Der Einfluss der Fundamentform auf die Grenztragfähigkeit flachgegründeter Fundamente. Ernst (1970). |
| Muhs 1971 | 24 | [95] Muhs H. Untersuchungen des Setzungsverhaltens und der Grenztragfähigkeit von flachgegründeten Fundamenten in grobkörnigen Sanden. Ernst (1971). |
| Muhs and Weiß 1973 | 2 | [96] Muhs H, Weiß K. Inclined load tests on shallow strip footings. Proc. 8th ICSMFE, II, 173-179 (1973). |
| Briaud and Gibbens 1997 | 5 | [97] Briaud, J.-L. & Gibbens, R. Large scale load tests and data base of spread footings on sand. FHWA-RD-97-068 (1997). |
| Briaud and Gibbens 1999 | 5 | [98] Briaud, J.-L. & Gibbens, R. Behavior of five large spread footings in sand. J. Geotech. Geoenviron. Eng. 125, 787-796 (1999). |
| Gandhi 2003 | 50 | [99] Gandhi G. Study of bearing capacity factors developed from lab. experiments on shallow footings on cohesionless soils. PhD thesis, SGSITS Indore (2003). |
| Cerato and Lutenegger 2007 | 2 | [87] Cerato, A. B. & Lutenegger, A. J. Scale effects of shallow foundation bearing capacity on granular material. J. Geotech. Geoenviron. Eng. 133, 1192-1202 (2007). |

## Notlar ve riskler
- Makale tablosunda ref 95 ve ref 96 satırlarının ikisi de "Muhs and Weiß" olarak yazılmış. CSV etiketi ref 95 için "Muhs 1971", ref 96 için "Muhs and Weiß 1973". Atıf listesinde ref 95 tek yazarlı (Muhs, 1971), ref 96 ise Muhs ve Weiß (1973). Atıfa göre ayırdım.
- **Gandhi 2003, 116 satırın 50'sini (%43) oluşturuyor.** Kaynağa göre bölme yapıldığında bu grup tek başına test ya da eğitim tarafına düşerse dağılım dengesiz kalır. Faz 2'de dikkat edilecek.
- Tüm veri kum (kohezyonsuz zemin). SPT bilgisi yok. Ankara ve Taipei verisindeki killi zeminler bu aralığın dışında.
- Roadmap'teki "B 0,3-3,0 m" ifadesi yazım hatası, gerçek alt sınır 0,03 m.

## Ekibe notlar (karar bekleyenler)
1. **kaynak sütunu:** CSV'de kısa etiket var (örn. "Golder et al. 1941"). Tam atıflar yukarıdaki tabloda. Yol haritası tam atıf metni istiyorsa değiştirilir.
2. **sentetik sütunu:** Yol haritasındaki sig_temel_116 sütun listesinde yok, çıkış kontrolü sentetik=0 istediği için eklendi (hepsi 0). Ekip karar verir, istenmezse silinir.
3. **Gandhi 2003 = 50/116 satır:** Faz 2'de kaynağa göre bölme yapılırken dikkate alınmalı.
4. **ref 95 / ref 96:** Makale tablosunda ikisi de "Muhs and Weiß". Atıf listesine göre ayrıldı (ref 95 = Muhs 1971, ref 96 = Muhs ve Weiß 1973).
5. **Yol haritası yazım hatası:** B aralığı 0,3-3,0 değil, 0,03-3,016 m.
6. **Sütun adları sözlükten farklı:** Dosyada yol haritasındaki adlar var (`B, D, L_B, gama, phi, qu`). `veri_sozlugu.md` ortak şemasında karşılıkları `temel_genislik`, `temel_derinlik`, (L/B için sütun yok, karar bekliyor), `birim_hacim_agirlik`. Birleştirme (Faz 2) sırasında eşleme: B → temel_genislik, D → temel_derinlik, gama → birim_hacim_agirlik. Birimler zaten uyumlu (m, kN/m³, derece, kPa).
7. **kaynak sütunu = yayın bazlı grup anahtarı.** Sözlükteki `kaynak` örnekleri veri seti düzeyinde kısa kodlar (`sigtemel`, `ankara`). Bu dosyada yayın bazlı etiket kullanıldı, çünkü Faz 2'de kaynağa göre bölme yapılacak. Veri seti kodu da gerekirse ayrı bir `veri_seti` sütunu olarak türetilebilir (hepsi `sigtemel`).

## Faz 2: şema ve fold ataması
Çıktı: `veri/islenmis/asama2_sig_temel.csv` (116 satır)  |  Betik: `veri/sig_temel_sema.py`  |  Hazırlayan: Ceren (faz2-ceren)

- **Şema (Tablo B):** `id, kaynak_yayin, B_m, D_m, L_B, gama_kNm3, phi_deg, qu_kPa, sentetik, test_mi, fold` (yol haritası Tablo B ile birebir aynı ad ve sıra). Değerler `sig_temel_116.csv` ile birebir aynı, yalnızca sütun adları değişti (`B → temel_genislik`, `D → temel_derinlik`, `gama → birim_hacim_agirlik`), `id` (`sigtemel_001`–`sigtemel_116`) ve `test_mi` (hepsi 0) eklendi. Adlar `veri_sozlugu.md` ile uyumlu, Beren'le teyit bekleniyor.
- **Fold:** `kaynak_yayin` bazlı scikit-learn `GroupKFold`, 5 kat, karıştırmasız, rastgelelik yok. Atama `bolme_sig_temel.csv` dosyasında. Betik tekrar çalıştırılınca aynı çıktıyı veriyor.

| Kat | Satır | Yayın | Ortalama qu (kPa) | Ortalama B (m) |
|---|---|---|---|---|
| 0 | 50 | Gandhi 2003 | 190 | 0,1 |
| 1 | 24 | Muhs 1971 | 743 | 0,5 |
| 2 | 15 | 3 yayın | 347 | 0,5 |
| 3 | 14 | 3 yayın | 586 | 0,9 |
| 4 | 13 | 3 yayın | 812 | 1,1 |

- **Rapora not (sınırlılık):** Gandhi 2003 satırların %43'ünü oluşturuyor ve bölünemediği için tek başına kat 0 oldu. Bu katın temelleri küçük laboratuvar temelleri (ortalama B 0,1 m, ortalama qu 190 kPa), diğer katlardan belirgin farklı. Kat 0 test edilirken model küçük temelleri eğitimde hiç görmemiş olacak, bu katın hatasının yüksek çıkması veri yapısından kaynaklanır, model hatası olarak yorumlanmamalı. Sonuçlar kat bazında da raporlanmalı, yalnızca ortalamaya bakılmamalı.

## Faz 2: formül hataları, rapora notlar
Çıktılar: `sonuclar/formul_hata_116.csv`, `sonuclar/formul_hata_ozet.csv`  |  Kod: `kod/formuller.py`, `kod/formul_hata.py`  |  Hazırlayan: Ceren (faz2-ceren)

| Formül | Ortanca mutlak yüzde hata | Ortanca oran | RMSE (kPa) | R² |
|---|---|---|---|---|
| Terzaghi | %16,39 | 0,98 | 247,2 | 0,776 |
| Vesić | %22,25 | 0,91 | 232,9 | 0,801 |
| Meyerhof | %23,83 | 1,10 | 221,6 | 0,820 |

Karar kuralına göre ana etiket **Terzaghi** (en düşük ortanca hata, ikinciyle fark 5,9 puan).

- **Kaynak:** Formüller Sci. Rep. 15:40402 (2025) Tablo 3 ve orijinal atıflardan (Terzaghi 1943, Meyerhof 1963, Vesić 1973) alındı. Yol haritasındaki "ders kitabı" yerine bu kaynak kullanıldı, çünkü elimizde geoteknik kitabı yok.
- **Terzaghi, şekil/derinlik faktörü yok** (makalenin Tablo 3'ü gibi). Duyarlılık kontrolü: şekil faktörlü sürümde (sγ = 1 − 0,2·B/L) ortanca hata %16,85, yani seçim bu tercihe bağlı değil.
- **Terzaghi Nγ:** Kapalı formül değil. NPTEL Tablo 2.5 değerlerinden Kpγ geri hesaplanıp ara değerlendi (tablo noktalarında birebir, aralarda yaklaşık, örn. φ = 34° için 36,9 yerine orijinal 36,0). Makalenin tablosundaki Rankine Kp ile hesaplamak hatayı %59'a çıkarıyor, makalenin raporladığı aralığın dışında, bu yüzden kullanılmadı. Terzaghi Nq için makalede "a cos²" basılmış, doğrusu 2cos².
- **Makaleyle uyum:** Meyerhof RMSE 221,6 ve R² 0,820, makalenin altı formül için raporladığı aralığın uç değerleriyle (221,65 ve 0,82) birebir tutuyor.
- **Hiçbir formül her yerde en iyisi değil:** Kat 0 ve 3'te Terzaghi, kat 2 ve 4'te Meyerhof, kat 1'de Vesić daha iyi. Gandhi 2003 (kat 0) hariç tutulunca da Terzaghi önde (%21,0, Meyerhof %24,7, Vesić %26,3) ama fark küçülüyor.
- **En kötü tahminler:** Terzaghi'de Muhs 1971 (`sigtemel_033` %83, `sigtemel_029` %63) ve Briaud and Gibbens 1999 (`sigtemel_060` %70) satırlarında. Ortanca aykırı değerlere dayanıklı olduğu için seçimi değiştirmez.
- **Sınırlılık:** 116 deney kumlu zeminde, çoğu laboratuvar ölçeğinde. Formül Taipei'nin ince daneli satırlarına geçerli değil, o satırlar için ayrı kural gerekir. Taipei qu etiketi gerçek ölçüm değil, formülden gelen zayıf etikettir.

- **Ad değişikliği (17 Aralık, geç saat):** Önce depodaki sözlük adları kullanılmıştı (`temel_genislik`, `birim_hacim_agirlik`, `phi`, `qu`, `kaynak`). Azra'nın Taipei dosyası yol haritası Tablo A adlarıyla yazıldığı için bu dosya da yol haritası Tablo B adlarına çevrildi. Değerler, fold'lar ve üç formülün hataları yeniden çalıştırılıp karşılaştırıldı: birebir aynı. Notlardaki "B, D, gama, phi, qu" ifadeleri bu değişiklikten önceki Faz 1 adlarıdır.
