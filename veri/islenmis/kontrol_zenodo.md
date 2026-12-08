# Zenodo 6600964 kontrolü

- Kaynak: Gomes, Y. F. (2022). Semi-empirical methods SPT inputs for bearing capacity prediction. Zenodo. DOI 10.5281/zenodo.6600964
- Lisans: CC BY 4.0
- İndirme tarihi: 2026-12-08
- Veri kaynakları (Zenodo sayfasına göre): Lobo (2005), Vianna (2000), Jr. (1988). 168 yük testi, Brezilya.
- İlişkili makale: DOI 10.28927/SR.2021.074921

## Dosyalar
- Data.csv: 13.501 bayt, 168 veri satırı, 16 sütun
- Data_with_soil_type.csv: 37.580 bayt, 168 veri satırı, 24 sütun

## Sütunlar (Data.csv)
N_pile, SPT_L_Dq, SPT_P_Dq, SPT_L_Mey, SPT_P_Mey, SPT_L_Av, SPT_P_Av, SPT_L_Tx, SPT_P_Tx, L, D, Dq, Mey, Av, Tx, Qu

- Qu: NBR 6122 yük testinden ölçülmüş kazık kapasitesi (hedef).
- L, D: kazık boyu ve çapı.
- SPT_L_*, SPT_P_*: kazık boyunca ve uçta SPT değeri, dört yöntem için ayrı hazırlanmış.
- Dq, Mey, Av, Tx: Décourt-Quaresma, Meyerhof, Aoki-Velloso, Teixeira yöntemlerinin tahmini. Modele girdi olarak verilmeyecek (veri sızıntısı). Baseline olarak kullanılacak.
- Data_with_soil_type.csv ek olarak Solo_L_*, Solo_P_* içerir (Portekizce zemin tipi, kazık başına tek değer).

## Birimler
Qu, L ve D için birim Zenodo sayfasında belirtilmemiş. Makaleden doğrulanacak. Doğrulanana kadar modele katılmayacak.

## Notlar
- Roadmap'teki sütun adları (SPT_L, SPT_P, Soil_L, Soil_P) gerçek dosyayla birebir uyuşmuyor. Gerçek adlar yukarıda.
- Kapasite kazığa ait. Sığ temel qu modeline karıştırılmayacak.

## Temizleme sonucu (veri/zenodo_temizle.py)
- Çıktı: veri/islenmis/zenodo_kazik.csv, şekil (168, 27)
- Eklenen sütunlar: kaynak = zenodo_6600964, test_mi = 0, sentetik = 0
- Kontroller: 168 satır, N_pile benzersiz, Qu'da boş yok, iki dosyada Qu tutarlı
- Boş değer: yok
- Qu aralığı: 20,5 – 8250 (birim doğrulanmadı)
- Zemin tipi (Solo_L_Dq) 14 farklı Portekizce kategori. En sık: Argila Siltosa (50), Argila Silto Arenosa (43), Silte Argiloso (22)