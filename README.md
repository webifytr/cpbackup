<div align="center">

<img src="docs/assets/banner.svg" alt="cPBackup: cPanel ve WHM için yedekleme ve geri yükleme" width="100%">

<br>

**cPanel hesaplarını yedekleyin, istediğiniz depoya gönderin, panelden geri yükleyin.**

[![Sürüm](https://img.shields.io/badge/s%C3%BCr%C3%BCm-1.2.0-ff6c2c)](CHANGELOG.md)
![Panel](https://img.shields.io/badge/panel-cPanel%20%2F%20WHM-241f20)
![Python](https://img.shields.io/badge/python-3-3776ab?logo=python&logoColor=white)
![React](https://img.shields.io/badge/aray%C3%BCz-React%2018-149eca?logo=react&logoColor=white)
[![Lisans](https://img.shields.io/badge/lisans-MIT-2ea44f)](LICENSE)

[Kurulum](#kurulum) ·
[Özellikler](#özellikler) ·
[Kullanım kılavuzu](docs/kullanim.md) ·
[Değişiklikler](CHANGELOG.md) ·
[**English**](README.en.md)

</div>

---

cPBackup, cPanel/WHM sunucuları için JetBackup’a alternatif bir yedekleme eklentisidir. Yönetici, WHM’de hedefleri ve yedek görevlerini tanımlar. Müşteri kendi yedeğini cPanel’den alır ve izin verilmişse geri yükler.

Paketler cPanel’in kendi araçlarıyla (`pkgacct` ve `restorepkg`) hazırlanır. Tam yedek, standart bir `cpmove` arşividir.

## Özellikler

| | |
| --- | --- |
| 🗓️ **Zamanlanmış yedek** | Günlük veya haftalık görev, hesap seçimi, saklama adedi ve hesap başına boyut tavanı |
| 🧩 **Seçmeli içerik** | Dosya, veritabanı, e-posta, FTP, cron, alan adı ve SSL dahil dokuz içerik kutusu |
| ♻️ **Tam geri yükleme** | WHM’den veya cPanel’den, hesap adı yazılarak onaylanır |
| 🔍 **Parça geri yükleme** | Site dosyaları, veritabanı, e-posta veya SSL ayrı ayrı seçilir. Önizleme canlı siteye dokunmaz |
| 👤 **Müşteri ekranı** | Müşteri kendi yedeğini alır, geri yükler ve elle aldığı yedeği siler |
| 🔒 **Kilit ve yeniden deneme** | Önemli yedeği silinmeye karşı kilitleyin, yalnız hatalı hesapları yeniden deneyin |
| ⚙️ **Kaynak kontrolü** | Yük sınırı, CPU ve disk önceliği. Aynı anda tek hesap işlenir |
| ✉️ **Bildirim** | Yöneticiye tur özeti, isteğe bağlı olarak hesap sahibine sonuç postası |

### Desteklenen hedefler

| Hedef | Bağlantı |
| --- | --- |
| FTP / FTPS | Kullanıcı adı ve parola, isteğe bağlı TLS |
| Amazon S3 | Erişim anahtarı |
| S3 uyumlu depo | Wasabi, DigitalOcean Spaces, Backblaze B2 ve özel uç noktalar |
| Google Drive, Dropbox, OneDrive | Kendi uygulamanızla OAuth |

## Ekran görüntüleri

<img src="docs/assets/ekran-ozet.png" alt="WHM özeti" width="100%">

<table>
<tr>
<td width="50%" valign="top"><b>Parça geri yükleme</b><br><br><img src="docs/assets/ekran-geri.png" alt="Parça geri yükleme"></td>
<td width="50%" valign="top"><b>Müşteri ekranı (cPanel)</b><br><br><img src="docs/assets/ekran-musteri.png" alt="Müşteri ekranı (cPanel)"><br><br><b>Yedek görevleri</b><br><br><img src="docs/assets/ekran-gorevler.png" alt="Yedek görevleri"></td>
</tr>
</table>

<sub>Görüntülerdeki hesaplar ve sunucu adları örnektir.</sub>

## Nasıl çalışır?

```mermaid
flowchart LR
    A["WHM görevi<br>veya müşteri isteği"] --> B["Kuyruk"]
    B --> C["pkgacct<br>paketleme"]
    C --> D["Geçici alan"]
    D --> E[("FTP · S3 · Bulut")]
    E --> F["restorepkg<br>tam geri yükleme"]
    E --> G["Parça<br>geri yükleme"]
```

Paket hedefe yüklenip doğrulandıktan sonra sunucudaki geçici kopya silinir.

## Kurulum

Sunucuda **root** olarak çalıştırın:

```bash
git clone https://github.com/webifytr/cpbackup.git /root/cpbackup
cd /root/cpbackup
bash install.sh
```

Ardından:

1. WHM sol menüsünden **cPBackup** ekranını açın.
2. **FTP hedefleri → Hedef ekle** ile deponuzu tanımlayın ve **Bağlantıyı sına** deyin.
3. **Görevler → Görev ekle** ile ilk yedek görevinizi oluşturun.

> [!TIP]
> Müşteri simgesi görünmüyorsa WHM → Feature Manager içinde **cPBackup Yedekler** özelliğini ilgili pakete açın.

<details>
<summary><b>Gereksinimler</b></summary>

<br>

| Parça | Koşul |
| --- | --- |
| Panel | cPanel/WHM ve root kabuğu |
| Python | `/usr/bin/python3` |
| rsync | Kurulum betiği dosyaları bununla kopyalar |
| Paketleme | `/usr/local/cpanel/bin/pkgacct` ve `restorepkg` |
| Hedef | FTP, S3 veya bir bulut hesabı |
| Node.js | Yalnız arayüzü yeniden derlemek için |

</details>

### Güncelleme

```bash
cd /root/cpbackup
git pull
bash install.sh
```

Görevler, hedefler ve geçmiş korunur.

> [!WARNING]
> Güncelleme servisi yeniden başlatır ve o sırada süren paketleme kesilir. Kuyruk boşken güncelleyin.

### Kaldırma

| Komut | Sonuç |
| --- | --- |
| `bash uninstall.sh` | Programı kaldırır, kayıt veritabanını bırakır |
| `bash uninstall.sh --purge` | Veritabanını ve geçici alanı da siler |

Uzaktaki yedek dosyaları iki durumda da kalır.

## Güvenlik

- Hedef parolaları AES-256 ile şifrelenerek saklanır ve arayüzde geri gösterilmez.
- Her sunucu kendi anahtarını üretir. Anahtar ve veritabanı yalnız root’a açıktır.
- Müşteri yalnız kendi hesabının kayıtlarını görür ve zamanlanmış yedekleri silemez.
- Depoda parola, anahtar, veritabanı veya günlük bulunmaz.

> [!IMPORTANT]
> Yedek arşivlerinin kendisi şifrelenmez. Depolama hedefinize erişimi sınırlı tutun.

## Sınırlar

- Artımlı yedek, SFTP ve SSH aktarımı yoktur.
- Aynı anda birden fazla hesap işlenmez. Askıdaki hesap yedeklenmez.
- Bayi paneli yoktur.
- Elle alınan yedekler 48 saat sonra silinir.
- Günlükler, API belirteçleri ve bant genişliği verisi pakete girmez.

## Belgeler

| Belge | İçerik |
| --- | --- |
| [Kurulum kılavuzu](docs/kurulum.md) | Kurulum, yükseltme, izinler ve sorun giderme |
| [Kullanım kılavuzu](docs/kullanim.md) | WHM ve cPanel ekranları, hedefler, görevler |
| [Değişiklik günlüğü](CHANGELOG.md) | Sürüm notları |

## Geliştirme

<details>
<summary><b>Dizin yapısı</b></summary>

<br>

```text
.
├── engine/        Python işçisi, API ve hedef sürücüleri
├── ui/            React kaynağı ve derlenmiş dist
├── panel/         WHM ve cPanel CGI, AdminBin, systemd, simgeler
├── docs/          Kılavuzlar
├── install.sh
└── uninstall.sh
```

Kurulu sunucuda:

| Yol | İş |
| --- | --- |
| `/opt/cpbackup/engine` | İşçi ve API |
| `/opt/cpbackup/ui/dist` | Arayüz |
| `/opt/cpbackup/data` | Veritabanı ve şifreleme anahtarı |
| `/opt/cpbackup/logs/cpbackup.log` | İşçi günlüğü |
| `/home/cpbackup-spool` | Geçici paket alanı |

</details>

<details>
<summary><b>Arayüzü yeniden derlemek</b></summary>

<br>

Node.js 20 gerekir. Çıktı `ui/dist` içine yazılır.

```bash
cd ui
npm ci
npm run build
```

</details>

Sürüm numarası `engine/config.py` içindeki `VERSION` değeridir ve [Semantic Versioning](https://semver.org/lang/tr/) kurallarına uyar.

## Lisans

cPBackup [MIT lisansı](LICENSE) ile dağıtılır. Ücretsiz kullanabilir, değiştirebilir ve dağıtabilirsiniz. Yazılım garanti verilmeden sunulur.
