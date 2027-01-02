# Veri Sözlüğü (Faz 3 ön hazırlığı)

> Durum: Faz 5 (2026-12-30). Faz 2'de veri işlendi ve `veri/dogrula.py` ile şemaya karşı denetlendi (bkz. `veri/islenmis/kontrol_sema.md`). Faz 3'te eklenen tablolar, sütunlar ve kararlar en alttaki "Faz 3 ortak şema ekleri" bölümündedir. Bu dosyada çelişki olursa "Faz 2 ortak şema" ve "Faz 3 ortak şema ekleri" bölümleri geçerlidir.
> Kural: Eksik değerler `NaN`. Birimler: m, kPa, kN/m³, derece.

## 1. Kaynaklar

| Kaynak | İçerik | Durum | Kullanım |
|---|---|---|---|
| Taipei SPT/CPT/Vs | 13 saha, 31 sondaj, 580 SPT numunesi. Sütunlar: derinlik, N1/N2/N3, N, yeraltı suyu, birim hacim ağırlık, USCS, kum/silt/kil, PI, enerji oranı. **Taşıma gücü etiketi YOK.** | Elimizde | Eğitim/doğrulama |
| Sığ temel deney tablosu (Sci. Rep. 2025) | 116 satır. B, D, L/B, γ, φ → qu. Sadece kumlu zemin. **SPT YOK.** | Elimizde | Eğitim/doğrulama |
| Ankara 2 sondaj logu | 2 sondaj logu | Elimizde | **SADECE TEST** (`test_mi=1`), eğitime girmez |
| Zenodo 6600964 (Gomes 2022, CC BY 4.0) | 168 kazık yük testi (Brezilya). Qu (NBR 6122 yük testi), kazık boyu L ve çapı D, kazık boyunca ve uçta SPT, zemin tipi (Portekizce). Dq, Mey, Av, Tx sütunları dört yarı ampirik yöntemin tahminidir, modele girdi verilmez (sızıntı). Qu, L, D birimleri kaynakta belirtilmemiş: D 15–70 olduğu için cm kabul edilip m'ye çevrildi, Qu birimi doğrulanmadı (muhtemelen kN). | İşlendi: `veri/islenmis/kazik_zenodo.csv` (168 satır, 10 sütun, şemalı, doğrulamadan geçti). Ham ara dosya: `zenodo_kazik.csv` | Yalnız yan deney, ana qu modeline girmez. Kapasite kazığa ait, sığ temel qu'suna karıştırılmaz. SPT: Décourt–Quaresma sütunları. Ayrıntı: `kontrol_zenodo.md`, `kontrol_sema.md`, `veri/kazik_uret.py` |
| Zenodo 11029735 | | Henüz indirilmedi, erişim doğrulandı | Düşük öncelik |
| Kore SPT verisi (국토교통부, data.go.kr 15148686) | 199.999 satır, 591 proje, 16.910 sondaj. Sütunlar: proje kodu, test derinliği (m), sondaj kodu, penetrasyon derinliği (cm), darbe sayısı. Zemin sınıfı, yeraltı suyu ve laboratuvar sütunu YOK. Dosya muhtemelen kesilmiş (200.000 satır). | İndirildi, `veri/ham/kore/` (git'e girmiyor) | **KAPSAM DIŞI** (Azra'nın 2026-12-20 Faz 2 raporundaki kararı). Gerekçe: zemin/tabaka tablosuna bağlanamıyor, 199.999 satıra kesik, darbe sayısı 50'de takılı satırlar için N dönüşümü belirsiz, SQL dökümü Kişi 3'te yok. Raporda "gelecek çalışma" olarak anılır. Ayrıntı: `kore_db_inceleme.md` |

### Kullanılmayacak kaynaklar

| Kaynak | Neden |
|---|---|
| PMC6126194 | Sıvılaşma verisi, amaçla ilgisiz |
| Mendeley fcnp96ssg6 | Simülasyon verisi |
| CBR Türkiye | Ham veri açık değil |

## 2. Ara dosyaların sütun sözleşmesi (Faz 1)

Bu bölüm Faz 1 ara dosyalarının (`taipei_spt.csv`, `ankara_ayrintili.csv`, `sig_temel_116.csv`) sütunlarını anlatır. Faz 2 çıktılarında bazı adlar değişti, geçerli adlar en alttaki "Faz 2 ortak şema" bölümündedir: `derinlik` → `derinlik_m`, `yasu_derinligi` → `yasu_derinligi_m`, `PI` → `pi`, `zemin_grubu` → `uscs`; Tablo B'de `temel_genislik` → `B_m`, `temel_derinlik` → `D_m`, `birim_hacim_agirlik` → `gama_kNm3`, `phi` → `phi_deg`, `qu` → `qu_kPa`. Bir kaynakta olmayan sütun boş kalır.

