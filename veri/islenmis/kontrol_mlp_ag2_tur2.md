# Kontrol notu: Ağ 2 MLP, dış test sonucu

Betik: `kod/degerlendir_mlp_ag2.py`. Ayarlar koşudan önce kilitlendi: Adam, η = 0,01, batch 16,
en çok 500 epoch, erken durdurma sabır 50, tanh + Xavier. Tohumlar 42-46, yayın bazlı katlar.
`mlp`: mimari her dış katta yalnız o katın iç doğrulamasıyla seçildi: {0: 'tanh 8-8', 1: 'tanh 32-32', 2: 'tanh 32-32', 3: 'tanh 32-32', 4: 'tanh 32-32'}.
Girdiler: phi, gama, ln B, D/B, L/B (ikinci tur, ilk tur görüldükten sonra).
Medyan iç doğrulama kaybı (seçilen mimariler): 0.030.
`mlp_tanh_8_8`: sabit 8-8. Medyan en iyi epoch: 30.

Sınırlılıklar: optimizer, η ve aday mimariler tüm katların iç doğrulama sonuçlarıyla seçildi; bir
katın test satırları diğer katların eğitiminde olduğundan seçim tam iç içe (nested) değildir.
MLP dış eğitimin yaklaşık %80'iyle, baseline'lar tamamıyla eğitildi.

Ortam: Python 3.13.18, numpy 2.5.5, pandas 3.1.1, scikit-learn 1.9.1, matplotlib 3.11.2, Linux-6.6.159+-x86_64-with-glibc2.39.

## Sonradan inceleme (sonuç görüldükten sonra; model seçiminde kullanılmadı)

Ağaç modellerindeki büyük hata kat 0'da (Gandhi 2003, B 0,06-0,15 m). Random Forest, tohum 42,
kat 0 MdAPE: ham girdiler %28,8; yalnız ln B %28,8; yalnız D/B %723; ikisi %723.
Neden D yerine D/B: bu küçük temellerde D/B 0,5-1,0 iken mutlak D 0,03-0,15 m'dir. D çıkınca
mutlak derinlik bilgisi kayboluyor ve ağaçlar bu satırları gömülü büyük temellere benzetiyor.
