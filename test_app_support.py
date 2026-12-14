import re
from pathlib import Path
import i18n, settings

def test_traduzioni_complete_e_coerenti():
    for key, row in i18n.T.items():
        assert len(row) == len(i18n.LANGS) and all(row), key
        names = [set(re.findall(r"\{(\w+)\}", text)) for text in row]
        assert all(n == names[0] for n in names), key

def test_tutte_le_chiavi_usate_esistono():
    code = Path(__file__).with_name("main.py").read_text(encoding="utf-8")
    used = set(re.findall(r"tr\(\"(\w+)\"", code))
    used |= set(re.findall(r"\"((?:f|i|s|err)_[a-z]+|cur_pw|new_pw|repeat_new)\"", code))
    assert used - set(i18n.T) == set()
    vault_keys = set(re.findall(r"VaultError\(\"(\w+)\"", Path(__file__).with_name("vault.py").read_text(encoding="utf-8")))
    assert vault_keys <= set(i18n.T)

def test_impostazioni_valori_non_validi(tmp_path):
    path = tmp_path / "c.json"
    path.write_text('{"language": 5, "lock_min": 99, "clip_s": 30}')
    cfg = settings.load(path)
    assert cfg == {"language": None, "lock_min": 5, "clip_s": 30}
    settings.save({**cfg, "language": "fr"}, path)
    assert settings.load(path)["language"] == "fr"
    assert settings.load(tmp_path / "manca.json")["lock_min"] == 5
