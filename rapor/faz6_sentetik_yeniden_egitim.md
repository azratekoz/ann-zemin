# Sentetik veri ve yeniden eğitim: final rapor için bölüm taslakları

Kaynak belge: Azra'nın görev tanımı (2027-01-02). Kod: `faz6-ceren-sentetik` dalı. Eğitim Google Colab'da yapıldı (`kod/sentetik_colab.ipynb`).
Model sürümü: commit `0bce196`, `sonuclar/a_agi_model.pt` sha256 `44449a9e41618cf7…`, `a_agi_agirlik.json` sha256 `d5a4bb2720043a98…`.

## Neden

Dört sentetik test raporunda ağ, yumuşak kil dışındaki zeminlerde taşıma gücünü fazla tahmin etti (kum-çakılda %126) ve eğitim dışında olduğu hâlde karar verdi. Önceki ağın etiketleri formülden üretilmişti ve ağ kilde en çok N = 21 görmüştü. Bu bölümde ağ, ölçülmüş veri ile geniş bir sentetik veri kümesinin birlikte kullanıldığı, belirsizliğini bildiren ve emin olmadığında karar vermeyen bir yapıya taşındı.

## Veri ve yöntem

**Hibrit yapı.** Sinir ağı (A Ağı) her SPT noktası için zemin parametresini ve belirsizliğini tahmin eder: kilde drenajsız kayma dayanımı cu ve sıkışabilirlik, kum ve çakılda içsel sürtünme açısı φ′ ve elastisite modülü Es. Taşıma gücü, oturma ve sıvılaşma deterministik formüllerle hesaplanır; temel sınıfını yazılı bir kural belirler. Ağ böylece ölçüm verisinin en çok işe yaradığı yere konur: N ile zemin dayanımı arasındaki belirsiz ilişki.

**Sentetik veri** (`kod/sentetik_uret.py`, `veri/sentetik/VERI_KARTI.md`). Her sahada önce katmanların "gerçek" parametresi çekilir, SPT-N bundan üretilir. Kilde cu = k · N60, k her sahada rastgele (eğitimde 3,5-6,5). Kumda her saha için Hatanaka ve Uchida (1996) ya da Peck, Hanson ve Thornburn (1974) bağıntısı seçilir. N'ye log-normal gürültü (değişim katsayısı 0,20-0,35) ve derinlikle hafif artış eklenir; ham N enerji oranıyla (%45-90) türetilir. Gerçek raporlardaki kusurlar bilinçli olarak eklendi: deneylerin %3'ü yok, refü, enerji oranı sahaların %30'unda bilinmiyor, laboratuvar değerlerinin yarısı eksik. Eksikler doldurulmadı, bayrakla belirtildi. Doğrulama kümesi farklı korelasyon katsayılarıyla (k 2,5-3,5 ve 6,5-8; φ′'ye ±2°) üretildi; ağ tek bir formülü ezberlemişse bu kümede başarısı düşer.

**Mekanik hesap** (`kod/mekanik.py`). Taşıma gücü Vesić katsayılarıyla (şekil ve derinlik faktörleri, su etkisi), oturma 2:1 yayılımla (kilde mv, kumda Es), sıvılaşma Idriss ve Boulanger (2008) SPT yöntemiyle hesaplanır. Fonksiyonlar elle çözülmüş örnekleri %2 içinde tutturur; 116 gerçek yüzeysel temel deneyinde göçme yükünü ortalama %25 hatayla tahmin eder (log ölçekte R² 0,85; `sonuclar/mekanik_116.md`).

**Dört sınıflı karar kuralı** (`kod/karar4.py`, öneri). Sınıflar: yüzeysel, radye, radye + zemin iyileştirmesi, kazıklı. Önce sıvılaşmaya bakılır: tabanın altındaki ilk 20 m'de güvenlik sayısı 1,10'un altındaysa (TBDY 2018) sonuç radye + iyileştirme, sıvılaşan bölge 15 m'den derine iniyorsa kazıklıdır. Sıvılaşma yoksa tekil temel için yük taşıma gücünün yarısını (temel alanı oturum alanının yarısı) ve oturma sınırını aşmamalı; olmazsa radye için aynı iki koşul denenir; olmazsa kazıklı. Oturma sınırları Skempton ve MacDonald (1956). Sıvılaşma ve oturma sorun değilken kural, ekibin önceki Karar 3'üyle aynı sonucu verir.

