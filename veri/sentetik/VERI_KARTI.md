# Veri kartı: sentetik saha verisi

Üretici: `kod/sentetik_uret.py` (Azra'nın görev belgesi, 2027-01-02, Görev 1). Test raporlarını üreten koda bakılmadan, belge ve literatürden yazıldı.
Veri repoya konmaz; aynı tohumla yeniden üretilir (`--saha`, `--tohum`, `--kume`). Her çalıştırma yanına ayarları içeren bir `.json` yazar.
Dağılımlar: `sonuclar/sentetik_dagilim.png` (2.000 saha, tohum 1).

## İlke
Önce "gerçek" zemin parametresi çekilir (cu, φ′, Es, kil için mv), SPT-N bundan türetilir. A Ağı'nın etiketi bu parametredir; ağ N'den parametreye giden ters ilişkiyi, gerçekçi dağınıklığıyla öğrenir.

## Zemin türleri (Azra'nın belgesindeki "tipik ders kitabı" aralıkları; ayrıca kaynaktan doğrulanmadı)
| Tür | USCS | γ (kN/m³) | Parametre | İnce dane (%) | Ağırlık |
|---|---|---|---|---|---|
| Yumuşak kil | CH, CL | 16-18 | cu 10-35 kPa | 60-100 | 0,14 |
| Orta katı kil | CH, CL | 17,5-19 | cu 35-90 kPa | 55-95 | 0,16 |
| Katı-sert kil | CH, CL | 19-21 | cu 90-300 kPa | 50-95 | 0,16 |
| Silt | ML, MH | 17-19,5 | φ′ 26-32° | 50-90 | 0,10 |
| Gevşek kum | SP, SM | 17-18,5 | φ′ 28-32° | 3-35 | 0,14 |
| Sıkı kum | SP, SM, SW | 19-20,5 | φ′ 34-40° | 3-25 | 0,16 |
| Çakıl | GP, GM, GC | 20-22 | φ′ 36-42° | 2-20 | 0,14 |
| Dolgu | - | 16-18 | hesaba girmez | - | üstte, 0,3-3 m |

cu log-düzgün, diğerleri düzgün dağılımla çekilir. Kilde PL 15-30, PI 10-50, w = PL + LI × PI (LI yumuşakta 0,6-1, ortada 0,3-0,6, sertte 0-0,3). Silt PI 0-7.
**Bizim varsayımlarımız (belgede yok, kaynaksız, ekip gözden geçirmeli):** Es (MPa) silt 5-20, gevşek kum 10-25, sıkı kum 35-80, çakıl 60-150; kilde mv = 1 / (km × cu), km 60-150.

## Ölçüm modeli
| Adım | Kural | Kaynak |
|---|---|---|
| Kil | N60 = cu / k; k saha başına: eğitim U(3,5; 6,5), doğrulama U(2,5; 3,5) ∪ U(6,5; 8) | Stroud (1974) türü |
| Kum, silt, çakıl | saha başına (a) φ′ = √(20 (N1)60) + 20 veya (b) φ′ = 27,1 + 0,3 N60 − 0,00054 N60²; doğrulamada φ′'ye ±2° kayma | Hatanaka ve Uchida (1996); Peck, Hanson ve Thornburn (1974) |
| Gürültü | N60 × LN(0, σ), σ U(0,20; 0,35); derinlikle × (1 + a z), a U(0; 0,02) | belge |
| Ham N | N = N60 × 60 / ER, ER U(45; 90) % | belge |
| Refü | ham N > 50 ise 50 yazılır, penetrasyon (cm) ayrı sütunda | belge |

## Saha ve yapı
Katman 2-6 (dolgu dahil), sondaj 15-30 m, SPT her 1,5 m. Su 0,5-20 m (%15 kuru), okunan su gerçek ± 0,5 m. Kat 1-15, bodrum 0/1/2 (olasılık 0,5/0,35/0,15), D bodrumsuz 0,5-1,5 m, bodrumlu 3 × bodrum + 0,5-1,5 m (en çok 5 m). Taban basıncı q = kat × U(10; 16) + 15 kPa. PGA 0,10-0,60 g, Mw 6,0-7,8.

## Eksik ve kusurlu veri (gözlenen oranlar, 2.000 saha)
| | Hedef | Gözlenen |
|---|---|---|
| Deney yapılamamış | %3 | %3,0 |
| Refü | - | %8,5 |
| ER bilinmiyor (saha) | %30 | %31,4 |
| Su ölçümü eksik | %15 (kuru olmayanlarda) | %12,4 (bütün satırlarda) |
| γ, ince dane, w eksik | %50 | %52 |
| LL, PL eksik | %50 | %73 (kumda PL zaten yok) |
Eksikler doldurulmaz; her biri için `*_eksik` bayrağı vardır.

## Etiketler
Nokta: `cu_gercek`, `phi_gercek`, `Es_gercek`, `mv_gercek`, `qa_birim` (B = 1, D = 0,5, GS = 3, gerçek parametreyle; `kod/mekanik.py`).
Saha: `sinif4` ve ara değerler (`qa_tekil`, `qa_radye`, `s_tekil`, `s_radye`, `fs_min`, `sivi_derin`; `kod/karar4.py`).

## Gözlenen sınıf dağılımı ve bilinen sınırlılıklar
Sınıflar (2.000 saha): yüzeysel %41, kazıklı %41, radye + iyileştirme %14, radye %3.
- **Radye az çıkıyor.** Kilde radye taşıma gücü tekil temelinkinden biraz düşük olduğu için "tekil olmaz, radye olur" aralığı (qa_tekil/2 < q ≤ qa_radye) dardır. Karar 3'te de durum aynıdır. Eğitimde sınıf ağırlığı kullanılır; ekip radye kuralını net basınçla (q − γD) kurmayı tartışabilir.
- **Sıvılaşma sık** (sahaların yaklaşık üçte biri): PGA 0,6 g'ye kadar ve gevşek kum/silt sık. Sıvılaşan derinlik 15 m'yi geçerse kazıklı (iyileştirme sınırı ekip kararı bekliyor).
- Tek kuyulu sahalar üretilir; belgedeki çok kuyulu sahalar (kuyular arası ±0,5 m su farkı) henüz yok.
