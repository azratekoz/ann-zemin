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
