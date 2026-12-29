"""Faz 5 (5D): Ağ 1 düzenlileştirme deneyleri (Taipei), tanh 8 ve relu 32-32.
deney_5d_ag2.py'nin Ağ 1 karşılığı.

Çalıştırma: python kod/deney_5d_ag1.py --gorev phi_tumu --motor numpy   (tam: 500 epoch, tohum 42-46)
            python kod/deney_5d_ag1.py --gorev cu --motor numpy
            python kod/deney_5d_ag1.py --hizli   (yalnız kodun çalıştığını dener)
Bayraklar deney_5b_ag1.py'den gelir (içe aktarılırken okunur).

Mimariler 5C'den: tanh 8 iki görevde de en düşük iç doğrulama kaybını verdi;
relu 32-32 parametresi satırından çok olan ağdır, düzenlileştirmenin büyük ağı
kurtarıp kurtarmadığını gösterir. Girdi: ham A seti.
Her ayarda yalnız bir düzenlileştirme açılır (Adam, η = 0,01, batch 16):
yok, erken durdurma (sabır 20 / 50), L2 (1e-4, 1e-3, 1e-2), dropout (0,2 / 0,5),
5 ilklendirmenin topluluğu. φ gürültüsü Ağ 2'ye özgüdür, burada yok.
Dış test katı kullanılmaz; bölmeler 5B ve 5C ile aynıdır.

Ölçütler (kat ve tohumlar üzerinden medyan):
  dogrulama        erken durdurmada geri yüklenen ağırlıkların kaybı, topluluk hariç
                   diğerlerinde son 50 epoch ortalaması
  model_dogrulama  eğitim sonunda eldeki ağırlıkların kaybı (ayarlar bununla kıyaslanır)
  yoktan_iyi       model_dogrulama'nın aynı bölmedeki "yok" ayarından düşük olduğu bölme sayısı
DİKKAT: erken durdurma, durma anını bu doğrulama kümesinden seçtiği için kendi
doğrulama kaybı iyimserdir; yoktan_iyi sayısı da bu yüzden şişkindir.

Çıktı: sonuclar/mlp_ag1_5d_{gorev}.csv, mlp_ag1_5d_{gorev}_bolme.csv,
       mlp_ag1_5d_{gorev}_kayip.csv.gz, mlp_ag1_5d_{gorev}_{ozet,egriler}.png,
       veri/islenmis/kontrol_mlp_ag1_5d_{gorev}.md
       --hizli modunda hepsi /tmp/5d_ag1_hizli altına yazılır.
"""
import platform
import sys
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import sklearn
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from degerlendirme import TOHUMLAR  # noqa: E402
from deney_5b_ag1 import AG, DTYPE, GOREV, HEDEF, HIZLI, KOK, MOTOR  # noqa: E402
from deney_5c_ag1 import SETLER, veri_bolmeleri  # noqa: E402

EPOCH = 20 if HIZLI else 500
SON = 5 if HIZLI else 50
ETA, BATCH = 1e-2, 16
KOK_CIKTI = Path("/tmp/5d_ag1_hizli") if HIZLI else KOK
AD = f"mlp_ag1_5d_{GOREV}"
N_GIRDI = len(SETLER["A"])
MIMARILER = {  # ad -> (katmanlar, aktivasyon)
    "tanh 8": ([N_GIRDI, 8, 1], "tanh"),
    "relu 32-32": ([N_GIRDI, 32, 32, 1], "relu"),
}
AYARLAR = {  # ad -> (ağ ayarı, egit ayarı)
    "yok": ({}, {}),
    "erken durdurma s=20": ({}, {"sabir": 5 if HIZLI else 20}),
    "erken durdurma s=50": ({}, {"sabir": 10 if HIZLI else 50}),
    "L2 1e-4": ({"l2": 1e-4}, {}),
    "L2 1e-3": ({"l2": 1e-3}, {}),
    "L2 1e-2": ({"l2": 1e-2}, {}),
    "dropout 0.2": ({"dropout": 0.2}, {}),
    "dropout 0.5": ({"dropout": 0.5}, {}),
}
TOPLULUK = "topluluk (5)"


