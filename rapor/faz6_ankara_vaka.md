# Ankara vaka çalışması: rapor metni taslağı

## Aşama 1 kuralıyla sonuç (2027-01-01)

Karar kuralı Aşama 1'de değiştirildikten sonra Ankara sondajları yeniden değerlendirilmiştir (`kod/deney_ankara_yeni.py`, `sonuclar/ankara_yeni.md`). Her SPT satırı için killi katmanlarda dört formül (Stroud ve Türkiye verisinden türetilmiş doğrusal bağıntı, iki taşıma gücü katsayısıyla) ve Ağ 1, iri katmanlarda Ağ 1 ve Terzaghi bağıntısı kullanılmıştır. Sonuç, bütün hesapların en temkinlisidir; raporun kendi emniyetli taşıma gücü de bir hesap olarak sayılmıştır.

Zemin raporunda binanın kat sayısı ve temel derinliği bulunmadığından sonuç tek bir bina için değil, kat başına 12,5 kPa yük varsayımıyla (kaynağı bulunamamıştır) 1-12 kat için verilmiştir. Bina 1-3 katlı ise yüzeysel temel yeterli, 4-7 katlı ise radye, 8 kat ve üstünde kazıklı temel önerilmektedir. Bodrum kabulü (temel derinliği 3 m) bu sınırları değiştirmemektedir. Daha önce verilen sınırlar (3 katta radye, 6 kat ve üstünde kazıklı), kaynağı olmayan 15 kPa/kat üst değerinden gelmekteydi. Varsayıma bağlı kalmamak için kararın değiştiği yük de verilmiştir: SK-1'de bina yükü 44 kPa'yı geçerse radye, 89 kPa'yı geçerse kazıklı temel önerilir (12,5 kPa/kat ile 3,6 ve 7,1 kata karşılık gelir). Bu varsayım güvensiz tarafta olabilir: BASTIM statik raporlarında (yalnız test için kullanıldı) gerçek yük, kat × 12,5 kPa'dan %20-63 fazla çıkmıştır. Gerçek bir binada statik projedeki yük kullanılmalıdır. İki yük kabulü `sonuclar/ankara_yeni.md`'de yan yana verilmiştir.

Bu sınırları belirleyen, SK-1'de 6,5 m'deki zayıf kil katmanıdır (N = 8). Bu katmanda hesaplar 89-139 kPa arasında dağılmaktadır. Eski kural aynı sondajlar için 4 katlı binada "yeterli" demekteydi; çünkü zayıf katmanın bakılan aralığa girmemesi ve tek hesap kullanılması sonucu iyimser yapıyordu. Raporun kendi değerleri (SK-1 için 102 kPa, SK-2 için 113 kPa) aynı kurala konduğunda ise 4 katlı konutta yeterli çıkmaktadır (eşik 100 kPa; SK-1 bu eşiğin hemen üstündedir). Aracın 4 kat için verdiği radye sonucu rapordan daha temkinlidir.

**Yerel zemin sınıfı ve yatak katsayısı (ön değer, `kod/yatak_sinif.py`).** Temel tabanından aşağı katman ağırlıklı (N60)30 SK-1'de 12,7 (ZE), SK-2'de 16,0 (ZD) bulunmuştur. Sondajlar 25 m olduğundan tabanın altında yalnız 23,5-24 m kapsanmakta, TBDY'nin istediği 30 m'ye ulaşılamamaktadır; sınıflar bu yüzden yalnız ön değerdir. Rapor sınıfı eski yönetmeliğe göre Z3 olarak vermektedir; iki sınıflandırma birebir karşılaştırılamaz. En zayıf katmanın qa'sıyla bulunan yatak katsayısı (ks = 40 × 3 × qa) SK-1'de yaklaşık 1090, SK-2'de 1640 t/m³'tür; rapordaki 1500-3000 t/m³ aralığının alt ucundadır.

**Basit oturma kontrolü (ön değer, `kod/oturma.py`).** Rapor, 5 m kalınlığında sıkışabilir kil katmanında 1 kg/cm² basınç artışı için konsolidasyon deneyinden bulunan mv = 0,0164 cm²/kg ile 8,2 cm oturma hesaplamaktadır; bağıntı aynı girdilerle yeniden üretilmiştir. Laboratuvar değeri olmayan raporlar için mv, SPT'den Stroud'un ilişkisiyle (mv = 1 / (440 × N60)) tahmin edilebilir: SK-1'in aynı katmanındaki üç SPT ile mv = 0,0176 cm²/kg ve 8,8 cm bulunmuştur (laboratuvara göre %7 fazla). Rapordaki 1 kg/cm² yaklaşık 8 katlı bir binanın yüküne karşılık gelir. 20 × 30 m radye ve 2:1 yük yayılımıyla 4 katlı konutta (50 kPa) laboratuvar mv'siyle 3,4 cm oturma bulunmuştur; radye için izin verilen 12,5 cm'nin ve münferit temel için 7,5 cm'nin altındadır. Bu hesap ani ve farklı oturmayı içermez.

Sonuçlar yalnız taşıma gücüne dayanır. Rapordaki oturma ve sıvılaşma uyarıları (aşağıda) geçerliliğini korur.


## Zemin raporuyla karşılaştırma

Ankara sahası için ölçülmüş bir nihai taşıma gücü bulunmadığından tahminlerin doğruluğu ölçülememiştir. Bağımsız bir dayanak olarak, aynı parsel için 2015 yılında hazırlanan sondaja dayalı ön zemin raporunun değerleri kullanılmıştır. Rapor dört örselenmemiş numune derinliği için emniyetli taşıma gücünü 102-154 kPa olarak vermektedir. Bu çalışmada aynı derinliklere karşılık gelen satırlar için qa 123-229 kPa bulunmuştur. Dört derinliğin üçünde fark 25 kPa'nın altındadır; SK-1 3,5 m'de ise tahminimiz raporun iki katından fazladır.

Bu karşılaştırma birebir değildir. Rapor 20-30 m genişliğinde temel ve üç eksenli deneyden elde edilen c ve φ değerlerini kullanır; bu çalışmada 1 m genişliğinde referans temel ve ağın tahmin ettiği dayanım parametreleri kullanılmıştır. Bu nedenle yakın değerler modelin doğrulandığı anlamına gelmez. İki çalışmanın ortak sonucu, incelenen derinliklerde taşıma gücü değerlerinin 100 kPa'nın üzerinde olduğudur.

## Sınırlılıklar: oturma ve sıvılaşma

Bu çalışmadaki temel tipi kararı yalnız taşıma gücüne dayanır; oturma ve sıvılaşma hesaplanmamıştır. Zemin raporu, 5 m kalınlığında sıkışabilir tabaka varsayımıyla 1 kg/cm² basınç artışında 8,2 cm, 2 kg/cm² artışta 14,2 cm oturma hesaplamakta ve bunların izin verilen sınırı aştığını belirtmektedir. Rapor ayrıca sıvılaşmayı muhtemel görmekte, önlemler arasında kazıklı ve radye temeli de saymaktadır. Dolayısıyla "yeterli" sonucu, yüzeysel temelin bu parselde uygun olduğu anlamına gelmez. Nihai temel seçimi yapıya ait yükler ve statik projeyle birlikte bir inşaat mühendisi tarafından yapılmalıdır.

Binada gerçekte uygulanan temel tipi bilinmediği için sınıflandırma sonucu sahadaki kararla karşılaştırılamamıştır.
