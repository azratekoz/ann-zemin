# ann-zemin: Yapay sinir ağlarıyla zemin taşıma gücü ve temel tipi tahmini

CENG 481 dönem projesi. Ekip: Azra Teköz, Ceren Candemir, Beren Kıvraksal.

SPT ve zemin verisinden nihai taşıma gücü (qu) ve temel tipi tahmin edilir. **Bu bir ders çalışmasıdır; geoteknik etüdün veya mühendis hesabının yerine geçmez.**

## Yöntem

1. **Ağ 1:** SPT ve zemin bilgisinden iri zeminde φ, ince zeminde cu (Taipei, 580 SPT numunesi).
2. **Ağ 2:** φ, γ, B, D, L/B'den qu (116 gerçek sığ temel deneyi).
3. **Temel tipi:** qa = qu/3. qa ≥ 100 kPa yeterli, 50–100 kPa radye, < 50 kPa kazıklı; yeraltı suyu temel tabanının üstündeyse en az radye.
4. **Ankara vakası:** iki sondaj (SK-1, SK-2), yalnız test.

## Başlıca sonuçlar

- qu'da sinir ağı Terzaghi formülünü geçemedi (tüm veride ortanca yüzde hata %34,2'ye karşı %16,4).
- Temel tipinde de Terzaghi + kural, MLP sınıflandırıcıdan iyidir (makro F1 0,85'e karşı 0,55).
- φ ve cu etiketleri ölçüm değildir; korelasyonla üretilip gürültü eklenmiştir.
- Ankara için doğruluk ölçülemez; oturma ve sıvılaşma hesabı yoktur.

Tablolar: [`sonuclar/baseline_ozet.md`](sonuclar/baseline_ozet.md), [`sonuclar/mlp_ozet.md`](sonuclar/mlp_ozet.md).

## Kurulum

Sonuçlar Python 3.13 ile üretildi. Depo kökünde:

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Tüm bağımlılıkların sabit sürümleri `requirements-lock.txt` dosyasındadır.

## Çalıştırma

```bash
# testler
for t in kod/test_*.py; do python "$t"; done

# veri dosyasını şemaya karşı denetleme
python veri/dogrula.py veri/islenmis/asama1_etiketli.csv

# örnek: özet tablo ve Ankara vakası
python kod/ozet_baseline.py
python kod/deney_ankara.py
```

Her betiğin başındaki açıklamada ne yaptığı ve nasıl çalıştırıldığı yazar. Deney betikleri `sonuclar/` altındaki dosyaların üzerine yazar. Farklı kütüphane sürümlerinde sayılar (özellikle Random Forest) az da olsa değişebilir.

## Arayüz (demo)

`demo/index.html` dosyasını tarayıcıda açmak yeterlidir (çift tıklayın); kurulum veya sunucu gerekmez. Ağların ağırlıkları sayfanın içindedir.

1. **Yükle:** zemin raporunu bırakın (metinli veya taranmış PDF, Word .docx, tablo resmi), hazır örneklerden birini seçin (Ankara SK-1/SK-2, Taipei), tabloyu yapıştırın veya değerleri elle girin.
2. **Kontrol et:** okunan değerleri, kat sayısını/bina yükünü ve temel derinliğini raporla karşılaştırıp onaylayın. Satırı açınca rapordaki kesit görünür.
3. **Sonuç:** qa, temel tipi önerisi ve raporda yazan oturma/sıvılaşma uyarıları.
4. **Çıktı raporu:** yazdırılabilir tek sayfa.

Dosya yalnız tarayıcıda okunur, hiçbir yere gönderilmez. Taranmış raporda sayfa sayısına göre birkaç dakika sürebilir. Okuma dört gerçek raporla denendi (`rapor/faz6_okuma.md`); el yazısı, silik veya çizgisiz tablolar okunmayabilir. Arayüz oturma ve sıvılaşma hesabı yapmaz.

Sayfadaki ağırlıkları yeniden üretmek için (dosyanın üzerine yazar):

```bash
python kod/demo_disa_aktar.py
```

## Klasörler

| Yol | İçerik |
|---|---|
| `kod/` | Modeller (NumPy ve PyTorch MLP), formüller, deneyler, testler |
| `veri/islenmis/` | İşlenmiş veriler ve her adımın kontrol notu (`kontrol_*.md`) |
| `veri/ham/` | Ham dosyalar; git'e girmez |
| `demo/` | Tarayıcıda çalışan arayüz (`index.html`) |
| `sonuclar/` | Sonuç tabloları ve grafikler |
| `rapor/` | Rapor metinleri |
| `veri_sozlugu.md` | Sütunlar, birimler ve ekip kararları |
| `ATIF.md` | Veri kaynakları ve atıflar |
