# -*- coding: utf-8 -*-
"""Tam paketten seçilen parçayı açar. restorepkg çağrılmaz."""
import contextlib
import json
import os
import pwd
import re
import shutil
import subprocess
import tarfile

from engine.config import DATABASES_DIR, DBMAPTOOL, USER_DIR, WHMAPI
from engine.pieces import is_main_mail, member_rel, valid_piece


def account_home(account):
    home = "/home/%s" % account
    path = os.path.join(USER_DIR, account)
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as handle:
            for line in handle:
                if line.startswith("HOMEDIR="):
                    value = line.strip().split("=", 1)[1]
                    if value.startswith("/") and ".." not in value.split("/"):
                        home = value
    except OSError:
        pass
    return home


def contact_email(account):
    path = os.path.join(USER_DIR, account)
    found = ""
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as handle:
            for line in handle:
                if line.startswith("CONTACTEMAIL=") or (not found and line.startswith("EMAIL=")):
                    found = line.strip().split("=", 1)[1]
                    if line.startswith("CONTACTEMAIL=") and "@" in found:
                        return found
    except OSError:
        return ""
    return found if "@" in found else ""


def apply_selection(archive_path, account, selection):
    home = account_home(account)
    if not os.path.isdir(home):
        raise ValueError("Ev dizini bulunamadı.")
    preview = bool(selection.get("preview"))
    items = selection.get("items") or []
    if not items:
        raise ValueError("Geri yüklenecek parça seçilmedi.")
    wanted = []
    for item in items:
        kind = str(item.get("kind") or "")
        path = str(item.get("path") or "")
        if not valid_piece(kind, path):
            raise ValueError("Seçilen parça geçersiz.")
        wanted.append((kind, path))
    root = os.path.join(home, "cpbackup-onizleme") if preview else home
    mode = "r:gz" if archive_path.endswith(".gz") else "r:"
    applied = []
    with tarfile.open(archive_path, mode, encoding="utf-8", errors="surrogateescape") as archive:
        members = [(member_rel(member.name, account), member) for member in archive.getmembers()]
        for kind, path in wanted:
            if kind == "database" and not preview:
                _import_database(archive, members, path, account)
            elif kind == "ssl" and not preview:
                _install_ssl(archive, members, path, account)
            else:
                # Ev dizinini hesap sahibi değiştirebilir. Root yetkisiyle yazılırsa
                # araya konan bir bağlantı başka bir dosyayı ezebilir.
                with _as_account(account):
                    if preview:
                        _make_dirs(root, home)
                    _extract_match(archive, members, kind, path, root, preview)
            applied.append(path)
    return applied


@contextlib.contextmanager
def _as_account(account):
    user = pwd.getpwnam(account)
    if user.pw_uid == 0:
        raise ValueError("Hesap geçersiz.")
    groups = os.getgroups()
    uid, gid = os.geteuid(), os.getegid()
    try:
        os.setgroups([user.pw_gid])
        os.setegid(user.pw_gid)
        os.seteuid(user.pw_uid)
        yield
    finally:
        os.seteuid(uid)
        os.setegid(gid)
        os.setgroups(groups)


def _extract_match(archive, members, kind, wanted, root, preview):
    found = False
    for rel, member in members:
        if kind == "mainmail":
            if not is_main_mail(rel, member.isdir()):
                continue
        elif rel != wanted and not rel.startswith(wanted + "/"):
            continue
        found = True
        local = rel if preview else rel[len("homedir/"):]
        if member.isdir():
            _make_dirs(os.path.join(root, local), root, member.mode)
            continue
        folder = os.path.realpath(os.path.join(root, os.path.dirname(local)))
        _make_dirs(folder, root)
        target = os.path.join(folder, os.path.basename(local))
        if member.issym():
            if not os.path.lexists(target):
                os.symlink(member.linkname, target)
            continue
        if not (member.isfile() or member.islnk()):
            continue
        source = archive.extractfile(member)
        if source is None:
            continue
        if os.path.islink(target):
            os.unlink(target)
        try:
            handle = open(target, "wb")
        except PermissionError:
            os.unlink(target)
            handle = open(target, "wb")
        with handle:
            shutil.copyfileobj(source, handle)
        os.chmod(target, member.mode & 0o777)
    if not found:
        raise ValueError("Arşivde parça yok: %s" % wanted)


