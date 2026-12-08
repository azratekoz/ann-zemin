# Kore jeoteknik verisi incelemesi

## Kaynak
- Dosya: Arazi, Altyapı ve Ulaştırma Bakanlığı (국토교통부), Zemin Bilgileri, Standart Penetrasyon Testi Bilgileri (20250831)
- Portal: data.go.kr, veri no 15148686
- Lisans: ücretsiz, kullanım kapsamında sınır yok (sayfaya göre)
- İndirme tarihi: 2026-12-08
- Not: Bu dosya Azra'nın bahsettiği SQL dump'ı değil, portaldan indirilen ayrı bir CSV.

## İçerik
- Dosya: 199.999 veri satırı (başlıkla 200.000), 6 sütun, kodlama cp949
- 591 proje, 16.910 sondaj
- Sütunlar: proje kodu, proje adı, test derinliği (m), sondaj kodu, penetrasyon derinliği (cm), darbe sayısı
- Test derinliği 0–166,5; penetrasyon derinliği 0–3030; darbe sayısı 0–530

## Sorunlar
- Satır sayısı sayfadaki değerden (1.048.575) çok az. Dosya B0639 projesinin ortasında bitiyor, büyük ihtimalle kesilmiş.
- Darbe sayısı 50'de takılı satırlar çok (medyan 45, 3. çeyrek 50). Penetrasyon derinliği 30 cm'den küçük olanlarda N için dönüşüm kuralı gerekli (karar bekliyor).
- Aykırı değerler (penetrasyon 3030, darbe 530) muhtemelen giriş hatası.
- Zemin sınıfı, yeraltı suyu, laboratuvar sütunu yok.

## Karar
Beklemede. Bu dosya SPT için derinlik ve darbe sayısı veriyor ama zemin bilgisine bağlanmıyor. Portalın zemin/tabaka tablosu bulunup sondaj koduyla eşleşirse kullanılabilir, aksi halde "kullanılamaz".