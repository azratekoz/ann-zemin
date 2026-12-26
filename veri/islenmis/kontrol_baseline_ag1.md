# Kontrol notu: Ağ 1 baseline (Faz 4, Kişi 2)

Betik: `kod/baseline_ag1.py`, testi: `kod/test_baseline_ag1.py`. Girdi: `veri/islenmis/asama1_etiketli.csv` (Taipei, 580 satır). Çıktı: `sonuclar/baseline_ag1.csv` ve `sonuclar/baseline_ag1_kat.csv`.

## Amaç ve kapsam

Ağ 1, SPT ve zemin bilgisinden iri daneli zeminde φ (`phi_deg`), ince daneli zeminde cu (`cu_kpa`) tahmin eder. Bu not, Faz 5'teki MLP'nin karşılaştırılacağı basit modellerin sonuçlarını verir. Yalnız Taipei verisi kullanıldı.

## Veri

| Görev | Hedef | Satır | Filtre (hepsinde `test_mi` = 0) |
|---|---|---|---|
| phi_tumu | φ (derece) | 153 | iri, `phi_deg` dolu |
| phi_aralik_ici | φ (derece) | 95 | phi_tumu içinde `phi_aralik_disi` = 0 (φ 32–44,8°) |
| cu | cu (kPa) | 407 | ince, `cu_kpa` > 0 |

- cu = 0 olan 10 satır (hepsi GS sahasında, kat 3) dışarıda: ln(cu) ve MdAPE bu satırlarda tanımsız.
- Etiketler ölçüm değildir: φ Hatanaka-Uchida, cu Stroud korelasyonundan gürültü eklenerek üretildi (`kontrol_s2_s3.md`).

## Yöntem

- **A seti (ham):** `spt_n`, `derinlik_m`, `yasu_derinligi_m`, `gama_kullanilan`, `pi`.
- **B seti (türetilmiş):** φ için `n1_70`; cu için `n60` ve `pi`. Bunlar etiketi üreten formülün kendi girdileridir. B'deki yüksek skor bu yüzden başarı değil, üst sınır referansıdır.
- **Formül:** `kod/korelasyon.py`'deki gürültüsüz korelasyonun etikete karşı hatası, eğitim yok. Kalan hata etikete eklenen gürültüdür.
- Modeller: Ridge, Random Forest (RF), Gradient Boosting (GB). Hiperparametre ayarı yok (scikit-learn varsayılanları). Tohumlar 42–46.
- Katlar: dosyadaki `fold` (saha bazlı 5 kat, bir saha yalnız tek katta). Ölçekleyici yalnız eğitim katında öğrenilir.
- cu için modeller ln(cu) öğrenir, metrikler kPa'ya çevrildikten sonra hesaplanır. φ için hedef derecedir.
- Metrikler kat dışı tahminler birleştirilerek her tohum için hesaplanır.

## Sonuçlar (5 tohum, ortalama ± standart sapma)

RMSE birimi φ için derece, cu için kPa. Formül satırında rastgelelik yoktur.