**A Ağı** (`kod/a_agi.py`). İki gizli katmanlı (64, 64) bir ağ, her parametre için ortalama ve varyans verir; kayıp Gauss olabilirliğidir. Farklı tohumlarla beş ağ eğitildi; belirsizlik, ağların kendi varyansı ile aralarındaki yayılımın toplamıdır. Eğitim üç adımda yapıldı: 50.000 sentetik sahada (676.000 nokta) ön eğitim, ölçülmüş cu içeren Mbarak verisinde (230 numune) ince ayar, hiç eğitime girmeyen İngiltere (135 çift, ayrışmış çamurtaşı killeri) ve Ankara (4 numune) verilerinde test.

**Kapsam kontrolü** (`kod/kapsam.py`). Bir nokta üç durumda kapsam dışı sayılır: bir girdi eğitim verisinin 1.-99. yüzdeliklerinin dışındaysa; zemin sınıfı ve N aralığı eğitimde az temsil ediliyorsa; belirsizlik, sentetik doğrulama noktalarının %95'inin altında kaldığı eşiği aşıyorsa. Karar aralığında kapsam dışı bir nokta varsa araç "Karar verilemez: mühendis değerlendirmesi gerekli" der ve formüllerle bir "yedek hesap" sınıfını yalnız bilgi olarak gösterir. Kapsam içindeyse karar için dayanımın alt değeri (P10) kullanılır. Sıvılaşma kontrolü ağdan bağımsızdır ve her durumda çalışır.

**B Ağı** (`kod/b_agi.py`). Önerideki uçtan uca yaklaşımın genişletilmiş hâli: saha özetinden doğrudan temel sınıfını ve taşıma gücünü tahmin eder; sınıf ağırlıklı çapraz entropi kullanır. Yalnız kıyas için eğitildi.

## Sonuçlar

**A Ağı, ölçülmüş cu** (log RMSE; küçük olan iyi; `sonuclar/a_agi_ozet.md`)

| Yöntem | Mbarak (5 kat) | İngiltere (dış) | Ankara (4, dış) |
|---|---|---|---|
| Stroud formülü | 0,57 | - | - |
| Doğrusal formül (Mbarak ile) | 0,50 | 0,50 | 0,25 |
| Random Forest | 0,47 | - | - |
| A Ağı, yalnız sentetik | 0,50 | **0,49** | 0,92 |
| A Ağı, yalnız gerçek | 0,46 | 0,88 | 1,05 |
| A Ağı, sentetik + gerçek | **0,45** | 0,58 | 1,12 |

- Mbarak'ta ince ayarlı A Ağı iki formülden de iyidir ve Random Forest düzeyindedir (R² log ölçekte 0,59). %80 belirsizlik aralığı ölçümlerin %79'unu kapsar; yani ağın bildirdiği belirsizlik gerçekçidir.
- Hiç gerçek veri görmeden, yalnız sentetik veriyle eğitilen ağ, Mbarak verisinden uydurulmuş doğrusal formülle aynı başarıya ulaşır.
- **Sentetik verinin asıl katkısı dış veride görülür.** İngiltere verisinde yalnız gerçek veriyle eğitilen ağ dağılır (log RMSE 0,88; dayanımı ortalama 2,4 kat fazla tahmin eder). Sentetik ön eğitim bunu 0,49-0,58'e indirir. Mbarak ile ince ayar, dış veride sonucu bir miktar kötüleştirir: Mbarak'ta derinlik bilgisi yoktur ve ağ bu veriye uyum sağlar.
- Ankara'daki dört numunede bütün ağlar dayanımı 2-3 kat fazla tahmin eder; doğrusal formül daha iyidir. Numunelerin ikisi killi çakıldır ve deney derinlikleri SPT'den 0,5-1 m farklıdır; dört numune genelleme için yetersizdir.
- Ölçülmüş φ′ veren bir veri seti bulunamadığı için ağın kum ve çakıldaki tahmini yalnız sentetik veride sınanabilmiştir (ortalama mutlak hata 1,6°).

