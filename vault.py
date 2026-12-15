import hmac, json, os, secrets, string, tempfile, time, uuid
from pathlib import Path
from argon2.low_level import hash_secret_raw, Type
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

HEADER = b"claviger-v1"  # versione del formato, autenticata da GCM
PATH = Path.home() / ".claviger" / "vault.clv"
SALT_SIZE = 16
NONCE_SIZE = 12
TAG_SIZE = 16

class VaultError(Exception):
    """Errore con chiave traducibile: la GUI la traduce nella lingua scelta."""
    def __init__(self, key, **params):
        super().__init__(key)
        self.key, self.params = key, params

def derive(password, salt):
    if not isinstance(password, str):
        raise TypeError("La password deve essere una stringa")
    return hash_secret_raw(password.encode("utf-8"), salt, time_cost=3, memory_cost=65536,
                           parallelism=4, hash_len=32, type=Type.ID)

def _atomic_write(path, data):
    """Scrive nella stessa directory e sostituisce il file solo a scrittura completata."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    temp_path = Path(temp_name)
    try:
        # Permessi restrittivi sui sistemi POSIX; su Windows valgono gli ACL della directory.
        if os.name == "posix":
            os.fchmod(fd, 0o600)
        with os.fdopen(fd, "wb") as stream:
            fd = -1
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp_path, path)
        if os.name == "posix":
            try:
                dir_fd = os.open(path.parent, os.O_RDONLY)
                try:
                    os.fsync(dir_fd)
                finally:
                    os.close(dir_fd)
            except OSError:
                pass  # non tutti i filesystem supportano fsync sulle directory
    finally:
        if fd != -1:
            os.close(fd)
        try:
            temp_path.unlink(missing_ok=True)
        except OSError:
            pass

def _decode_payload(plain):
    try:
        payload = json.loads(plain.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise VaultError("err_corrupt")

    # Il formato storico era una lista di voci; il formato corrente è un oggetto.
    if isinstance(payload, list):
        entries, categories = payload, []
    elif isinstance(payload, dict):
        entries = payload.get("entries")
        categories = payload.get("categories", [])
    else:
        raise VaultError("err_corrupt")

    if not isinstance(entries, list) or not isinstance(categories, list):
        raise VaultError("err_corrupt")
    if any(not isinstance(category, str) for category in categories):
        raise VaultError("err_corrupt")
    seen_ids = set()
    for entry in entries:
        if not isinstance(entry, dict) or not isinstance(entry.get("password"), str):
            raise VaultError("err_corrupt")
        entry_id = entry.get("id")
        if entry_id is not None:
            if not isinstance(entry_id, str) or entry_id in seen_ids:
                raise VaultError("err_corrupt")
            seen_ids.add(entry_id)
    return entries, categories

class Vault:
    def __init__(self, path, key, salt, entries, categories=None):
        self.path, self.key, self.salt, self.entries = Path(path), key, salt, entries
        self.categories = list(categories or [])

    @classmethod
    def create(cls, password, path=PATH):
        path = Path(path)
        if path.exists():
            raise VaultError("err_exists")
        salt = secrets.token_bytes(SALT_SIZE)
        vault = cls(path, derive(password, salt), salt, [])
        vault.save()
        return vault

    @classmethod
    def open(cls, password, path=PATH):
        try:
            raw = Path(path).read_bytes()
        except OSError as e:
            raise VaultError("err_read", detail=str(e))
        minimum = len(HEADER) + SALT_SIZE + NONCE_SIZE + TAG_SIZE
        if len(raw) < minimum or not raw.startswith(HEADER):
            raise VaultError("err_notvault" if not raw.startswith(HEADER) else "err_corrupt")
        offset = len(HEADER)
        salt = raw[offset:offset + SALT_SIZE]
        nonce = raw[offset + SALT_SIZE:offset + SALT_SIZE + NONCE_SIZE]
        encrypted = raw[offset + SALT_SIZE + NONCE_SIZE:]
        try:
            key = derive(password, salt)
            plain = AESGCM(key).decrypt(nonce, encrypted, HEADER)
        except InvalidTag:
            raise VaultError("err_wrongpw")
        except (TypeError, ValueError):
            raise VaultError("err_corrupt")
        entries, categories = _decode_payload(plain)
        return cls(path, key, salt, entries, categories)

    def save(self):
        try:
            plain = json.dumps(
                {"entries": self.entries, "categories": self.categories},
                ensure_ascii=False, separators=(",", ":")
            ).encode("utf-8")
        except (TypeError, ValueError):
            raise VaultError("err_corrupt")
        nonce = secrets.token_bytes(NONCE_SIZE)
        encrypted = AESGCM(self.key).encrypt(nonce, plain, HEADER)
        _atomic_write(self.path, HEADER + self.salt + nonce + encrypted)

    def put(self, entry):
        # Prepara il nuovo stato senza modificare quello attualmente in memoria.
        entry = dict(entry)
        entry.setdefault("id", uuid.uuid4().hex)
        old = next((e for e in self.entries if e.get("id") == entry["id"]), None)
        if not old or old.get("password") != entry.get("password"):
            entry["changed"] = time.time()
        previous = self.entries
        self.entries = [e for e in previous if e.get("id") != entry["id"]] + [entry]
        try:
            self.save()
        except (OSError, VaultError):
            self.entries = previous
            raise
        return entry  # la copia salvata, con "id" e "changed"

    def all_categories(self):
        names = set(self.categories) | {e.get("category", "") for e in self.entries}
        return sorted(names - {""}, key=str.casefold)

    def add_category(self, name):
        name = name.strip()
        known = next((c for c in self.all_categories() if c.casefold() == name.casefold()), None)
        if not name or known:
            return known
        self.categories.append(name)
        try:
            self.save()
        except (OSError, VaultError):
            self.categories.pop()
            raise
        return name

    def delete(self, entry_id):
        previous = self.entries
        self.entries = [e for e in self.entries if e["id"] != entry_id]
        try:
            self.save()
        except (OSError, VaultError):
            self.entries = previous
            raise

    def change_password(self, old, new):
        if not hmac.compare_digest(derive(old, self.salt), self.key):
            raise VaultError("err_current")
        if len(new) < 12:
            raise VaultError("err_short")
        previous = self.salt, self.key
        self.salt = secrets.token_bytes(SALT_SIZE)
        self.key = derive(new, self.salt)
        try:
            self.save()
        except (OSError, VaultError):
            self.salt, self.key = previous
            raise

    def audit(self):
        """Elenco di (voce, problemi); problemi: 'short', 'reused', 'old'."""
        passwords = [e["password"] for e in self.entries]
        report = []
        for e in self.entries:
            pw, issues = e["password"], []
            if len(pw) < 12:
                issues.append("short")
            if pw and passwords.count(pw) > 1:
                issues.append("reused")
            if time.time() - e.get("changed", time.time()) > 365 * 86400:
                issues.append("old")
            if issues:
                report.append((e, issues))
        return report

    def backup(self, dest):
        dest = Path(dest)
        if dest.resolve() == self.path.resolve():
            raise VaultError("err_samefile")
        try:
            data = self.path.read_bytes()
        except OSError as e:
            raise VaultError("err_read", detail=str(e))
        _atomic_write(dest, data)

def restore(source, password, path=PATH):
    source, path = Path(source), Path(path)
    if source.resolve() == path.resolve():
        raise VaultError("err_samefile")
    # Verifica autenticità e struttura prima di sostituire il vault esistente.
    Vault.open(password, source)
    try:
        data = source.read_bytes()
        # Conserva una copia del vault corrente prima del ripristino, senza
        # spostarlo: se la sostituzione fallisce, il file originale resta al suo posto.
        if path.exists():
            archive = path.with_suffix(f".{secrets.token_hex(4)}.old")
            _atomic_write(archive, path.read_bytes())
    except OSError as e:
        raise VaultError("err_read", detail=str(e))
    _atomic_write(path, data)

def generate(length=20):
    groups = [string.ascii_lowercase, string.ascii_uppercase, string.digits, "!@#$%&*-_=+?"]
    while True:
        pw = "".join(secrets.choice("".join(groups)) for _ in range(length))
        if all(any(c in g for c in pw) for g in groups):
            return pw
