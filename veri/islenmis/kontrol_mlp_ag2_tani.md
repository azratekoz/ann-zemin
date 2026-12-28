# Kontrol notu: Ağ 2 öğrenme eğrisi tanısı (5E)

Betik: `kod/tani_egriler_ag2.py`. Girdi: Ceren'in `sonuclar/mlp_ag2_{5b,5c,5d}_kayip.csv.gz` dosyaları
(500 epoch'a kadar eğitim ve iç doğrulama kaybı). Çıktı: `sonuclar/mlp_ag2_tani.csv`.
Yeni eğitim yapılmadı; yalnız mevcut eğriler okundu (yerel, saniyeler).
Toplam 1450 eğri; ayar başına 25 koşu (5 kat × 5 tohum).

## Kurallar (bu sırayla, ilk tutan etiket)

1. **kararsız:** kayıp sonsuz/NaN ya da eğitim kaybı bir epoch'ta hem >1,5 kat hem >0,1 mutlak artmış epoch sayısı ≥ 3.
2. **eksik:** son eğitim kaybı > 0,25 (hedef standartlaştırıldığı için 1,0 = ortalamayı tahmin eden model).
3. **aşırı:** son doğrulama kaybı > 1,25 × en düşük doğrulama kaybı.
4. **iyi:** diğerleri.

## Eşikler sonuçlar görüldükten sonra seçildi

- 0,25 ve 1,25 eşikleri önceden kilitlenmedi; özet tablolar görüldükten sonra seçildi.
- İlk denemede kararsızlık yalnız oranla (>1,5 kat) tanımlandı. Bu, kayıp ~0,002 iken 0,003'e çıkan mini-batch
  gürültüsünü de sıçrama saydı ve Ceren'in sabit Adam η=0,01 ayarını 25/25 "kararsız" yaptı.
  `tanh 32-32` için 25 koşuda en büyük mutlak artış 0,0032–0,0561 idi. Bu nedenle 0,1 mutlak eşiği eklendi.
  Eşik bu gözlemden sonra seçildi; başka bir değer sonucu değiştirebilir.

## Sonuç

- **Gerçek ıraksama doğru yakalandı:** 5B `aralik` satırları (gd, sgd, momentum, adam) 25/25 kararsız; kayıplar 1e54 ve üstüne çıkıyor.
- **η=0,1:** gd 1, sgd 9, momentum 4, adam 7 koşuda kararsız (25 koşudan).
- **Eksik:** gd η=1e-4 (25/25), gd η=1e-3 (6), sgd η=1e-4 (15) ve `sifir relu 16-16` (25/25, sıfır ilklendirme öğrenmiyor).
- **Aşırı öğrenme yaygın:** 500 epoch durdurmasız eğitimde 5C ve 5D ayarlarının çoğunda koşuların büyük kısmı "aşırı" (ayrıntı `mlp_ag2_tani.csv`).
  Bu, Ceren'in erken durdurmasının (sabır 50) gerekçesiyle uyumlu.

## Sınırlılıklar

- "Aşırı" etiketi durdurmasız 500 epoch eğrisi içindir. Gerçek değerlendirmede erken durdurma kullanıldığı için nihai modellerin aşırı öğrendiği anlamına gelmez.
- Eğriler iç doğrulama (eğitim satırlarının ~%20'si) üzerinden; dış test katı değil.
- Erken durdurma ayarlarında eğri durma epoch'unda biter; etiket o noktaya göre verilir.
- Ağ 1 eğrileri bu notta yok (Azra'nın çıktıları gerekir).
- Eşikler yukarıda belirtildiği gibi sonradan seçildi.

## Ortam

Yerel: Python 3.13.9, numpy 2.5.5, pandas 3.1.1, macOS (arm64). Yalnız okuma ve özetleme; eğitim yok.
