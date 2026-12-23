# Kontrol notu: S2 ve S3, φ ve cu etiketi (Faz 3, Kişi 3)

Betik: `kod/s2_s3_etiket.py`. Girdi: `veri/islenmis/asama1_hazir.csv` (580 satır).
Çıktı: `veri/islenmis/asama1_etiketli.csv` (580 satır, 30 sütun = girdinin 26 sütunu + `phi_deg`, `cu_kpa`, `etiket_yontemi`, `phi_aralik_disi`).
Fonksiyonlar: `kod/korelasyon.py`, birim testleri: `kod/test_korelasyon.py` (6/6 geçiyor).

## Yöntem

- **S2 (iri daneli, USCS ilk harf G veya S):** φ = √(20·N1,70) + 20 + gürültü. Hatanaka ve Uchida (1996), Soils and Foundations 36(4), 1–9, DOI 10.3208/sandf.36.4_1. N1,70 = `n1_70` (Kişi 1, referans gerilme 98 kPa, enerji oranı %70, N en çok 50).
- **S3 (ince daneli, USCS ilk harf M veya C):** cu = f1(PI) · N60 · exp(gürültü). Stroud (1974).
- **f1(PI):** PI = 15 için 5,5 ve PI = 50 için 4,5 kPa (Stroud 1989 önerisi, ikincil bir kaynaktan), arası doğrusal interpolasyon, dışı uç değerde sabit. f1 değerleri ikinci bir derlemede de aynı bulundu (Stroud 1989 önerisi); orijinal 1974 grafiği doğrudan görülmedi. Stroud'un aşırı konsolide killer için geliştirdiği ve f1'in genelde 4–7 kPa arasında değiştiği belirtilir. İki nokta arasındaki interpolasyon bir karardır, kaynaktan okunmuş bir eğri değildir.
- **Gürültü (öneri değerleri, korelasyonların yayınlanan saçılımına göre ayarlanmadı):** φ için normal dağılım σ = 1,5°; cu için ln-normal σ = 0,15. Tohum 42, tek `numpy.random.default_rng`, her satır için bir φ ve bir cu çekimi (satır sırası sabit).
- **USCS boş 10 satır** etiketsiz kalır (`phi_deg`, `cu_kpa`, `etiket_yontemi` boş).
- Gerçek satırların hiçbir sütunu değişmedi. `iri_ince` ile USCS ilk harfi çelişmiyor (betik bunu doğrular).

## Sayılar

| | Değer |
|---|---|
| İri satır (S2) | 153 |
| İnce satır (S3) | 417 |
| Etiketsiz (USCS boş) | 10 |
| φ (derece) | min 24,08, medyan 33,18, maks 60,55 |
| `phi_aralik_disi = 1` (32–44,8° dışı) | 58 (bunlardan 1'i φ > 60) |
| cu (kPa) | min 0,00, medyan 20,71, maks 153,20 |
| cu = 0 olan satır | 10 |
| Spearman, φ ~ N1,70 (iri) | 0,921 |
| Spearman, cu ~ N60 (ince) | 0,979 |

## Tekrarlanabilirlik

Betik iki kez çalıştırıldı, `asama1_etiketli.csv`'nin MD5'i aynı (`46fc7e73f60f3382dde052b8a89e8753`).
`python veri/dogrula.py veri/islenmis/asama1_etiketli.csv`: GEÇTİ (0 hata, 0 uyarı). Şema aralığı gevşetildi: `phi_deg` üst sınırı 60 → 65 (bir satırda φ = 60,55°). Değer kırpılmadı.

## Sınırlamalar ve açık noktalar

- **φ kırpılmadı.** 58 iri satır 32–44,8° dışında ve `phi_aralik_disi = 1` ile işaretli; bu aralık dışındaki sentetik satırlar gerçek + sentetik deneyinde kullanılmaz. Roadmap'in "yaklaşık 25–45°" beklentisinin dışında kalan uçlar (min 24,08, maks 60,55) buradan gelir.
- **cu = 0 (10 satır):** N60 = 0 olan numuneler, f1 · 0 = 0. Fiziksel olarak makul değil. Etiket olduğu gibi bırakıldı, ama Kişi 2 (S4) `qu_terzaghi_ince`'de cu = 0 olan satırlarda qu'nun yalnız γ·D terimine indiğini bilmeli. Bu 10 satır S4'ten dışlandı (kontrol_s1_s4.md).
- **Stroud sert, aşırı konsolide killer için geliştirildi;** Taipei yumuşak alüvyal kil ağırlıklı. cu etiketi bu yüzden zayıf etikettir.
- **Hatanaka–Uchida yalnız iri daneli zeminler içindir.** Taipei'nin iri satırlarında (çoğunlukla SM) gerçek φ ölçümü yok, doğrulanmadı.
- **Gürültü ölçeği ayarlanmadı.** σ değerleri öneridir, φ ve cu'nun gerçek saçılımına karşı kalibre edilmedi.
- Her iki etiket de **zayıf etiket**tir ve raporda öyle yazılmalıdır.