def _find_file(members, wanted):
    for rel, member in members:
        if rel == wanted and member.isfile():
            return member
    return None


def _import_database(archive, members, wanted, account):
    member = _find_file(members, wanted)
    if member is None:
        raise ValueError("Veritabanı dökümü bulunamadı.")
    name = os.path.basename(wanted)[:-4]
    if not re.match(r"^[A-Za-z0-9_-]+$", name):
        raise ValueError("Veritabanı adı geçersiz.")
    check = subprocess.run(
        ["mysql", "-Ne", "SELECT COUNT(*) FROM information_schema.schemata WHERE schema_name='%s'" % name],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if check.returncode != 0:
        raise ValueError("Veritabanı sunucusuna bağlanılamadı.")
    if check.stdout.strip() != b"0":
        if name not in _owned_databases(account):
            raise ValueError("%s veritabanı bu hesaba ait değil." % name)
    else:
        made = subprocess.run(["mysql", "-e", "CREATE DATABASE `%s`" % name], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if made.returncode != 0:
            raise ValueError("Veritabanı hazırlanamadı.")
        # Eşleme yapılmazsa yeni veritabanı müşterinin cPanel listesinde görünmez.
        subprocess.run([DBMAPTOOL, account, "--type", "mysql", "--dbs", name], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    load = subprocess.Popen(["mysql", name], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        shutil.copyfileobj(archive.extractfile(member), load.stdin)
        load.stdin.close()
    except BrokenPipeError:
        pass
    if load.wait() != 0:
        raise ValueError("%s veritabanı içeri alınamadı." % name)


def _owned_databases(account):
    try:
        with open(os.path.join(DATABASES_DIR, account + ".json"), "r", encoding="utf-8") as handle:
            return set((json.load(handle).get("MYSQL") or {}).get("dbs") or {})
    except (OSError, ValueError):
        return set()


def _owns_domain(account, domain):
    with open("/etc/userdomains", "r", encoding="utf-8", errors="replace") as handle:
        return any(line.strip() == "%s: %s" % (domain, account) for line in handle)


def _install_ssl(archive, members, wanted, account):
    domain = wanted.split("/", 1)[1]
    member = _find_file(members, wanted)
    if member is None:
        raise ValueError("%s sertifikası arşivde yok." % domain)
    if not _owns_domain(account, domain):
        raise ValueError("%s bu hesapta tanımlı değil. Önce alan adını ekleyin." % domain)
    text = archive.extractfile(member).read().decode("ascii", "replace")
    key = re.search(r"-----BEGIN ([A-Z ]*PRIVATE KEY)-----.*?-----END \1-----", text, re.S)
    certs = re.findall(r"-----BEGIN CERTIFICATE-----.*?-----END CERTIFICATE-----", text, re.S)
    if key is None or not certs:
        raise ValueError("%s sertifikası eksik." % domain)
    alive = subprocess.run(
        ["openssl", "x509", "-noout", "-checkend", "0"],
        input=certs[0].encode("ascii"),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if alive.returncode != 0:
        raise ValueError("%s sertifikasının süresi dolmuş. AutoSSL ile yenisini alın." % domain)
    body = {"domain": domain, "crt": certs[0], "key": key.group(0), "cab": "\n".join(certs[1:])}
    # Anahtar komut satırına yazılmaz, süreç listesinde görünmesin.
    proc = subprocess.run(
        [WHMAPI, "--input=json", "--output=json", "installssl"],
        input=json.dumps(body).encode("utf-8"),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    try:
        meta = json.loads(proc.stdout.decode("utf-8", "replace")).get("metadata") or {}
    except ValueError:
        meta = {}
    if not meta.get("result"):
        raise ValueError("%s sertifikası kurulamadı. %s" % (domain, str(meta.get("reason") or "")[:200]))


def _make_dirs(path, root, mode=0o755):
    """Eksik klasörleri açar. Var olan klasörün iznine dokunmaz."""
    path = os.path.realpath(path)
    root = os.path.realpath(root)
    if path != root and not path.startswith(root + os.sep):
        raise ValueError("Hedef ev dizininin dışında.")
    missing = []
    while path != root and not os.path.isdir(path):
        missing.append(path)
        path = os.path.dirname(path)
    for index, item in enumerate(reversed(missing)):
        os.mkdir(item)
        os.chmod(item, (mode if index == len(missing) - 1 else 0o755) & 0o777 | 0o700)
