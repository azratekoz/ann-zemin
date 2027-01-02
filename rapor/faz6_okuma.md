# Faz 6: rapor okuma (arayüz) ve ilk sonuçlar

Sayfa (`demo/index.html`) artık şunları okur: metinli PDF, taranmış PDF, Word (.docx), sondaj logu PDF'i, tablo resmi.
Ağlar yeniden eğitilmedi; yalnız okuma ve karar kuralı eklendi.

## Nasıl okur
1. Raporun metninde SPT tablosu varsa oradan alır.
2. Yoksa sayfalardaki çizgili tabloları kendi bulur, her hücreyi en az iki kez okur.
3. Denetim: 2. darbe + 3. darbe = N. Derinlik artmalı ve düzenli olmalı. Tutmayan satır işaretlenir.
4. Aynı tablo raporda iki kez varsa karşılaştırır.
5. Metinden kat sayısı, bina yükü, temel derinliği, su, oturma ve sıvılaşma bilgisini arar.

## Raporda bulunamayan bilgi
Kontrol ekranında hiçbir kutu boş gelmez; her kutunun yanında kaynağı yazar ve değer değiştirilebilir. Sıra: rapor metni,
rapordaki hesap resimleri, sonra varsayım:
- Kat sayısı: 4. Bina yükü: kat × 12,5 kPa.
- Temel derinliği: bodrum sayısı × 3 m (raporda derinlik aralığı varsa onun içinde); bodrum yoksa 0,5 m.
- Yeraltı suyu: temel tabanında.
- Zemin türü: iri ve ince ayrı hesaplanır, düşük qa alınır.
- Derinliği veya N'si okunamayan satır hesaba katılmaz, sonuç "güvenilir değil" diye işaretlenir.

Bodrum × 3 m, su ve zemin türü varsayımları ekip onayı bekliyor. Kat sayısına göre çok küçük veya büyük yükte sayfa uyarır.

## Sonuç (geliştirirken kullanılan raporlar)
| Rapor | Tür | Satır | N doğru | Zemin doğru | Sessiz hata |
|---|---|---|---|---|---|
| Rapor-A | metinli PDF | 32/32 | 32 | 32 | 0 |
| Rapor-B | sondaj logu PDF | 16/16 | 16 | 16 | 0 |
| Rapor-C | Word, tablolar resim | 50/50 | 50 | 50 | 0 |
| Rapor-D | taranmış, 129 sayfa | 48/48 | 48 | 48 | 0 |

Doğru değerler raporlardan gözle okundu. **Bu sonuç iyimserdir:** okuma kuralları bu dört rapora bakılarak yazıldı.
Gerçek başarı, hiç görülmemiş raporlarla (gizli test) ölçülmelidir.

Rapor-D'nin iki SPT sayfası bilerek bozuldu (eğik, bulanık, soluk, gürültülü; 12 deneme, 288 satır): 277 satır doğru,
sessiz hata 0. Çok düşük çözünürlükte satır kaybı oluyor.

Karar kuralı 3000 rastgele sondajda `kod/temel_tipi.py` ile karşılaştırıldı: fark yok.

## Açık sorunlar
- Ağ 1 killi zeminde en çok N = 21 gördü. Daha sert kilde qa yaklaşık 320 kPa'da takılıyor, N = 30 ile N = 50 aynı çıkıyor.
  Rapor-D'de bu yüzden "kazıklı" (qa 319, yük 332 kPa) diyor; raporun kendi önerisi radye.
- Rapor-C'de sayfa "yeterli" (en düşük qa 253 kPa) diyor; raporun kendi değeri 167 kPa aynı kurala konursa radye çıkıyor.
- Sayfa iki durumda da uyarı gösterir. Eğitim aralığı dışında öneri verilip verilmeyeceğine ekip karar vermeli.