| Görev | Girdi seti | Model | n | MdAPE % | RMSE | R² |
|---|---|---|---|---|---|---|
| phi_tumu | – | Formül | 153 | 3,06 | 1,57 | 0,92 |
| phi_tumu | A | Ridge | 153 | 3,91 ± 0,00 | 2,89 ± 0,00 | 0,72 ± 0,00 |
| phi_tumu | A | RF | 153 | 4,24 ± 0,19 | 2,86 ± 0,05 | 0,72 ± 0,01 |
| phi_tumu | A | GB | 153 | 4,69 ± 0,04 | 2,37 ± 0,05 | 0,81 ± 0,01 |
| phi_tumu | B | Ridge | 153 | 4,05 ± 0,00 | 2,28 ± 0,00 | 0,82 ± 0,00 |
| phi_tumu | B | RF | 153 | 3,89 ± 0,08 | 1,97 ± 0,02 | 0,87 ± 0,00 |
| phi_tumu | B | GB | 153 | 3,50 ± 0,00 | 1,91 ± 0,00 | 0,88 ± 0,00 |
| phi_aralik_ici | – | Formül | 95 | 2,89 | 1,61 | 0,64 |
| phi_aralik_ici | A | Ridge | 95 | 3,80 ± 0,00 | 2,17 ± 0,00 | 0,34 ± 0,00 |
| phi_aralik_ici | A | RF | 95 | 3,97 ± 0,23 | 1,90 ± 0,02 | 0,49 ± 0,01 |
| phi_aralik_ici | A | GB | 95 | 4,12 ± 0,18 | 1,93 ± 0,02 | 0,48 ± 0,01 |
| phi_aralik_ici | B | Ridge | 95 | 3,19 ± 0,00 | 1,59 ± 0,00 | 0,64 ± 0,00 |
| phi_aralik_ici | B | RF | 95 | 3,13 ± 0,13 | 1,60 ± 0,02 | 0,64 ± 0,01 |
| phi_aralik_ici | B | GB | 95 | 3,25 ± 0,00 | 1,72 ± 0,00 | 0,58 ± 0,00 |
| cu | – | Formül | 407 | 9,05 | 5,18 | 0,95 |
| cu | A | Ridge | 407 | 25,15 ± 0,00 | 36,13 ± 0,00 | -1,21 ± 0,00 |
| cu | A | RF | 407 | 13,64 ± 0,28 | 7,67 ± 0,06 | 0,90 ± 0,00 |
| cu | A | GB | 407 | 12,66 ± 0,00 | 7,82 ± 0,01 | 0,90 ± 0,00 |
| cu | B | Ridge | 407 | 23,04 ± 0,00 | 30,08 ± 0,00 | -0,53 ± 0,00 |
| cu | B | RF | 407 | 11,41 ± 0,17 | 6,17 ± 0,03 | 0,94 ± 0,00 |
| cu | B | GB | 407 | 10,38 ± 0,01 | 5,90 ± 0,01 | 0,94 ± 0,00 |

## Kat bazlı oynaklık (tohum 42)

| Görev | Girdi seti | Model | R² en düşük | R² en yüksek | En zayıf kat |
|---|---|---|---|---|---|
| phi_tumu | – | Formül | 0,82 | 0,96 | 2 |
| phi_tumu | A | Ridge | 0,21 | 0,93 | 3 |
| phi_tumu | A | RF | 0,25 | 0,92 | 3 |
| phi_tumu | A | GB | 0,59 | 0,91 | 2 |
| phi_tumu | B | Ridge | 0,71 | 0,88 | 3 |
| phi_tumu | B | RF | 0,72 | 0,91 | 2 |
| phi_tumu | B | GB | 0,71 | 0,93 | 2 |
| phi_aralik_ici | – | Formül | 0,44 | 0,78 | 3 |
| phi_aralik_ici | A | Ridge | -0,06 | 0,59 | 3 |
| phi_aralik_ici | A | RF | 0,34 | 0,51 | 1 |
| phi_aralik_ici | A | GB | 0,11 | 0,62 | 1 |
| phi_aralik_ici | B | Ridge | 0,46 | 0,85 | 3 |
| phi_aralik_ici | B | RF | 0,40 | 0,67 | 0 |
| phi_aralik_ici | B | GB | 0,37 | 0,67 | 0 |
| cu | – | Formül | 0,92 | 0,97 | 1 |
| cu | A | Ridge | -4,51 | 0,81 | 3 |
| cu | A | RF | 0,81 | 0,95 | 1 |
| cu | A | GB | 0,81 | 0,95 | 1 |
| cu | B | Ridge | -1,34 | 0,83 | 3 |
| cu | B | RF | 0,89 | 0,96 | 1 |
| cu | B | GB | 0,90 | 0,96 | 1 |

## Yorum

- **Skorların anlamı:** Etiketler formülden geldiği için skorlar gerçek φ veya cu tahmin başarısını değil, formülün ne kadar geri öğrenildiğini ölçer.
- **A ve B farkı:** RMSE her görevde ve modelde B ile daha düşük (A → B):
  - phi_tumu: Ridge 2,89 → 2,28; RF 2,86 → 1,97; GB 2,37 → 1,91 (°).
  - phi_aralik_ici: Ridge 2,17 → 1,59; RF 1,90 → 1,60; GB 1,93 → 1,72 (°).
  - cu: Ridge 36,13 → 30,08; RF 7,67 → 6,17; GB 7,82 → 5,90 (kPa).
- **A setinin Formül'e uzaklığı** (A'da en düşük RMSE'li model):
  - phi_tumu: GB, RMSE 2,37°; Formül 1,57° (fark 0,80°, 1,51 katı).
  - phi_aralik_ici: RF, RMSE 1,90°; Formül 1,61° (fark 0,29°, 1,18 katı).
  - cu: RF, RMSE 7,67 kPa; Formül 5,18 kPa (fark 2,48 kPa, 1,48 katı).