| Sütun | Tip | Birim | Açıklama |
|---|---|---|---|
| id | metin | n/a | Satır kimliği, tabloda benzersiz (116 deney tablosunda `sigtemel_001`–`sigtemel_116`; diğer tablolar için sondaj kodu + örnek sırası) |
| kaynak | metin | n/a | Verinin geldiği kaynak (ör. taipei, ankara). 116 deney tablosunda yayın etiketi (ör. `Gandhi 2003`), `fold` bu sütuna göre atanır |
| saha | metin | n/a | Saha kimliği (Taipei için 13 saha) |
| sondaj | metin | n/a | Sondaj kimliği |
| derinlik | sayı | m | **SPT aralığının başlangıç derinliği** (Taipei ve Ankara'da aynı tanım; aralık bitişi `derinlik_bitis`) |
| spt_n | sayı | darbe/30 cm | Ham SPT N değeri |
| n60 | sayı | darbe/30 cm | Enerji düzeltmeli N60. Faz 3 kararı: N60 = min(N, 50) · ER / 60, ER = enerji oranı (%); bkz. "Faz 3 ortak şema ekleri" |
| yasu_derinligi | sayı | m | Yeraltı suyu derinliği |
| zemin_grubu | metin | n/a | USCS sınıfı |
| iri_ince | metin | n/a | USCS ilk harfi G veya S ise `iri`, M veya C ise `ince`, USCS boşsa boş (bkz. Açık sorular) |
| LL | sayı | % | Likit limit |
| PL | sayı | % | Plastik limit |
| PI | sayı | % | Plastisite indisi |
| birim_hacim_agirlik | sayı | kN/m³ | Birim hacim ağırlık (γ) |
| temel_genislik | sayı | m | Temel genişliği (B) |
| temel_derinlik | sayı | m | Temel derinliği (D) |
| L_B | sayı | oran | Temel uzunluğu / genişliği (L/B), 1–6 (116 deney tablosu) |
| phi | sayı | derece | İçsel sürtünme açısı (φ) |
| qu | sayı | kPa | Taşıma gücü (hedef, bkz. karar 1) |
| temel_tipi | kategorik | n/a | Temel tipi etiketi (kural: karar 3) |
| test_mi | 0/1 | n/a | 1 ise yalnızca test setinde kullanılır (Ankara) |
| sentetik | 0/1 | n/a | 1 ise sentetik üretilmiş satır (karar 4) |
| fold | tam sayı | n/a | Çapraz doğrulama katı (0–4). 116 deneyde yayına göre `GroupKFold` (bkz. `veri/islenmis/bolme_sig_temel.csv`), Taipei'de saha bazlı, Ankara'da boş |
| derinlik_bitis | sayı | m | SPT aralığının bitiş derinliği (Taipei'de `taipei_spt.csv`'de, Ankara'da `ankara_ayrintili.csv`'de, çoğunlukla derinlik + 0,45; Tablo A dosyalarında yok) |
| darbe_1, darbe_2, darbe_3 | sayı | darbe/15 cm | Ham SPT darbeleri (1., 2., 3. 15 cm) |
| darbe_ham | metin | n/a | Taipei'de N1\|N2\|N3 ham değerleri birleşik (1/2, refü gibi sayıya çevrilemeyenler dahil) |
| cakil, kum, silt, kil | sayı | % | Dane boyu yüzdeleri (Taipei) |
| ince_yuzde | sayı | % | No.200 elekten geçen yüzde (Taipei, Ankara) |
| enerji_orani | sayı | % | SPT enerji oranı (Taipei, kısmen boş) |
| w | sayı | % | Doğal su içeriği (Ankara) |
| cu_uu, phi_uu | sayı | kPa, derece | UU deneyi c ve φ, drenajsız (Ankara). `phi` ile karıştırılmamalı |
| lab_numune | metin | n/a | Satıra bağlanan laboratuvar numunesi (Ankara) |

## 3. Açık sorular (taslak şemaya dair)

- **L/B:** `L_B` sütunu olarak eklendi (Faz 2, yol haritası Tablo B'de de `L_B`). KARAR VERİLDİ.
- **iri_ince:** Faz 2'de uygulanan kural: USCS'in ilk harfi G veya S ise `iri`, M veya C ise `ince`, USCS boşsa boş. Taipei ve Ankara'daki 612 satırda sayımlar bu kuralla birebir uyuşuyor (iri 169, ince 433, boş 10). Kazık tablosunda `zemin_l` / `zemin_p` ise Portekizce etiketin ana bileşenine göre (`Argila`, `Silte` → ince, `Areia` → iri, bkz. `kontrol_sema.md`). Ekipten itiraz gelmezse kural bu hâliyle kalır.
- **n60:** KARAR VERİLDİ (Faz 3 yol haritası): N en çok 50 alınır, N60 = N · ER / 60 (ER = Taipei'deki enerji oranı, %; boşsa aynı sahanın medyanı). Kişi 1'in `kontrol_taipei.md` notuyla eşleştirilecek.
- **Taipei N1/N2/N3:** `spt_n` bunların toplamı mı (son iki 15 cm), yoksa "N" sütunu mu? Kaynak dokümantasyonuna bakılmalı. DOĞRULANMADI

## 4. Açık kararlar

| # | Karar | Durum |
|---|---|---|
| 1 | Hedef `qu` mu `qa` mı | KARAR VERİLDİ (yol haritası): hedef `qu` (kPa). `qa = qu/3` sonradan hesaplanır |
| 2 | İki ana veri setini (SPT'li Taipei ve etiketli sığ temel tablosu) bağlama yöntemi | KARAR VERİLDİ (Azra'nın 2026-12-20 Faz 2 raporu): iki aşamalı mimari. SPT'den φ için Hatanaka–Uchida (yalnız iri zeminlerde), cu için Stroud (yalnız ince zeminlerde, katsayıları ilgili kişi kaynaktan doğrular). `qu` etiketi karar 7'deki formülle üretilir |
| 3 | Temel tipi etiketi için kural eşikleri (qa, derinlik, yeraltı suyu) | **KARAR VERİLDİ (ekip, 2026-12-30):** qa ≥ 100 kPa yeterli; 50–100 kPa radye; < 50 kPa kazıklı (ön öneri). **Güncelleme (ekip, 2027-01-01):** eşikler bina yüküne bağlı (2q / q); yük ve yöntem denemelerinin en temkinli sonucu önerilir. Ayrıntı: aşağıda "Karar 3: temel tipi kuralı". |
| 4 | Sentetik veri kullanılacak mı | KARAR VERİLDİ (Azra'nın raporu): evet, demo için. Yalnız eğitimde, `sentetik=1` ve üretim yöntemi bayrağıyla, önce böl sonra üret, test setine ve doğrulamaya asla girmez, ablasyon yapılır |
| 5 | Bölme stratejisi | KARAR VERİLDİ ve uygulandı: Taipei'de saha bazlı 5 kat, 116 deneyde yayına göre `GroupKFold` (Gandhi 2003 50 satırla tek başına bir kat), Ankara `test_mi=1`, `fold` boş |
| 6 | Kapsam: kumlu zeminde sığ temel mi, kazık dahil mi | KARAR VERİLDİ (Azra'nın raporu): ana `qu` modeli sığ temel. Zenodo kazık verisi yalnız yan deney, ana modele girmez. Kore DB kapsam dışı (gelecek çalışma) |
| 7 | qu etiketi için formül (116 deneyde Terzaghi, Meyerhof ve Vesić karşılaştırması) | **KARAR VERİLDİ (Faz 2, kural gereği): Terzaghi.** Ortanca mutlak yüzde hata: Terzaghi %16,39, Vesić %22,25, Meyerhof %23,83 (ortanca oran 0,98 / 0,91 / 1,10). Fark 2 puan eşiğinin üstünde. Şekil/derinlik faktörü yok (makale Tablo 3); şekil faktörlü sürümde de aynı (%16,85). Kaynak: Sci. Rep. 15:40402 Tablo 3, Terzaghi 1943, Meyerhof 1963, Vesić 1973. Kod: `kod/formuller.py`, `kod/formul_hata.py`. Sonuçlar: `sonuclar/formul_hata_116.csv`. Ayrıntı ve rapora notlar: `veri/islenmis/kontrol_sig_temel.md`. Ekipten itiraz gelirse yeniden çalıştırılır. |

## Karar 3: temel tipi kuralı

**Aşama 1 güncellemesi (ekip, 2027-01-01 akşam): tek ve temkinli öneri.** Kod: `kod/temel_tipi.py` (`yuk_araligi`, `temel_derinlikleri`, `guvenli_karar`, `bina_sonucu`), testler: `kod/test_temel_tipi.py`.

- **Yük:** raporda yük yazıyorsa o. Yoksa her bina türü için kat sayısı (bodrum dahil) × **12,5 kPa**; aralık yok. Bu bir **varsayımdır, kaynağı bulunamadı**; ekranda ve belgelerde böyle yazılır. Bina türü sorulur ama yükü değiştirmez. Kat da yük de yoksa 4 kat varsayılmaz. BASTIM statik raporları yalnız testtir. Bu raporlarda gerçek yük, kat × 12,5 varsayımından %20-63 fazla çıktı (A1-A 1,20; A1-B 1,34; A2-A 1,63 kat). Bu bir bulgudur; varsayımı ayarlamak için kullanılmaz. Gerçek yük varsayımdan fazla olabildiği için varsayım **güvensiz tarafta** kalabilir; bu yüzden aşağıdaki eşik yükü de yazılır.
- **Kararın değiştiği yük:** sonuçla birlikte bina yükünün hangi değerde radyeye ve kazıklıya döndüğü yazılır (en küçük qa'nın yarısı ve kendisi; ör. "Bina yükü 83,5 kPa'yı geçerse radye, 167 kPa'yı geçerse kazıklı olur"). Kullanıcı kendi binasının yükünü bununla karşılaştırır; 12,5 kPa varsayımına bağlı kalınmaz.
- **Temel derinliği:** bina bodrumluysa ve D < 3 m ise uyarı verilir, hesap D = 3 m ile de yapılır.
- **Karar:** her sondajda bütün hesap yöntemleri (karara girmeyenler hariç) ve denenen temel derinlikleri için aşağıdaki kural uygulanır. **Sonuç, denemelerin en temkinlisidir** (kazıklı > radye > yeterli). Raporun kendi qa değeri varsa o da bir deneme sayılır.
- Denemeler aynı sonucu vermiyorsa sonucun altına not düşülür (ör. "Bazı hesaplarda yeterli çıkıyor.") ve sonucu değiştiren etkenler cümleyle yazılır (yöntem, yük, temel derinliği, rapor değeri).
- **"Kesin öneri yok"** yalnız gerekli bilgi okunamadığında: kat sayısı/yük, bakılan aralıktaki bir satırın derinliği veya SPT N'si, ya da tabanın altında kullanılabilir SPT yoksa.
- **Bina sonucu:** bir sondajda bilgi eksikse "kesin öneri yok"; yoksa en olumsuz sondajın sonucu.
- Denenip bırakılan: "Sınırda" sonucu (hesaplar ayrışınca sonuç vermemek). Killi zeminde dört formül çok ayrıştığı için çoğu bina "Sınırda" kalıyordu; ekip bunu kullanıcı için fazla belirsiz buldu. Ortadaki hesabı almak da denendi: kontrol örneğinde beş sondajın ikisine "yeterli" diyor, raporun kendi değeri ise radye veriyor.
- Bedeli: araç bazen gereğinden ağır temel önerebilir; yüksek bina ve AVM'de "kazıklı" daha sık çıkar.
- **Kil ağı (ekip, 2027-01-02):** yeni kil ağı (`sonuclar/kil_agi_agirlik.json`) kilde ek bir yöntem olarak karara girer, iki koşulla: satırda su içeriği var ve N60, PI, su içeriği ağın eğitim aralığında. Değilse yalnız bilgi olarak gösterilir. Karar en temkinli hesabı aldığı için ağ sonucu yalnız düşürebilir. Sayfada "formülden daha iyi" diye sunulmaz: çapraz doğrulamada formülle aynı düzeyde, dış verilerde (İngiltere, Ankara) formülü geçemedi (`sonuclar/kil_agi_ozet.md`, `kil_dis_test.md`).
- Kontrol örneği (10 kat konut, D = 1 m, bodrumlu, su 6 m, rapor qa 167 kPa): beş sondajın beşi de "radye", notu "Bazı hesaplarda yeterli çıkıyor."

Aşağıdaki tek deneme kuralı (2q / q eşikleri, D…D + 6 m aralığı, su kuralı) her denemede aynen uygulanır.

**Güncelleme (ekip, 2027-01-01):** kural bina yüküne ve temel derinliğine göre genelleştirildi. Kod: `kod/temel_tipi.py` (`bina_yuku`, `bina_karari`). Gerekçe: `rapor/faz6_karar_kurali_oneri.md`.

**Bina yükü `q` (kPa):** raporda yük varsa o (t/m² ise × 9,81); yoksa kat sayısı × 12,5 (**bodrumlar dahil**); o da yoksa 4 kat, 50 kPa (varsayım olarak belirtilir).

**qa:** `qa = qu / 3`, qu her zaman **B = 1 m, D = 0,5 m** ile hesaplanır. Gerçek temel derinliği qa'yı büyütmez.

**Bakılan aralık:** gerçek temel derinliği D'den D + 6 m'ye kadar, doğal zemindeki SPT satırları; en düşük qa alınır. Bu aralıkta doğal zeminde SPT yoksa sonuç **"veri yetersiz"**.

| Koşul | Sınıf |
|---|---|
| qa ≥ 2q | yeterli (yüzeysel temel) |
| q ≤ qa < 2q | radye |
| qa < q | kazıklı (ön öneri, ayrıntılı inceleme gerekir) |

- Yeraltı suyu temel tabanının üstündeyse (`yasu` < gerçek D) sınıf en az radye olur.
- **4 katta eşikler eskisiyle aynı (100 / 50 kPa), ama qa değişebilir:** aralık artık zemin üstünden 6 m değil, D'den D + 6 m. Ankara SK-1'de 6,5 m katmanı aralığa girer ve en düşük qa 215 → 123 kPa olur (D = 0,5–5 m; sınıf yine "yeterli").
- `sonuclar/ankara_satir.csv`, `ankara_karar.csv`, `ankara.png` ve `kontrol_ankara_vaka.md` **eski kuralla** (≤ 6 m, tek hesap) üretilmiştir. Aşama 1 kuralıyla sonuçlar: `kod/deney_ankara_yeni.py` → `sonuclar/ankara_yeni_*`; `rapor/faz6_ankara_vaka.md` ilk bölümü bunlara dayanır.
- 116 deneyin temel tipi etiketi değişmedi (ölçülen qu, q = 50).

**Varsayım ve dayanak**
- Bina 4 katlı, kat yükü 12,5 kPa, toplam yaklaşık 50 kPa ([Structville](https://structville.com/design-of-buoyancy-raft-foundations)).
- Tekil temeller yapı alanının %50'sini geçerse radye kullanılır ([KSU CE 483](https://faculty.ksu.edu.sa/sites/default/files/6.%20CE%20483%20Mat%20Foundation%20First%201447%20Ch%2010.pdf)); 50 / 0,5 = 100 kPa. 4 kata kadar yüzeysel temel için 100 kPa: [The Constructor](https://theconstructor.org/geotechnical/foundation-selection-criteria/6971/).
- **50 kPa sınırı kaynaktan alınmadı, ekibin çıkarımıdır:** bu değerin altında radye de 50 kPa yükü taşıyamaz.

**Sınırlılıklar**
- Etiket qu'dan kuralla türetilir; bu başlığı öğrenen model kuralı geri öğrenir, bağımsız bir başarı sayılmaz.
- 116 deneydeki dağılım eşiklerin kanıtı değildir ve iki ölçek ayrı okunur:

| Alt küme | yeterli | radye | kazıklı |
|---|---|---|---|
| tümü (116) | 44 | 36 | 36 |
| B ≤ 0,3 m (64) | 8 | 27 | 29 |
| B > 0,3 m (52) | 36 | 9 | 7 |

  Kumda qu temel genişliğiyle büyür; küçük model temellerdeki düşük qa zeminin zayıflığından çok temelin küçüklüğünü gösterir.
- Yeraltı suyu kuralı neredeyse hiç devreye girmez: sentetik 110 satırın 3'ünde girer; Ankara'da su 5 m'de olduğundan 5 m'den sığ temellerde hiç girmez.

## 5. Sabit kurallar

- Ankara sondaj logları yalnızca test vakasıdır, eğitime girmez.
- Faz 0'da gerçek veri indirilmez, işlenmez, temizlenmez. Veri işi Faz 1–2.
- `veri/ornek/ornek_veri.csv` **sahte**dir (`sentetik=1`), yalnızca kod yazmaya başlamak içindir.


## Faz 2 ortak şema (güncel, yol haritasıyla aynı)
Yukarıdaki sütun tablosu Faz 1 sözleşmesidir. Faz 2 çıktıları yol haritasındaki iki tabloya göre adlandırılır. Çelişki olursa bu bölüm geçerlidir.

**Tablo A** (`asama1_taipei.csv` ve `ankara_test.csv`, aynı 21 sütun, bu sırada):
`id, kaynak, saha, sondaj, derinlik_m, spt_n, yasu_derinligi_m, birim_hacim_agirlik, pi, kum_pct, silt_pct, kil_pct, enerji_orani_pct, uscs, iri_ince, pi_eksik, e_eksik, gama_eksik, sentetik, test_mi, fold`
- `derinlik_m` = SPT aralığının başı. `pi` "NP" = 0. `*_eksik` = ilgili hücre boş (0/1). Faz 2'de `sentetik` hep 0, `test_mi` yalnız Ankara'da 1. `fold` Taipei'de saha bazlı 0–4, Ankara'da boş.
- Tablo A'da olmayan ayrıntı sütunları (`derinlik_bitis`, `darbe_*`, `darbe_ham`, `cakil`, `ince_yuzde`, `enerji_orani`, `w`, `cu_uu`, `phi_uu`, `lab_numune`, `n60`, `LL`, `PL`...) ara dosyalarda kalır: Taipei için `taipei_spt.csv`, Ankara için `ankara_ayrintili.csv`. Yukarıdaki tabloda "Taipei'de var" denen bu sütunlar `asama1_taipei.csv`'de yoktur.

**Tablo B** (`asama2_sig_temel.csv`, 11 sütun):
`id, kaynak_yayin, B_m, D_m, L_B, gama_kNm3, phi_deg, qu_kPa, sentetik, test_mi, fold`
- `kaynak_yayin` = deneyin geldiği yayın (fold bu sütuna göre, `GroupKFold`). `qu_kPa` = ölçülmüş taşıma gücü. `id` = `sigtemel_001`–`sigtemel_116`.

**Kazık tablosu** (`kazik_zenodo.csv`, 10 sütun, ana `qu` modeline girmez):
`id, spt_l, spt_p, zemin_l, zemin_p, L_m, D_m, Qu, kaynak, sentetik`
- `id` = `kazik_001`–`kazik_168` (Zenodo `N_pile` numarasından). `spt_l` / `spt_p` = kazık boyunca / uçta SPT, Décourt–Quaresma (`Dq`) sütunlarından. `zemin_l` / `zemin_p` = `iri` veya `ince`, Portekizce etiketin ilk kelimesine göre (`Argila`, `Silte` → ince, `Areia` → iri).
- `D_m` Zenodo'da `D` olarak 15–70 değerleriyle geliyor, cm kabul edilip 100'e bölündü (makaleden doğrulanmadı). `L_m` metre. `Qu` birimi doğrulanmadı (muhtemelen kN), olduğu gibi bırakıldı. `kaynak` = `zenodo_6600964`, `sentetik` = 0. Üretim: `veri/kazik_uret.py`.

**Doğrulama:** Sütun adları, tipler, birimler ve izin verilen aralıklar `veri/ortak_sema.py`'de tanımlıdır. `python veri/dogrula.py DOSYA.csv` bir CSV'yi bu şemaya karşı denetler (ad, tip, aralık, boş oranı, `sentetik = 0`, id benzersizliği, aynı saha veya yayının tek katta olması, `test_mi` ile `fold` uyumu). Sonuçlar: `veri/islenmis/kontrol_sema.md`.


## Faz 3 ortak şema ekleri
Faz 2 tabloları (A, B, kazık) değişmedi; Faz 3 üç yeni tablo ve Tablo B'ye bir opsiyonel sütun ekler. Şema `veri/ortak_sema.py`'de, denetim `veri/dogrula.py`'de, testler `kod/test_dogrula.py`'dedir. Faz 3 işleri yalnız şemalı dosyaları okur (`asama1_taipei.csv`, `asama2_sig_temel.csv`, `ankara_test.csv`); ara dosyalar (`taipei_spt.csv`, `sig_temel_116.csv`, `zenodo_kazik.csv`) okunmaz. Faz 3'te sütun adı değişikliği yoktur.

| Tablo adı | Dosya | Kim | İçerik |
|---|---|---|---|
| `A_HAZIR` | `asama1_hazir.csv` | Kişi 1 | Tablo A'nın 21 sütunu + 5 sütun (580 satır) |
| `A_ETIKETLI` | `asama1_etiketli.csv` | Kişi 3 | `A_HAZIR` + 4 sütun (580 satır) |
| `SENTETIK_TEMEL` | `sentetik_temel.csv` | Kişi 2 | S1 ve S4 sentetik satırlar, 19 sütun |
| Tablo B | `asama2_sig_temel.csv` | Kişi 2 | `olcek_model` sütunu opsiyonel; CSV'ye eklendi (B ≤ 0,3 m; 64 / 52) |

Doğrulama: `python veri/dogrula.py DOSYA.csv` (tablo sütunlardan tanınır). Sentetik dosya için kaynakla birlikte: `python veri/dogrula.py veri/islenmis/sentetik_temel.csv --kaynak veri/islenmis/asama1_etiketli.csv`. Aralıklar öneridir; ilgili çıktılar üretilince gerçek min/max'a göre gevşetilir.

**`*_eksik` bayrakları.** `pi_eksik` = 1 ⇔ `pi` boş; `e_eksik` = 1 ⇔ `enerji_orani_pct` boş; `gama_eksik` = 1 ⇔ `birim_hacim_agirlik` boş. Faz 3'te orijinal sütunlar ve bayraklar değişmez; doldurma yeni `*_kullanilan` sütunlarında yapılır, bayraklar hangi hücrenin doldurulduğunu gösterir. PI doldurulmaz (boş PI satırları zaten USCS'i boş 10 satırdır).

**`iri_ince`.** USCS ilk harfi G veya S ise `iri`, M veya C ise `ince`, USCS boşsa boş. Taipei HJ0001'deki `CML` (satır 239) standart USCS kodu değildir; ilk harf C olduğu için ince sayılır. Kaynak verideki değer değişmedi, `CML` yalnız `USCS_IZINLI` listesine eklendi.

### Yeni sütunlar
| Sütun | Tablo | Anlam | Birim veya değer |
|---|---|---|---|
| `enerji_orani_kullanilan` | `A_HAZIR` | Ölçülmüşse kendisi, değilse aynı sahanın ölçülmüş satırlarının medyanı | % |
| `gama_kullanilan` | `A_HAZIR` | Ölçülmüşse kendisi; değilse aynı USCS grubunun ölçülmüş medyanı; USCS de boşsa aynı sahanın ölçülmüş medyanı (yalnız USCS boş 6 satır) | kN/m³ |
| `n60` | `A_HAZIR` | min(`spt_n`, 50) · `enerji_orani_kullanilan` / 60 | darbe |
| `sigma_v_kpa` | `A_HAZIR` | Etkin düşey gerilme. Her sondajda derinliğe göre sıralı, γ katman katman toplanır (üstteki numunenin değeri), yeraltı suyunun altında 9,81 · (z − `yasu_derinligi_m`) çıkarılır | kPa |
| `n1_70` | `A_HAZIR` | CN · min(`spt_n`, 50) · `enerji_orani_kullanilan` / 70, CN = min(√(98 / `sigma_v_kpa`), 1,7). Referans gerilme 98 kPa (Hatanaka-Uchida 1996, Liao-Whitman normalizasyonu). 1,7 tavanı ve ER/70 yol haritası önerisidir | darbe |
| `phi_deg` | `A_ETIKETLI`, `SENTETIK_TEMEL` | İçsel sürtünme açısı: Hatanaka-Uchida (S2), yalnız iri satırlar, küçük gürültüyle; kırpılmaz | derece |
| `cu_kpa` | `A_ETIKETLI`, `SENTETIK_TEMEL` | Drenajsız kayma dayanımı: Stroud (S3), yalnız ince satırlar, küçük gürültüyle | kPa |
| `etiket_yontemi` | `A_ETIKETLI` | φ veya cu etiketini üreten yöntem (S2 veya S3); satır gerçek, etiket sentetik. Dolu ⇔ `phi_deg` veya `cu_kpa` dolu | S2 veya S3 |
| `phi_aralik_disi` | `A_ETIKETLI`, `SENTETIK_TEMEL` | 1 ⇔ iri satırda φ 32–44,8° dışında (2. ağın eğitim aralığı dışı; bu aralık dışındaki sentetik satırlar gerçek + sentetik deneyinde kullanılmaz). İri olmayan satırlarda 0 | 0 veya 1 |
| `kaynak_id` | `SENTETIK_TEMEL` | Türediği gerçek satırın `id`'si | metin |
| `uretim_yontemi` | `SENTETIK_TEMEL` | Üretim yöntemi (izinli değer: `S1+S4`); gerçek satırda yok | metin |
| `tohum` | `SENTETIK_TEMEL` | Üretimde kullanılan rastgelelik tohumu (42) | tam sayı |
| `olcek_model` | Tablo B | 1 ⇔ `B_m` ≤ 0,3 (küçük ölçekli model deneyi) | 0 veya 1 |

### Sentetik satır kuralları (`dogrula.py` denetler)
- `sentetik = 1` ise `test_mi = 0`; `uretim_yontemi`, `tohum` ve `kaynak_id` dolu.
- `fold` kaynak satırın katına eşit; `kaynak_id` hiçbir `test_mi = 1` satırına (Ankara) işaret etmez.
- Önce böl, sonra üret. Gerçek satırların hiçbir sütunu değişmez. Her üretim tohum 42 ile iki kez çalıştırılınca aynı dosyayı vermelidir.
- Gerçek veri tablolarında (`A_HAZIR`, `A_ETIKETLI`) `sentetik` hep 0, `SENTETIK_TEMEL`'de hep 1.
- `SENTETIK_TEMEL` için `--kaynak` zorunlu; verilmezse hata.
- `saha`, `sondaj`, `iri_ince` kaynak satırla aynı; `gama_kNm3` = kaynağın `gama_kullanilan` değeri, `yasu_derinligi_m` kaynakla aynı (tolerans 1e-6).
- İri satırda `phi_deg` dolu ve `cu_kpa` boş, ince satırda tersi; dolu değer kaynak satırdakiyle aynı (tolerans 1e-6).
- `phi_aralik_disi`: iri satırda φ 32–44,8° dışındaysa 1, değilse ve ince satırda 0.
- `uretim_yontemi` yalnız `S1+S4` (aksi hata); `tohum` 42 değilse uyarı.
- Kaynak satır S4'e uygun: `derinlik_m` ≤ 6; ince ise `cu_kpa` > 0; iri ise 15 ≤ `phi_deg` ≤ 50.

### Etiketli tablo kuralları (`A_ETIKETLI`, `dogrula.py` denetler)
- `etiket_yontemi` = S2 ⇔ iri satırda `phi_deg` dolu; S3 ⇔ ince satırda `cu_kpa` dolu. USCS'i bilinen satırda ikisi de boş olamaz.
- İri satırda `cu_kpa`, ince satırda `phi_deg` boş.
- USCS'i boş satırda `phi_deg` ve `cu_kpa` boş.

### Faz 3 kararları (yol haritası Kararlar tablosundan, Faz 3 ile ilgili özet)
| # | Konu | Karar |
|---|---|---|
| 1 | Mimari | İki aşamalı: 1. ağ SPT ve zemin bilgisinden φ ve cu üretir; 2. ağ φ, γ, B, D, L/B ile qu tahmin eder. Ana model yalnız 116 gerçek deneyle eğitilir ve değerlendirilir. sentetik_temel.csv yalnızca Faz 5'teki 'gerçek + sentetik' karşılaştırma deneyinde eğitime eklenir; phi_aralik_disi = 1 olan sentetik satırlar o deneyde kullanılmaz. Sentetik satırlar hiçbir koşulda doğrulama veya test kümesine girmez. |
| 2 | Hedef | Model qu tahmin eder; qa = qu / güvenlik katsayısı sonradan hesaplanır (varsayılan 3) |
| 3 | S1 aralıkları | B 0,3–3,0 m, D 0–0,9 m, L/B 1–6; φ etiketi kırpılmaz, 32–44,8° dışındaki iri satırlar işaretlenir. 0,9 m'den derin temeller demo kapsamı dışı. B ≤ 0,3 m sayımı doğrulandı: 116 deneyin 64'ü küçük ölçek (B > 0,3 m alt kümesi 52 satır) |
| 4 | qu formülü | Terzaghi ana etiket formülü (ortanca mutlak yüzde hata Terzaghi %16,39, Vesić %22,25, Meyerhof %23,83). Gürültü ölçeği aynı hatadan kalibre edilir; ön hesap: ln(qu_gerçek / qu_terzaghi) standart sapması s ≈ 0,277 (doğrulandı: 0,277, ddof=1, 116 satır; S1'in B > 0,3 alt kümesi için ayrı değer kullanılacak, bkz. kontrol_s1_s4.md) |
| 5 | Kazık verisi | Zenodo 6600964 dahil; qu modeline karıştırılmaz |
| 6 | Kore DB | Kapsam dışı (geçici) |
| 7 | Ağ 1 korelasyonları | φ için Hatanaka-Uchida (yalnız iri), cu için Stroud (yalnız ince); katsayılar kaynaktan doğrulanır; etiketler zayıf etiket olarak raporlanır |
| 8 | Eksik değer doldurma (S5) | Enerji oranı için saha medyanı, γ için USCS grubu medyanı (USCS de boşsa saha medyanı, yalnız 6 satır); PI doldurulmaz; USCS boş 10 satır sentetik etiketten çıkar; orijinal sütunlar değişmez |
| 9 | Küçük ölçek ve refü | `olcek_model` = 1 ⇔ B ≤ 0,3 m (64 küçük ölçek, B > 0,3 m 52 satır; makalenin 64 küçük / 52 büyük ölçek sayımıyla birebir eşleşir); B > 0,3 m alt kümesi ayrı raporlanır; N en çok 50 alınır |

### Faz 3'te açık noktalar (ekip kararı veya doğrulama bekliyor)
#### Çözüldü
- **γ boş 6 satır (karara bağlandı, Faz 3 Kişi 1):** Hepsinde USCS de boş; "USCS grubu medyanı" kuralı bu satırları dolduramadığı için yedek olarak aynı sahanın ölçülmüş γ medyanı kullanıldı (`gama_eksik = 1` hâlâ bu satırları işaretler). Gerekçe ve satırlar `veri/islenmis/kontrol_s5.md` içinde.
- **S4'e uygun numune sayısı:** S4'e uygun 110 numune (35 iri − 3 [φ > 50°] = 32, 78 ince; cu = 0 olan 1 satır ve φ > 50° olan 3 satır dışarıda). 110 sentetik satır üretildi; gerçek etiket payı 116/226 = %51,3.
- **Formül farkı:** `kod/formuller.py`'deki Terzaghi şekil/derinlik faktörsüzdür; ince zemin için planlanan formülde şekil düzeltmesi (1 + 0,3·B/L) vardır. Fark raporda belirtilir.

#### Faz 4 ve 5'e devredilenler
- Taipei N1/N2/N3 anlamı.
- Karar 3 temel tipi eşikleri (2026-12-30'da karara bağlandı, yukarıda).
- Zenodo birimleri.
- Stroud f1 orijinal grafiği.
- φ için Taipei'de ölçüm yok.
- CN tavanı ve ER/70 teyidi.
- Zenodo 11029735 (düşük öncelik).
- Kore DB: kapsam dışı (geçici).
