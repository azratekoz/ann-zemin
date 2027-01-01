# Kontrol notu: Ağ 1 ve Ağ 2 öğrenme eğrisi tanısı (5E)

Betik: `kod/tani_egriler.py`. Çıktı: `sonuclar/mlp_tani.csv` (sütun `ag`, `gorev`, `kaynak`).
Girdi: Ağ 2 için Kişi 1'in `mlp_ag2_{5b,5c,5d}_kayip.csv.gz`, Ağ 1 için Kişi 2'nin
`mlp_ag1_{5b,5c,5d}_{phi_tumu,cu}_kayip.csv.gz` dosyaları (500 epoch'a kadar eğitim ve iç doğrulama kaybı).
Yeni eğitim yapılmadı. Ayar başına 25 koşu (5 kat × 5 tohum). İki ağ aynı kurallarla ve eşiklerle etiketlendi.

## Kurallar (bu sırayla, ilk tutan etiket)

1. **kararsız:** kayıp sonsuz/NaN ya da eğitim kaybı bir epoch'ta hem >1,5 kat hem >0,1 mutlak artmış epoch sayısı ≥ 3.
2. **eksik:** son eğitim kaybı > 0,25. Kayıplar ölçekli birimdedir; ortalamayı tahmin eden modelde kayıp 0,5 (sıfır ilklendirmeli ağlar 0,50 verir).
3. **aşırı:** son doğrulama kaybı > 1,25 × en düşük doğrulama kaybı.
4. **iyi:** diğerleri.

5B "aralik" deneyi (öğrenme oranı her epoch artar) eğitim koşusu olmadığı için iki ağda da tanıya girmedi.
Kayıplar ölçekli birimdedir ve ağlar/görevler arasında karşılaştırılamaz (Kişi 2'nin notu); kurallar her ağda aynı eşikle uygulandı.

## Eşikler sonuçlar görüldükten sonra seçildi

- 0,25 ve 1,25 eşikleri önceden kilitlenmedi; Ağ 2 özet tabloları görüldükten sonra seçildi, Ağ 1'e aynen uygulandı.
- İlk denemede kararsızlık yalnız oranla (>1,5 kat) tanımlandı ve mini-batch gürültüsünü de sıçrama saydı
  (Adam η=0,01 25/25 "kararsız" çıktı). `tanh 32-32` için 25 koşuda en büyük mutlak artış 0,0032–0,0561 olduğundan
  0,1 mutlak eşiği eklendi. Bu eşik de gözlemden sonra seçildi.

## Sonuç

**Ağ 2 (qu):** η=0,1 satırlarında kararsız koşular var (gd 1, sgd 9, momentum 4, adam 7 / 25). Eksik: gd η=1e-4 (25/25),
gd η=1e-3 (6), sgd η=1e-4 (15), `sifir relu 16-16` (25/25). 5C ve 5D ayarlarında durdurmasız 500 epoch'ta çoğu koşu "aşırı".

**Ağ 1 (phi_tumu, cu):**
- 5B: η=0,1'de kararsız koşular çok (phi: sgd 12, momentum 19, adam 22; cu: gd 1, sgd 9, momentum 4, adam 3).
  gd η=1e-4 iki görevde de 25/25 eksik. Adam η=0,01 iki görevde 24/25 aşırı.
- 5C: A girdi setinde mimarilerin çoğu 19–25/25 "aşırı"; B setinde "iyi" 13–21/25.
  `sifir relu 16-16` iki görevde de 25/25 eksik.
- 5D: erken durdurma "iyi" sayısını artırıyor (phi `tanh 8`: yok 3 → s=20 için 16 iyi; cu `tanh 8`: 5 → 21).
  `relu 32-32` + dropout 0,5 phi'de 10, cu'da 3 koşuyu "kararsız" yaptı; bunun gerçek kararsızlık mı yoksa dropout gürültüsünün
  eğitim kaybında yarattığı sıçrama mı olduğu **bu notta ayırt edilmedi**.
- 5D "yok" satırları 5C A seti satırlarıyla aynı sayıları verir (iç tutarlılık).

## Sınırlılıklar

- "Aşırı" etiketi durdurmasız 500 epoch eğrisi içindir; erken durdurmalı gerçek değerlendirmedeki modeller için geçerli değildir.
  Erken durdurma satırlarında eğri durma epoch'unda biter, etiket o noktaya göre verilir.
- Ağ 1'de iç doğrulama küçük ve gürültülü (yaklaşık 2 saha, 23–34 satır); "aşırı" etiketi bu yüzden oynaktır.
- Ağ 1 etiketleri ölçüm değil, korelasyon + gürültüyle üretilmiş zayıf etiketlerdir (Kişi 2'nin notu); eğri tanısı formülün öğrenilişini gösterir.
- **Gürültü tabanı ve `taban_alti` (2027-01-01'de dolduruldu):** taban, her koşunun iç eğitim satırlarından
  0,5 × σ² / var(hedef) olarak hesaplanır (σ: `s2_s3_etiket.py`'de etikete eklenen gürültü, φ için 1,5°, ln(cu) için 0,15).
  Koşuların ortalama tabanı phi_tumu 0,0413 (0,0270–0,0664), cu 0,0171 (0,0141–0,0210). Daha önce sözlü bildirilen
  0,044 ve 0,018 bu değerlere yakındır ama aynı değildir. `taban_alti`, son eğitim kaybı kendi tabanının altında kalan
  koşu sayısıdır; yalnız Ağ 1 için doludur (Ağ 2'nin hedefi ölçümdür, eklenmiş gürültü yoktur).
- `taban_alti` kaba bir ezberleme göstergesidir: taban beklenen değerdir, tek tek örneklemlerde gürültü daha küçük
  ya da büyük olabilir. Dropout'lu ayarlarda eğitim kaybı dropout gürültüsünü de içerebileceği için 0 çıkması
  "ezber yok" demek değildir.
- Eşikler yukarıda belirtildiği gibi sonradan seçildi.

## Ortam

Yerel: Python 3.13.9, numpy 2.5.5, pandas 3.1.1, macOS (arm64). Yalnız okuma ve özetleme; eğitim yok.