- **phi_tumu ve phi_aralik_ici R² ile kıyaslanmaz.** Aralık içinde etiketin standart sapması 5,43°'den 2,68°'ye iner. Hata benzer kalsa da R² düşer; Formül'ün R²'si bile 0,92'den 0,64'e iner.
- **Aralık içinde B-Ridge'in Formül'ü geçmesi başarı sayılmaz.** RMSE 1,59° ve 1,61°, fark yalnız 0,02°. Satırlar gürültülü etikete göre seçildiği için Formül bu alt kümede kesin bir tavan değildir.
- **cu'da Ridge'in R²'si negatif** (A: -1,21, B: -0,53). **Hipotez, doğrulanmadı:** ilişki çarpımsal olduğu için ln(cu) N ile doğrusal değildir; doğrusal model yüksek N'de ln(cu)'yu fazla tahmin eder ve exp dönüşümü bu hatayı şişirir.

## Sınırlamalar

- Etiketler zayıf etikettir; φ ve cu için Taipei'de ölçüm yok.
- Test katları küçük: phi_tumu'da kat başına 25–41, phi_aralik_ici'nde 15–26, cu'da 74–90 satır. φ'nin kat sonuçları bu yüzden oynaktır.
- φ satırlarının %38'i (58/153) 32–44,8° aralığının dışında.
- Hiperparametre ayarı yapılmadı.
- Tek bir 5 kat bölmesi kullanıldı. Tohum standart sapması yalnız model rastgeleliğini gösterir, bölme veya veri belirsizliğini değil.

## Tekrarlanabilirlik

Komut: `python kod/baseline_ag1.py` (tohumlar 42–46). Repodaki sonuçlar Colab'da üretildi.

| | Colab (repodaki sonuçlar) | Yerel |
|---|---|---|
| Python | 3.13.18 | 3.12.1 |
| numpy | 2.4.6 | 2.5.5 |
| pandas | 2.2.3 | 3.1.1 |
| scikit-learn | 1.6.1 | 1.9.1 |
| MD5, `baseline_ag1.csv` | `8d5924b112ea7556c48d3ffe961daac9` | `5e23f48538e2d1691152f05a2be2b3e3` |
| MD5, `baseline_ag1_kat.csv` | `4b67c1af548b69f6dadd99309dbbd7c2` | `17c7af9ddc02c0c6db731e1d26ea7443` |

- Colab sürümleri Colab'ın varsayılanlarıdır, `requirements.txt` ile aynı değildir; yerel sürümler aynıdır.
- Betik iki ortamda da ikişer kez çalıştırıldı ve her ortamda iki MD5 aynı çıktı: betik ortam içinde deterministiktir.
- **Ortamlar arası fark:** Ridge, GB ve Formül satırları birebir aynı, yalnız RF farklı. En büyük mutlak farklar:
  - Ana tablo: MdAPE ortalama 0,0141 ve std 0,0358 puan; RMSE 0,0038 ve 0,0030; R² 0,0008 ve 0,0006.
  - Kat tablosu: RMSE 0,0119; R² 0,0026.
- Olası neden kütüphane sürüm farklarıdır (numpy, pandas, scikit-learn). Doğrulanmadı.
- Daha erken bir Colab çalıştırmasının MD5'leri farklıydı (`77910a80...` ve `08340f6b...`). Ortam sürümleri doğrulanamadı (olası pandas 3.1.1, scikit-learn 1.9.1). Bu sonuçlar repoya girmedi; o çalıştırmada da farkın yalnız RF'de ve ikinci ondalıkta olduğu bildirildi, dosyalar elde olmadığı için yeniden denetlenmedi.
- Model sıralaması (MdAPE, RMSE ve R²'ye göre) ve yorumlar Colab ile yerelde aynıdır.
- Faz 5'te her sonuç dosyasının notunda üretildiği ortam yazılmalıdır. Aynı sürümlerle çalıştırmak için `requirements-lock.txt` kurulabilir.

## Devredilenler

- Ankara'da Faz 4'te değerlendirme yapılmadı: φ/cu etiketi ve enerji oranı yok; ince zeminde yalnız 2 ölçülmüş cu (UU deneyi) var, φ için hiç yok.
- φ ve cu tahminlerinin gerçek ölçümle doğrulanması.
- Faz 5'te MLP'nin bu baseline ile aynı katlar ve tohumlarla kıyaslanması.
