# Kontrol notu: Ağ 1 MLP, 5B optimizasyon (phi_tumu)

Betik: `kod/deney_5b_ag1.py --gorev phi_tumu --motor torch`. Ağ [5, 16, 16, 1], ReLU, He. Tohumlar [42, 43, 44, 45, 46], 5 dış kat,
her dış eğitim katından saha bazlı yaklaşık %20 iç doğrulama. Dış test katı kullanılmadı.
Girdiler (A seti: spt_n, derinlik_m, yasu_derinligi_m, gama_kullanilan, pi) ve hedef φ iç eğitim satırlarından ölçeklendi; kayıplar ölçekli birimdedir.
Özet değerler kat ve tohumlar üzerinden medyandır. Epoch: 500. Gradyan kırpma uygulanmadı.
10 katmanlı sigmoid/ReLU gradyan gösterimi Ağ 2'de yapıldı (`kontrol_mlp_ag2_5b.md`), burada tekrarlanmadı.

Ağ 1'in φ ve cu etiketleri ölçüm değil, korelasyonla üretilmiş zayıf etiketlerdir; sonuçlar formülün yeniden öğrenilmesini gösterir.
Ağ 1 ve Ağ 2 kayıpları farklı ölçekli/farklı görevlerdir, karşılaştırılamaz.
İç doğrulama yaklaşık 2 sahadan oluşur; doğrulama kaybı gürültülüdür.
Bölme başına ölçülen: iç eğitim 84–102 satır, iç doğrulama 23–34 satır ve 1–5 saha (medyan 2).

NumPy/PyTorch tutarlılığı (gerçek veri, kat 0, tohum 42, aynı başlangıç ağırlığı, float64, Adam η = 0,01, tam batch, 10 epoch):
epoch başına eğitim kaybında en büyük fark 1.11e-16 (sınır 1e-05).

Motor: torch, float32.
Ortam: Python 3.13.18, numpy 2.5.5, pandas 3.1.1, scikit-learn 1.9.1, matplotlib 3.11.2, torch 2.15.0+cu132, Linux-6.6.159+-x86_64-with-glibc2.39.
Toplam süre: 2522 s.
