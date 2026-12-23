# Kontrol notu: ortak şema ve doğrulama (Faz 2, Kişi 3)

Tarih: 2026-12-20. Şema: `veri/ortak_sema.py`. Doğrulayıcı: `veri/dogrula.py`
(`python veri/dogrula.py DOSYA.csv`, tablo sütun adlarından otomatik tanınır).

## 1. Doğrulama sonuçları

| Dosya | Tablo | Satır | Sonuç |
|---|---|---|---|
| `asama1_taipei.csv` | A | 580 | KALDI (1 hata) |
| `ankara_test.csv` | A | 32 | GEÇTİ |
| `asama2_sig_temel.csv` | B | 116 | GEÇTİ |
| `kazik_zenodo.csv` | KAZIK | 168 | GEÇTİ |

## 2. Açık bulgular

- **Taipei, `uscs` = `CML` (satır 239, `TPE_HJ_HJ0001_14`).** Standart USCS
  sembolü değil. Satırda PI = 2, kum 40 / silt 44 / kil 16, `iri_ince` = ince.
  `ML` mi `CL-ML` mi olduğu kesin değil (`CL-ML` normalde PI 4–7 ister), bu yüzden
  tahminle düzeltilmedi. Taipei'nin sahibi (Kişi 1) kaynağa bakıp karar verecek.
  Düzelene kadar `dogrula.py` bu dosyada hata verir, şema kasten gevşetilmedi.
- **Tablo B, `kaynak_yayin` = `Cerato and Lutenegger2007`** (boşluk eksik). Doğrulamayı
  etkilemez, yalnız yazım. Fold ataması bu etikete göre yapıldığı için sessizce
  değiştirilmedi.
- **Zenodo `Qu` birimi doğrulanamadı.** Zenodo sayfası birim vermiyor, makalenin
  (Gomes ve ark., Soils and Rocks 44(4), 2021) sayfasında yalnız özet var.
  Özet "165 yük testi" diyor, dosyada 168 satır var, aradaki fark açıklanamadı.
  Tam metin PDF'inden bakılacak. O zamana kadar birim "muhtemelen kN".

## 3. Kazık tablosu kararları (`veri/kazik_uret.py`)

- SPT: Décourt–Quaresma (`Dq`) sütunları alındı. `SPT_L_Mey/Av/Tx` birbirinin aynısı,
  `SPT_P_*` dört yöntemde farklı. Yöntem tahminleri (`Dq, Mey, Av, Tx`) model girdisi olamaz.
- Zemin: etiketin ilk kelimesi ana bileşen sayıldı. `Argila…` ve `Silte…` → `ince`,
  `Areia…` → `iri`. 14 etiketin hepsi eşleşti, boş kalan yok. `Silte Arenoso` gibi
  karışık sınıflar ana bileşene göre `ince` oldu (basitleştirme).
- Birimler: `D` değerleri 15–70 olduğu için santimetre sayıldı ve 100'e bölünüp
  `D_m` yapıldı. `L` 3,3–39,9 m. Bu çıkarım verinin aralığından, makaleden doğrulanmadı.
- `id` = `kazik_001`…`kazik_168` (`N_pile` numarasından), `sentetik` = 0.

## 4. Şema kararları

- Sütun adları ve birimler yol haritasındaki Tablo A/B ile aynı.
- Aralıklar verinin gerçek min/max değerlerine pay bırakılarak seçildi. `B_m` alt sınırı
  0,01: gerçek 116 deneyde 0,03 m'ye kadar inen küçük model deneyleri var, Faz 3'ün
  sentetik B aralığı (0,3–3,0) bunun içinde kalır.
- Ankara'da `kum/silt/kil/enerji_orani_pct` ve `fold` tamamen boş, `spt_n`'de 3 boş
  satır var. Bu beklenen durum, hata sayılmaz.
- `*_eksik` bayrakları ile boş hücrelerin uyumu uyarı olarak denetlenir, üç dosyada da uyarı çıkmadı.
- `sentetik` Faz 2'de 0 olmalıdır. Faz 3 çıktıları için `--sentetik-izinli` bayrağı var.