**Temel sınıfı, 2.000 sentetik test sahası** (farklı korelasyon katsayıları; `sonuclar/hibrit_dogrulama.md`, `b_agi_kiyas.md`)

| Yöntem | Karar verilen saha | Doğruluk | Makro F1 | Güvensiz hata |
|---|---|---|---|---|
| Yedek formül kuralı | 2.000 | 0,83 | 0,69 | %9,4 |
| Random Forest (saha özeti) | 2.000 | 0,73 | 0,56 | %14,9 |
| B Ağı (uçtan uca) | 2.000 | 0,64 | 0,56 | %21,5 |
| Hibrit (A Ağı + mekanik + kural) | 1.351 (%67,5) | 0,82 | 0,71 | **%7,3** |

- Güvensiz hata, gerçeğinden daha hafif bir temel önerilen sahaların oranıdır ve en önemli metriktir. Hibrit yapı bunu formül kuralına göre %10'dan %7,3'e indirir; doğruluk aynı kalır.
- Hibrit, sahaların %32,5'inde karar vermez. Nedenlerin çoğu kum ve çakılda φ′ belirsizliğinin eşiği aşmasıdır. Eşik nokta başına belirlendiği için karar aralığında birkaç nokta olan sahalarda oran büyür. Eşik yükseltilirse daha çok sahaya karar verilir, güvensiz hata artar; bu bir ekip kararıdır.
- Uçtan uca B Ağı, formül kuralından belirgin biçimde kötüdür (güvensiz hata %21,5). Proje önerisinin ölçütüne göre ağ ancak basit yöntemlerden ölçülebilir biçimde iyi olduğunda haklı çıkar; bu yüzden ağ, uçtan uca karar verici olarak değil, zemin parametresi tahmincisi olarak kullanılmıştır.
- Güvensiz hata sıfıra indirilemedi. Kalan hataların bir kısmı, uygulamanın suyun gerçek seviyesini değil okunan değeri (±0,5 m, bazen hiç) bilmesinden kaynaklanır.

## Sınırlılıklar

- Sentetik verideki zemin aralıkları ders kitabı değerleridir; Es ve mv aralıkları kaynaksız varsayımlardır (veri kartı).
- Ölçülmüş φ′ yoktur; kumdaki sonuçlar yalnız sentetik veride sınanmıştır.
- Mbarak verisinde saha ve derinlik bilgisi yoktur; saha bazında bölme yapılamamış, aynı değerli satırlar aynı kata konmuştur.
- Sentetik test sahaları, eğitimle aynı üreticiden (farklı katsayı aralıklarıyla) gelir; gerçek sahalardaki başarıyı tam temsil etmez.
- Sentetik sahalarda radye yalnız %3 oranında çıkar: kilde radye taşıma gücü tekil temelinkinden biraz düşük olduğu için bu sınıfın aralığı dardır.
- Kör son test (Azra'nın yeni, mühürlü raporları) henüz yapılmadı; 014-017 raporları elimizde olmadığından kabul testi de yapılmadı.

## Açık sorular (ekip)

1. Dört sınıflı kural kabul ediliyor mu? Zemin iyileştirmesinin ulaşabileceği derinlik sınırı 15 m alındı.
2. Karar verilemez oranı (%32,5) yüksek mi? Belirsizlik eşiği %95'ten %99'a çıkarılabilir.
3. Radye kuralı net taban basıncıyla (q − γD) kurulmalı mı?
4. Sayfaya hangi parçalar taşınacak (A Ağı ağırlıkları `sonuclar/a_agi_agirlik.json`)?
