<div align="center">

<img src="docs/assets/banner.svg" alt="cPBackup: backup and restore for cPanel and WHM" width="100%">

<br>

**Back up cPanel accounts, send them to the storage you choose, and restore them from the panel.**

[![Version](https://img.shields.io/badge/version-1.2.0-ff6c2c)](CHANGELOG.md)
![Panel](https://img.shields.io/badge/panel-cPanel%20%2F%20WHM-241f20)
![Python](https://img.shields.io/badge/python-3-3776ab?logo=python&logoColor=white)
![React](https://img.shields.io/badge/ui-React%2018-149eca?logo=react&logoColor=white)
[![License](https://img.shields.io/badge/license-MIT-2ea44f)](LICENSE)

[Installation](#installation) ·
[Features](#features) ·
[Changelog](CHANGELOG.md) ·
[**Türkçe**](README.md)

</div>

---

cPBackup is a JetBackup alternative for cPanel/WHM servers. The administrator defines destinations and backup jobs in WHM. Customers create their own backups in cPanel and restore them when allowed.

Packages are built with cPanel’s own tools, `pkgacct` and `restorepkg`. A full backup is a standard `cpmove` archive.

> [!NOTE]
> The interface and the detailed guides are in Turkish.

## Features

| | |
| --- | --- |
| 🗓️ **Scheduled backups** | Daily or weekly jobs, account selection, retention count, and a size cap per account |
| 🧩 **Selectable content** | Nine content boxes, including files, databases, email, FTP, cron, domains, and SSL |
| ♻️ **Full restore** | From WHM or cPanel, confirmed by typing the account name |
| 🔍 **Partial restore** | Pick site files, databases, mailboxes, or SSL separately. Preview leaves the live site untouched |
| 👤 **Customer screen** | Customers create and restore their own backups, and delete their manual ones |
| 🔒 **Lock and retry** | Protect a backup from rotation, or retry only the accounts that failed |
| ⚙️ **Resource control** | Load limit, CPU and disk priority. One account is processed at a time |
| ✉️ **Notifications** | Run summary for the administrator, optional result emails for account owners |

### Supported destinations

| Destination | Connection |
| --- | --- |
| FTP / FTPS | Username and password, optional TLS |
| Amazon S3 | Access key |
| S3-compatible storage | Wasabi, DigitalOcean Spaces, Backblaze B2, and custom endpoints |
| Google Drive, Dropbox, OneDrive | OAuth with your own application |

## Screenshots

<img src="docs/assets/ekran-ozet.png" alt="WHM overview" width="100%">

<table>
<tr>
<td width="50%" valign="top"><b>Partial restore</b><br><br><img src="docs/assets/ekran-geri.png" alt="Partial restore"></td>
<td width="50%" valign="top"><b>Customer screen (cPanel)</b><br><br><img src="docs/assets/ekran-musteri.png" alt="Customer screen (cPanel)"><br><br><b>Backup jobs</b><br><br><img src="docs/assets/ekran-gorevler.png" alt="Backup jobs"></td>
</tr>
</table>

<sub>Accounts and server names shown are sample data.</sub>

## How it works

```mermaid
flowchart LR
    A["WHM job<br>or customer request"] --> B["Queue"]
    B --> C["pkgacct<br>packaging"]
    C --> D["Temporary space"]
    D --> E[("FTP · S3 · Cloud")]
    E --> F["restorepkg<br>full restore"]
    E --> G["Partial<br>restore"]
```

The temporary copy on the server is removed once the upload is verified.

## Installation

Run as **root** on the server:

```bash
git clone https://github.com/webifytr/cpbackup.git /root/cpbackup
cd /root/cpbackup
bash install.sh
```

Then:

1. Open **cPBackup** in the WHM side menu.
2. Add your storage under **FTP hedefleri → Hedef ekle** and test it with **Bağlantıyı sına**.
3. Create your first job under **Görevler → Görev ekle**.

> [!TIP]
> If the customer icon is missing, enable **cPBackup Yedekler** for the package in WHM → Feature Manager.

**Requirements:** cPanel/WHM with a root shell, `/usr/bin/python3`, `rsync`, and an FTP, S3, or cloud account. Node.js is needed only to rebuild the interface.

### Updating

```bash
cd /root/cpbackup
git pull
bash install.sh
```

Jobs, destinations, and history are kept.

> [!WARNING]
> Updating restarts the service and interrupts any package in progress. Update while the queue is empty.

### Uninstalling

| Command | Result |
| --- | --- |
| `bash uninstall.sh` | Removes the program, keeps the database |
| `bash uninstall.sh --purge` | Also removes the database and temporary space |

Remote backup files stay in both cases.

## Security

- Destination passwords are stored encrypted with AES-256 and never shown again in the interface.
- Each server generates its own key. The key and database are readable by root only.
- Customers see only their own account and cannot delete scheduled backups.
- This repository contains no passwords, keys, databases, or logs.

> [!IMPORTANT]
> The backup archives themselves are not encrypted. Restrict access to your storage destination.

## Limits

- No incremental backups, SFTP, or SSH transport.
- Accounts are not processed in parallel. Suspended accounts are skipped.
- No reseller panel.
- Manual backups are deleted after 48 hours.
- Logs, API tokens, and bandwidth data are not included in packages.

## Documentation

- [Installation guide](docs/kurulum.md) (Turkish)
- [Usage guide](docs/kullanim.md) (Turkish)
- [Changelog](CHANGELOG.md)

## License

cPBackup is released under the [MIT License](LICENSE). You are free to use, modify, and distribute it. The software comes without warranty.
