import json, pytest
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
import vault as core

PW = "password-di-prova-1"

def entry(pw="abc"):
    return {"name": "x", "user": "u", "password": pw, "url": "", "notes": ""}

@pytest.fixture
def v(tmp_path):
    vault = core.Vault.create(PW, tmp_path / "v.clv")
    vault.put(entry())
    return vault

def test_apertura_e_cifratura(v):
    assert core.Vault.open(PW, v.path).entries == v.entries
    assert b'"name"' not in v.path.read_bytes()

def test_password_errata_e_file_manomesso(v):
    with pytest.raises(core.VaultError):
        core.Vault.open("sbagliata-sbagliata", v.path)
    data = bytearray(v.path.read_bytes())
    data[-1] ^= 1
    v.path.write_bytes(bytes(data))
    with pytest.raises(core.VaultError):
        core.Vault.open(PW, v.path)

def test_cambio_password(v):
    v.change_password(PW, "nuova-password-2")
    assert core.Vault.open("nuova-password-2", v.path).entries
    with pytest.raises(core.VaultError):
        core.Vault.open(PW, v.path)

def test_backup_e_ripristino(v, tmp_path):
    v.backup(tmp_path / "b.clv")
    v.delete(v.entries[0]["id"])
    core.restore(tmp_path / "b.clv", PW, v.path)
    assert len(core.Vault.open(PW, v.path).entries) == 1

def test_audit(v):
    v.put(entry())
    assert "reused" in v.audit()[0][1]

def test_categorie_persistenti(v):
    assert v.add_category("  Famiglia ") == "Famiglia"
    assert v.add_category("famiglia") == "Famiglia"  # niente duplicati, indifferente alle maiuscole
    assert v.add_category("   ") is None
    v.put({**entry(), "category": "Lavoro"})
    assert core.Vault.open(PW, v.path).all_categories() == ["Famiglia", "Lavoro"]

def test_formato_precedente_ancora_leggibile(tmp_path):
    salt, nonce = b"s" * 16, b"n" * 12
    data = AESGCM(core.derive(PW, salt)).encrypt(nonce, json.dumps([{**entry(), "id": "1"}]).encode(), core.HEADER)
    path = tmp_path / "old.clv"
    path.write_bytes(core.HEADER + salt + nonce + data)
    old = core.Vault.open(PW, path)
    assert len(old.entries) == 1 and old.categories == []

def test_errori_traducibili(v):
    with pytest.raises(core.VaultError) as e:
        core.Vault.open("sbagliata-sbagliata", v.path)
    assert e.value.key == "err_wrongpw"


def test_vault_troncato_o_con_payload_non_valido(v, tmp_path):
    path = tmp_path / "broken.clv"
    path.write_bytes(core.HEADER + b"short")
    with pytest.raises(core.VaultError) as exc:
        core.Vault.open(PW, path)
    assert exc.value.key == "err_corrupt"

    # Payload JSON autenticato ma con struttura non ammessa.
    salt, nonce = b"s" * 16, b"n" * 12
    encrypted = AESGCM(core.derive(PW, salt)).encrypt(nonce, b'{"entries":"no-list"}', core.HEADER)
    path.write_bytes(core.HEADER + salt + nonce + encrypted)
    with pytest.raises(core.VaultError) as exc:
        core.Vault.open(PW, path)
    assert exc.value.key == "err_corrupt"


def test_ripristino_non_sostituisce_vault_se_backup_non_valido(v, tmp_path):
    original = v.path.read_bytes()
    bad = tmp_path / "bad.clv"
    bad.write_bytes(b"not a vault")
    with pytest.raises(core.VaultError):
        core.restore(bad, PW, v.path)
    assert v.path.read_bytes() == original


def test_backup_e_ripristino_non_lasciano_file_temporanei(v, tmp_path):
    backup = tmp_path / "backup.clv"
    v.backup(backup)
    assert core.Vault.open(PW, backup).entries == v.entries
    assert not list(tmp_path.glob("*.tmp"))
    assert not list(tmp_path.glob(".*.tmp"))


def test_put_ripristina_stato_in_memoria_se_salvataggio_fallisce(v, monkeypatch):
    previous = list(v.entries)
    def fail_save():
        raise OSError("disco non disponibile")
    monkeypatch.setattr(v, "save", fail_save)
    with pytest.raises(OSError):
        v.put(entry("nuova-password"))
    assert v.entries == previous


def test_put_restituisce_la_voce_salvata_con_id(v):
    saved = v.put(entry("nuova-password-1"))
    assert saved["id"] and saved in v.entries
    assert core.Vault.open(PW, v.path).entries[-1]["id"] == saved["id"]
