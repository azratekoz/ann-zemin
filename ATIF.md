# Veri setleri ve atıflar

## Taipei SPT / CPT / Vs
- Kaynak: Lu vd., Data in Brief, 2024
- Veri: Mendeley Data, v7frv3k2d3
- Lisans: CC BY 4.0
- İndirme tarihi: 2026-11-25 (dosya tarihi, sistem damgası 15:09)

## Sığ temel deney tablosu (116 deney)
- 116 deney tablosu (Tablo B, asama2_sig_temel.csv):
- Veri kaynağı: El Gendy, M. (2025). A comparative machine and deep learning approach for predicting ultimate bearing capacity of shallow foundations in cohesionless soil. Scientific Reports, 15, 40402. https://doi.org/10.1038/s41598-025-22812-7 (CC BY 4.0). Deney değerleri makalenin Tablo 1'inden alındı.
- Makalenin kendi kaynak listesine göre (kaynakça girdileri 87 ve 90–99) deneyler şu yayınlardan derlenmiş. Bu yayınlar ikincil kaynaktan aktarıldı, orijinalleri doğrudan incelenmedi:
  1. Golder, H. et al. (1941). The ultimate bearing pressure of rectangular footings. J. Inst. Civ. Eng. 17, 161–174. https://doi.org/10.1680/ijoti.1941.13728
  2. Eastwood, W. (1951). A comparison of the bearing power of footings on dry and inundated sand. Struct. Eng. (Inst. Struct. Eng. London) 29, 1–11.
  3. Subrahmanyam, G. (1967). The effect of roughness of footings on bearing capacity. J. Int. Soc. Soil Mech. Found. Eng. 6, 33–45.
  4. Muhs, H., Elmiger, R. & Weiß, K. (1969). Sohlreibung und Grenztragfähigkeit unter lotrecht und schräg belasteten Einzelfundamenten. Ernst.
  5. Weiß, K. (1970). Der Einfluss der Fundamentform auf die Grenztragfähigkeit flachgegründeter Fundamente. Ernst.
  6. Muhs, H. (1971). Untersuchungen des Setzungsverhaltens und der Grenztragfähigkeit von flachgegründeten Fundamenten in grobkörnigen Sanden. Ernst.
  7. Muhs, H. & Weiß, K. (1973). Inclined load tests on shallow strip footings. Proc. 8th Int. Conf. Soil Mech. Found. Eng., Vol. II, pp. 173–179.
  8. Briaud, J.-L. & Gibbens, R. (1997). Large scale load tests and data base of spread footings on sand. Publ. No. FHWA-RD-97-068, Federal Highway Administration.
  9. Briaud, J.-L. & Gibbens, R. (1999). Behavior of five large spread footings in sand. J. Geotech. Geoenviron. Eng. 125, 787–796. https://doi.org/10.1061/(ASCE)1090-0241(1999)125:9(787)
  10. Gandhi, G. N. (2003). Study of bearing capacity factors developed from lab. experiments on shallow footings on cohesionless soils. PhD thesis, Shri G.S. Institute of Technology and Science, Indore.
  11. Cerato, A. B. & Lutenegger, A. J. (2007). Scale effects of shallow foundation bearing capacity on granular material. J. Geotech. Geoenviron. Eng. 133, 1192–1202. https://doi.org/10.1061/(ASCE)1090-0241(2007)133:10(1192)
- Not: Makale 116 deneyin 64'ünü küçük ölçekli (B ≤ 0,3 m), 52'sini büyük ölçekli sayar. Projedeki olcek_model tanımı bununla aynıdır.

## Zenodo 6600964 (kazık yük testleri)
- Kaynak: Gomes, Y. F. (2022). Semi-empirical methods SPT inputs for bearing capacity prediction. Zenodo.
- DOI: 10.5281/zenodo.6600964
- URL: https://zenodo.org/records/6600964
- Lisans: CC BY 4.0
- İndirme tarihi: 2026-12-08
- Zenodo sayfasına göre veri Lobo (2005), Vianna (2000) ve Jr. (1988) kaynaklarından derlenmiştir.
- İlişkili makale: DOI 10.28927/SR.2021.074921

## Kore standart penetrasyon testi verisi
- Kaynak: Kore Arazi, Altyapı ve Ulaştırma Bakanlığı (국토교통부), Zemin Bilgileri, Standart Penetrasyon Testi Bilgileri (20250831)
- Portal: data.go.kr, veri no 15148686
- URL: https://www.data.go.kr/data/15148686/fileData.do
- Lisans: ücretsiz, kullanım kapsamında sınır yok (sayfaya göre)
- İndirme tarihi: 2026-12-08
- Not: dosya kesilmiş olabilir (200.000 satır), ayrıntı veri/islenmis/kore_db_inceleme.md içinde.

## Arayüzde gömülü yazılımlar
- pdf.js 4.10.38 (Mozilla, Apache-2.0): PDF okuma.
- tesseract.js-core 6.1.2 (Apache-2.0) ve Türkçe dil verisi `@tesseract.js-data/tur` 4.0.0_best_int (Tesseract, Apache-2.0): taranmış sayfada yazı tanıma. `demo/index.html` içine gömülüdür, internete çıkmaz.

## Kil formülü ve kil verisi (Faz 6)
- Mbarak, W. K., Cinicioglu, E. N., Cinicioglu, O. (2020). SPT based determination of undrained shear strength: Regression models and machine learning. Frontiers of Structural and Civil Engineering 14(1), 185-198. DOI: 10.1007/s11709-019-0591-x
- Kullanım: `kod/kil_hesabi.py` içinde "Türkiye" formülü, cu = 32,639 + 2,771 × N60 (basit doğrusal regresyon). Katsayılar ekip planından alındı, makaleden ayrıca okunmadı.
- Veri: Khalid, W., Cinicioglu, E. N., Cinicioglu, O. (2018). Undrained shear strength, SPT, water content, Atterberg limits-2018. Mendeley Data v1, DOI 10.17632/yhg2zmxyzm.1, CC BY 4.0.
- Dönüştürme: `veri/kil_mbarak_uret.py` → `veri/islenmis/kil_mbarak.csv` (230 satır, 6 PDF sayfası; her satırda PI = LL − PL tutuyor). PDF repoya girmez.
- Gözlenen aralıklar: N60 1–53, cu 8–353 kPa, PI 7–80, su içeriği %9–96. Ekip planında cu 8–200 ve N60 1–50 yazıyordu; veride cu > 200 olan 16 satır ve N60 = 53 olan 1 satır var, değiştirilmeden bırakıldı. Birebir aynı 2 satır çifti var, aynı kata konur.
- Gözle kontrol: rastgele 20 satır (tohum 481) PDF ile karşılaştırıldı, hepsi doğru (Ceren, 2027-01-01).
