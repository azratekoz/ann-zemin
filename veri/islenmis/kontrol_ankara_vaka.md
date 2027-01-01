# Kontrol notu: Ankara vakası (SK-1, SK-2)

Betik: `kod/deney_ankara.py`. Çıktılar: `sonuclar/ankara_satir.csv`, `ankara_karar.csv`, `ankara.png`.
32 satır, yalnız test. **Doğruluk ölçülmez:** Ankara'da ölçülmüş qu ve temel tipi yok.

## Sonuçlar görülmeden sabitlenen seçimler

- Referans temel: kare, B = 1 m, D = 0,5 m (gerçek bina temeli değil; 116 deneyin aralığında). B = 0,5 ve 2 m de denendi.
- Enerji oranı %60 (logda yok); refü satırlarında N = 50.
- γ 28 satırda, PI 20 satırda dolduruldu (kural betiğin başında).
- İri satır: Ağ 1 φ → Terzaghi. İnce satır: Ağ 1 cu → cu formülü. Ağ 2 yalnız karşılaştırma için.
- Sondaj kararı: derinlik ≤ 6 m'deki en düşük qu (sondaj başına 3 satır).

## Sonuç

| sondaj | en zayıf katman | qu (kPa) | qa = qu/3 (kPa) | Karar 3 |
|---|---|---|---|---|
| SK-1 | 1,5 m, CI | 644 | 215 | yeterli |
| SK-2 | 5,5 m, GC | 407 | 136 | yeterli |

- B = 0,5 ve 2 m'de de ikisi "yeterli". SK-2, B = 0,5 m'de sınıra yakın (qa 104; 5 tohumun 3'ü yeterli).
- 6 m'den derinde SK-1 12 m (N = 4) "radye" bandında; yüzeysel temel kararına girmez.

## Laboratuvar cu ile karşılaştırma (yalnız 4 numune)

| numune | zemin | ölçülen cu_uu (kPa) | Ağ 1 cu (kPa) |
|---|---|---|---|
| SK-1 3,5 m | CI | 64,7 | 91,5 |
| SK-1 6,5 m | CI | 69,6 | 48,5 |
| SK-2 5,5 m | GC | 43,1 | 43,9 |
| SK-2 10,5 m | GC | 39,2 | 56,7 |

Ortalama mutlak fark yaklaşık 17 kPa (%30). Hata iki yönde de var; 4 numuneden genelleme yapılmaz.
İki numune killi çakıldır (GC), oysa cu ağı ince zeminlerle eğitildi.

SK-2 5,5 m'de Terzaghi yerine ölçülen cu = 43,1 ile formül kullanılırsa qu ≈ 329, qa ≈ 110: yine "yeterli", ama sınıra yakın.
(Bu kontrol sonuç görüldükten sonra eklendi.)

## Sınırlar

- Yalnız taşıma gücüne bakılır; **oturma hesabı yok**. Killi zeminde "yeterli" tek başına temel seçimi değildir.
- Ağ 1 Taipei'nin zayıf etiketleriyle (korelasyon) eğitildi; Ankara kili ve çakılı farklı zeminlerdir.
- Ağ 2 için 16 iri satırın hepsinde γ eğitim aralığının (en çok 17,2) dışında.
- Terzaghi yüksek φ'de çok hızlı büyür; derin çakıllarda 3000 kPa üstü değerler güvenilir sayılmaz.
- Zemin raporunun taşıma gücü değerleriyle karşılaştırma birebir değildir (aşağıda).

## Zemin raporuyla karşılaştırma (sonuçlar görüldükten sonra eklendi)

Kaynak: 63049 Ada 1-3 Parsel sondaja dayalı ön zemin raporu (Şubat 2015), Bölüm 3.2, 4.2.2 ve 5. Dosya git'e girmez (`veri/ham/ankara/`).

| nokta | rapor qem (kg/cm²) | rapor (kPa) | rapor B / derinlik (m) | bu çalışma qa (kPa) |
|---|---|---|---|---|
| SK-1 3,0-3,5 m | 1,04 | 102 | 30 / 3 | 229 (3,5 m satırı) |
| SK-1 6,0-6,5 m | 1,33 | 130 | 30 / 6 | 123 (6,5 m satırı) |
| SK-2 5,0-5,5 m | 1,15 | 113 | 20 / 5 | 136 (5,5 m satırı) |
| SK-2 10,0-10,5 m | 1,57 | 154 | 20 / 10 | 151 (10,5 m satırı) |

1 kg/cm² = 98,07 kPa. Rapor değerleri su düzeltmesi uygulanmış hâlidir.

- Raporun dört değeri de 100 kPa'nın üstündedir; Karar 3 eşiğine göre taşıma gücü açısından "yeterli" bandındadır.
- Rapor B = 20-30 m, üç eksenli deneyden c ve φ (5-9°) ile Terzaghi kullanır. Bu çalışma B = 1 m, D = 0,5 m ve Ağ 1 tahminlerini kullanır. Yakın çıkan değerler doğruluk kanıtı sayılmaz.
- Rapor tek bir temel tipi seçmez.
- Rapor, sıkışabilir tabaka 5 m alındığında 1 ve 2 kg/cm² basınç artışı için 8,2 ve 14,2 cm oturma hesaplar (sınır 7,5 cm); 0,5 kg/cm² artışta oturmayı kabul edilebilir bulur.
- Rapor sıvılaşmayı "muhtemel" görür; önlemler arasında kazıklı ve radye temel de sayılır.

Ortam: Python 3.13.18, numpy 2.5.5, pandas 3.1.1, scikit-learn 1.9.1, Linux x86_64. Colab'da değil.
