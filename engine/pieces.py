# -*- coding: utf-8 -*-
"""Yedek içeriğini site, veritabanı, e-posta ve SSL gruplarına ayırır."""
import re

_DOMAIN = re.compile(r"^[a-z0-9*](?:[a-z0-9_-]*\.)+[a-z0-9-]+$", re.IGNORECASE)
_DATABASE = re.compile(r"^mysql/[^/]+\.sql$")
_INDEX = ("index.php", "index.html", "index.htm")
# Panelin ürettiği klasörler. Müşterinin geri yüklemek isteyeceği içerik değildir.
_SKIP = {"mail", "etc", "ssl", "tmp", "logs", "access-logs", "public_ftp", "lscache", "www", "cpbackup-onizleme"}


def member_rel(name, account):
    """Arşivdeki yolu kök klasörden arındırır. Kök HESAP veya cpmove-HESAP olur."""
    parts = [part for part in str(name or "").replace("\\", "/").split("/") if part not in ("", ".")]
    if parts and (parts[0] == account or parts[0].startswith("cpmove-")):
        parts = parts[1:]
    if ".." in parts:
        return ""
    return "/".join(parts)


def valid_piece(kind, path):
    parts = path.split("/")
    if not path or any(part in ("", ".", "..") for part in parts):
        return False
    if kind in ("file", "dir"):
        return len(parts) > 1 and parts[0] == "homedir"
    if kind == "database":
        return bool(_DATABASE.match(path))
    if kind == "mailbox":
        return len(parts) == 4 and path.startswith("homedir/mail/")
    if kind == "mainmail":
        return path == "homedir/mail"
    if kind == "ssl":
        return len(parts) == 2 and parts[0] == "apache_tls" and bool(_DOMAIN.match(parts[1]))
    return False


def is_main_mail(rel, is_dir=False):
    """Alan adı klasörlerinin dışında kalan, hesabın kendi posta kutusu."""
    parts = rel.split("/")
    if parts[:2] != ["homedir", "mail"] or len(parts) < 3:
        return False
    if len(parts) == 3:
        return not is_dir or parts[2] in ("cur", "new", "tmp") or parts[2].startswith(".")
    return parts[2] in ("cur", "new", "tmp") or parts[2].startswith(".")


def group_rows(rows, account):
    folders = {}
    sites = {"public_html"}
    databases = []
    mailboxes = {}
    main_mail = None
    certs = []
    for kind, raw, size in rows:
        rel = member_rel(raw, account)
        size = int(size or 0)
        parts = rel.split("/")
        if kind == "database":
            if valid_piece(kind, rel):
                databases.append(_item(kind, rel, parts[-1][:-4], size))
        elif kind == "mailbox":
            if is_main_mail(rel):
                main_mail = (main_mail or 0) + size
            elif len(parts) == 4 and _DOMAIN.match(parts[2]) and not parts[3].startswith("."):
                mailboxes[rel] = mailboxes.get(rel, 0) + size
        elif kind == "file" and valid_piece("ssl", rel):
            certs.append(_item("ssl", rel, parts[1], size))
        elif parts[0] == "homedir" and len(parts) > 1:
            name = parts[1]
            if name.startswith(".") or name in _SKIP:
                continue
            if len(parts) == 2 and kind != "dir":
                continue
            folders[name] = folders.get(name, 0) + size
            if len(parts) == 3 and parts[2].lower() in _INDEX or _DOMAIN.match(name):
                sites.add(name)
    site_items = []
    other_items = []
    for name in sorted(folders, key=lambda text: (text != "public_html", text)):
        label = "Ana site (public_html)" if name == "public_html" else name
        item = _item("dir", "homedir/" + name, label, folders[name])
        (site_items if name in sites else other_items).append(item)
    mail_items = []
    for rel in sorted(mailboxes):
        parts = rel.split("/")
        mail_items.append(_item("mailbox", rel, "%s@%s" % (parts[3], parts[2]), mailboxes[rel]))
    if main_mail:
        mail_items.append(_item("mainmail", "homedir/mail", "Ana hesap kutusu (%s)" % account, main_mail))
    groups = (
        ("site", "Site dosyaları", site_items),
        ("database", "Veritabanları", sorted(databases, key=lambda item: item["label"])),
        ("mail", "E-posta", mail_items),
        ("ssl", "SSL sertifikaları", sorted(certs, key=lambda item: item["label"])),
        ("other", "Diğer klasörler", other_items),
    )
    return [
        {"id": key, "label": label, "size_bytes": sum(item["size_bytes"] for item in items), "items": items}
        for key, label, items in groups
        if items
    ]


def _item(kind, path, label, size):
    return {"kind": kind, "path": path, "label": label, "size_bytes": size}
