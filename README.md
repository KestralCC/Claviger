# Claviger

Claviger è un password manager desktop locale, sviluppato in Python e destinato ufficialmente a **Windows 10 e Windows 11 (64 bit)**. Il codice sorgente è pubblicato per consentire ispezione, studio e contributi della community. Non viene fornito supporto ufficiale per Linux o macOS.

## Sicurezza

- Derivazione della chiave principale con Argon2id.
- Cifratura autenticata dei dati del vault con AES-256-GCM.
- Salt e nonce generati con il generatore crittografico di Python.
- Le voci e le categorie del vault sono cifrate; le preferenze non sensibili dell'applicazione sono salvate separatamente.
- La master password non è recuperabile: conserva una copia di backup del vault.

Claviger non è stato sottoposto a un audit di sicurezza indipendente. Non considerare i test automatici una certificazione di sicurezza.

## Requisiti per eseguire il sorgente su Windows

- Windows 10/11 a 64 bit.
- Python 3.10 o successivo, con Python Launcher (`py`).

Apri PowerShell nella cartella `claviger` ed esegui:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
py -m pip install --upgrade pip
py -m pip install -r requirements.txt
py -m pip install pytest pyinstaller
py -m pytest -v
py main.py
```

Se PowerShell impedisce l'attivazione dell'ambiente virtuale, puoi usare direttamente `.venv\Scripts\python.exe` al posto di `py`.

## Creare l'eseguibile

Da un terminale Windows, nella cartella del progetto, esegui:

```powershell
.\build.bat
```

Lo script installa le dipendenze di build, esegue i test e crea l'applicazione con PyInstaller. Per creare l'installer, installa Inno Setup 6, apri `installer.iss` e compila lo script.

## Dati locali

Il vault si trova in `%USERPROFILE%\.claviger\vault.clv`. Le preferenze non sensibili (lingua e tempi di blocco) sono salvate in `%USERPROFILE%\.claviger\config.json`.

## Test

```powershell
py -m pytest -v
```

## Contributi

Segnalazioni e contributi sono benvenuti tramite GitHub Issues e Pull Requests. Prima di pubblicare una release, verifica il risultato su un'installazione pulita di Windows.

## Licenza

La licenza del progetto deve essere scelta e aggiunta dal titolare prima della pubblicazione su GitHub. La semplice disponibilità pubblica del codice, senza una licenza, non concede automaticamente diritti di riutilizzo o ridistribuzione.