def calistir(bolmeler, mimari, ayar):
    """Bir ayarı tüm kat ve tohumlarda eğitir: (bölme satırları, ham kayıp tablosu)."""
    katmanlar, gizli = MIMARILER[mimari]
    ag_ayar, egit_ayar = AYARLAR[ayar]
    durdu = "sabir" in egit_ayar
    egriler, satirlar = [], []
    for kat, tohum, X, y, Xd, yd in bolmeler:
        ag = AG(katmanlar, gizli=gizli, tohum=tohum, **ag_ayar)
        g = ag.egit(X, y, Xd, yd, optimizer="adam", eta=ETA, batch=BATCH,
                    epoch=EPOCH, **egit_ayar)
        e, d = np.array(g["egitim"]), np.array(g["dogrulama"])
        egriler.append(pd.DataFrame({"mimari": mimari, "ayar": ayar, "kat": kat,
                                     "tohum": tohum, "epoch": np.arange(1, len(e) + 1),
                                     "egitim": e, "dogrulama": d}))
        son = ag.veri_kaybi(ag.tahmin(Xd), yd)
        satirlar.append({"kat": kat, "tohum": tohum,
                         "egitim": ag.veri_kaybi(ag.tahmin(X), y),
                         "dogrulama": son if durdu else d[-SON:].mean(),
                         "model_dogrulama": son,
                         "kullanilan_epoch": g["en_iyi_epoch"] + 1 if durdu else len(e)})
    return satirlar, pd.concat(egriler, ignore_index=True)


def topluluk(bolmeler, mimari):
    """Her bölmede 5 ilklendirme (42-46) eğitilir, tahminlerin ortalaması alınır."""
    katmanlar, gizli = MIMARILER[mimari]
    satirlar = []
    for kat, tohum, X, y, Xd, yd in bolmeler:
        aglar = []
        for ilk in TOHUMLAR[:2] if HIZLI else TOHUMLAR:
            ag = AG(katmanlar, gizli=gizli, tohum=ilk)
            ag.egit(X, y, optimizer="adam", eta=ETA, batch=BATCH, epoch=EPOCH)
            aglar.append(ag)

        def kayip(Xg, yg):
            return ag.veri_kaybi(np.mean([a.tahmin(Xg) for a in aglar], axis=0), yg)

        dog = kayip(Xd, yd)
        satirlar.append({"kat": kat, "tohum": tohum, "egitim": kayip(X, y), "dogrulama": dog,
                         "model_dogrulama": dog, "kullanilan_epoch": EPOCH})
    return satirlar


def main():
    (KOK_CIKTI / "sonuclar").mkdir(parents=True, exist_ok=True)
    (KOK_CIKTI / "veri" / "islenmis").mkdir(parents=True, exist_ok=True)
    basla = time.perf_counter()
    b, boylar = veri_bolmeleri(SETLER["A"])
    taban = boylar["taban"].median()
    print(f"{GOREV}, motor {MOTOR} ({DTYPE}), {len(b)} bölme, en çok {EPOCH} epoch, "
          f"gürültü tabanı {taban:.4f}")
    ozetler, bolme_tablolari, kayiplar = [], [], []

    for mimari, (katmanlar, gizli) in MIMARILER.items():
        n_par = AG(katmanlar, gizli=gizli).parametre_sayisi()
        yok = None
        for ayar in [*AYARLAR, TOPLULUK]:
            if ayar == TOPLULUK:
                satirlar = topluluk(b, mimari)
            else:
                satirlar, egri = calistir(b, mimari, ayar)
                kayiplar.append(egri)
            t = pd.DataFrame(satirlar)
            if ayar == "yok":
                yok = t["model_dogrulama"]
            m = t.drop(columns=["kat", "tohum"]).median()
            iyi = int((t["model_dogrulama"] < yok).sum())
            ozetler.append({"mimari": mimari, "ayar": ayar, "parametre": n_par,
                            "n_calisma": len(t), **m.to_dict(), "yoktan_iyi": iyi})
            t.insert(0, "ayar", ayar)
            t.insert(0, "mimari", mimari)
            bolme_tablolari.append(t)
            print(f"{mimari:10s} {ayar:20s} eğitim {m.egitim:.4f}  doğrulama {m.dogrulama:.3f}  "
                  f"model {m.model_dogrulama:.3f}  epoch {m.kullanilan_epoch:.0f}  "
                  f"yok'tan iyi {iyi}/{len(t)}", flush=True)

    ozet = pd.DataFrame(ozetler)
    kayip = pd.concat(kayiplar, ignore_index=True)
    sonuclar = KOK_CIKTI / "sonuclar"
    ozet.round(5).to_csv(sonuclar / f"{AD}.csv", index=False)
    pd.concat(bolme_tablolari, ignore_index=True).round(5).to_csv(
        sonuclar / f"{AD}_bolme.csv", index=False)
    kayip.to_csv(sonuclar / f"{AD}_kayip.csv.gz", index=False, float_format="%.5g")

    fig, eksenler = plt.subplots(1, 2, figsize=(12, 5), sharey=True, sharex=True)
    for eksen, mimari in zip(eksenler, MIMARILER):
        t = ozet[ozet.mimari == mimari]
        y = np.arange(len(t))
        eksen.barh(y - 0.2, t.egitim, 0.4, label="iç eğitim")
        eksen.barh(y + 0.2, t.model_dogrulama, 0.4, label="iç doğrulama")
        eksen.axvline(taban, color="gray", ls=":", label="gürültü tabanı")
        eksen.set_yticks(y, t.ayar)
        eksen.set(title=mimari, xlabel="kayıp (eğitim sonundaki model, medyan)")
    eksenler[0].invert_yaxis()
    fig.legend(*eksenler[0].get_legend_handles_labels(), loc="lower center", ncol=3)
    fig.suptitle(f"Ağ 1, {GOREV}: düzenlileştirme (erken durdurmanın doğrulaması iyimser)")
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(sonuclar / f"{AD}_ozet.png", dpi=150)
    plt.close(fig)

    fig, eksenler = plt.subplots(1, 2, figsize=(12, 4), sharey=True)
    for eksen, mimari in zip(eksenler, MIMARILER):
        for ayar in ("yok", "L2 1e-3", "L2 1e-2", "dropout 0.2", "dropout 0.5"):
            t = kayip[(kayip.mimari == mimari) & (kayip.ayar == ayar)]
            med = t.groupby("epoch")["dogrulama"].median()
            eksen.plot(med.index, med, label=ayar)
        eksen.set(title=f"{mimari}: iç doğrulama", xlabel="epoch", yscale="log")
    eksenler[0].set_ylabel("kayıp (ölçekli, 1/2 MSE)")
    eksenler[0].legend(fontsize=8)
    fig.suptitle(f"Ağ 1, {GOREV}")
    fig.tight_layout()
    fig.savefig(sonuclar / f"{AD}_egriler.png", dpi=150)
    plt.close(fig)

    sure = time.perf_counter() - basla
    (KOK_CIKTI / "veri" / "islenmis" / f"kontrol_{AD}.md").write_text(f"""# Kontrol notu: Ağ 1 MLP, 5D düzenlileştirme ({GOREV})

Betik: `kod/deney_5d_ag1.py --gorev {GOREV} --motor {MOTOR}{' --hizli' if HIZLI else ''}`. tanh 8 ve relu 32-32, Adam, η = {ETA}, batch {BATCH}, en çok {EPOCH} epoch.
Her ayarda tek düzenlileştirme. Girdi A seti: {', '.join(SETLER['A'])}.
Tohumlar {sorted({x[1] for x in b})}, 5 dış kat, saha bazlı iç doğrulama (bölmeler 5B ve 5C ile aynı). Dış test katı kullanılmadı.
Girdiler ve hedef {HEDEF} iç eğitim satırlarından ölçeklendi; kayıplar ölçekli birimdedir (1/2 MSE). Değerler kat ve tohumlar üzerinden medyandır.
Ayarlar `model_dogrulama` ile kıyaslanır; `yoktan_iyi` aynı bölmede düzenlileştirmesiz ağdan iyi çıkan bölme sayısıdır.
Erken durdurmanın doğrulama kaybı, durma anı aynı kümeden seçildiği için iyimserdir; L2, dropout ve toplulukla doğrudan sıralanmaz.
L2 ve dropout yalnız eğitimi etkiler; raporlanan kayıplara L2 cezası dahil değildir.
φ girdisine gürültü Ağ 2'ye özgüdür, burada denenmedi. Batch normalization kullanılmadı (sığ ağ, küçük batch).

Ağ 1'in φ ve cu etiketleri ölçüm değil, korelasyonla üretilmiş zayıf etiketlerdir; sonuçlar formülün yeniden öğrenilmesini gösterir.
Gürültü tabanı (medyan): {taban:.4f}. Eğitim kaybı bunun altındaysa ağ etiket gürültüsünü ezberliyor demektir.
İç doğrulama {boylar['dogrulama'].min()}–{boylar['dogrulama'].max()} satır ve {boylar['saha'].min()}–{boylar['saha'].max()} sahadır; gürültülüdür.

Motor: {MOTOR}, {DTYPE}.
Ortam: Python {platform.python_version()}, numpy {np.__version__}, pandas {pd.__version__}, \
scikit-learn {sklearn.__version__}, matplotlib {matplotlib.__version__}, torch {torch.__version__}, {platform.platform()}.
Toplam süre: {sure:.0f} s.
""", encoding="utf-8")
    print(f"\nBitti: {KOK_CIKTI}  ({sure:.0f} s)")


if __name__ == "__main__":
    main()
