# Claviger

<p align="center">
  <img src="claviger.png" alt="Claviger Logo" width="160">
</p>

<h3 align="center">Your passwords. Your device. Your control.</h3>

<p align="center">
  A local-first password manager designed to keep your credentials secure, private, and under your control.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Windows-0078D6?logo=windows&logoColor=white" alt="Windows">
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Encryption-AES--256--GCM-2E8B57" alt="AES-256-GCM">
  <img src="https://img.shields.io/badge/Status-Active-brightgreen" alt="Status">
</p>

---

## Overview

**Claviger** is a Windows desktop password manager built with Python, designed to provide a simple and secure way to store and manage sensitive credentials.

Unlike cloud-dependent password managers, Claviger focuses on local storage and user privacy. Your vault stays on your device, protected by modern encryption and a master password.

Whether you need to manage website credentials, generate strong passwords, or keep sensitive information organized, Claviger provides the essential tools in one desktop application.

## Features

- **Local-first storage** – Your vault is stored locally on your computer.
- **AES-256-GCM encryption** – Protects sensitive vault data using authenticated encryption.
- **Argon2id key derivation** – Strengthens master-password-based key derivation.
- **Master password protection** – Secure access to your personal vault.
- **Password management** – Store, organize, search, and manage credentials.
- **Password generator** – Generate strong passwords for your accounts.
- **Decoy password** – Configure an alternative password that opens a separate decoy vault instead of your real vault.
- **Modern interface** – A desktop GUI designed for straightforward everyday use.
- **Theme support** – Customize the application's appearance.
- **Multilingual interface** – Access the application in supported languages.
- **Backup and recovery** – Manage vault backups and restore your data when needed.

## Security

Security is at the core of Claviger.

The application uses modern cryptographic technologies to protect locally stored credentials.

| Technology | Purpose |
|---|---|
| AES-256-GCM | Authenticated encryption of vault data |
| Argon2id | Password-based key derivation |
| Master Password | Primary vault authentication |
| Local Storage | Keeps vault data on your device |

### Privacy

- No mandatory online account.
- No cloud dependency.
- No centralized credential storage.
- Your vault remains on your local device.

**Important:** Always keep a secure backup of your vault. Losing your master password may result in permanent loss of access to encrypted data.

## Requirements

Claviger is designed for:

- Windows 10
- Windows 11

For running from source:

- Python 3.12
- Required Python dependencies

## Installation

### Windows Installer

Download the latest Claviger installer from the [GitHub Releases](../../releases) page.

1. Download the latest installer.
2. Run the `.exe` installer.
3. Follow the installation instructions.
4. Launch Claviger from the Start Menu or desktop shortcut.

### Running from Source

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/Claviger.git
cd Claviger
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it:

```powershell
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
python main.py
```

## Building

Claviger can be packaged as a standalone Windows executable.

Install the build dependencies:

```bash
pip install -r requirements.txt
```

Run the build script:

```powershell
.\build.bat
```

The executable will be generated in the `dist` directory.

## Testing

Claviger includes automated tests for core vault functionality and application support features.

Run the test suite:

```bash
python -m pytest
```

## Data Storage

Claviger stores its vault data locally on your Windows system.

The application does not require an external server to access your credentials.

Keep your vault files and backups in a secure location. Avoid sharing them or uploading unencrypted sensitive data to public repositories.

## Project Structure

```text
Claviger/
│
├── main.py
├── vault.py
├── settings.py
├── i18n.py
├── theme.py
│
├── requirements.txt
├── README.md
├── .gitignore
│
├── build.bat
├── installer.iss
│
├── claviger.ico
├── claviger.png
├── arrow.png
│
├── test_vault.py
└── test_app_support.py
```

## Screenshots

Screenshots of Claviger's interface will be added here.

<p align="center">
  <img src="https://github.com/user-attachments/assets/ea4ac4e8-ec80-4082-9a80-98eef0ec93fb" width="32%" alt="Claviger Lock Screen">
  <img src="https://github.com/user-attachments/assets/8b0d4836-ffeb-4fa5-91c0-2ff88ba41c0c"  width="32%" alt="Claviger Vault Dashboard">
  <img src="https://github.com/user-attachments/assets/d3d104b6-4394-41cf-b5b8-5bbeb6a6bf7f"  width="32%" alt="Claviger Settings">
</p>
<p align="center">
  <sub>Lock Screen · Vault Dashboard · Settings</sub>
</p>
<!-- Add screenshots inside an assets/screenshots directory. -->

## Contributing

Claviger is an independent project developed as a personal software project.

Suggestions, bug reports, and improvements are welcome.

If you encounter an issue, feel free to open a GitHub Issue.

## Support the Project

If you find Claviger useful and would like to support its development, you can contribute through Ko-fi.

<p align="center">
  <a href="https://ko-fi.com/kestralcc">
    <img src="https://ko-fi.com/img/githubbutton_sm.svg" alt="Support me on Ko-fi">
  </a>
</p>

Every contribution is appreciated and helps support the continued development of the project.

## License

See the [LICENSE](LICENSE) file for licensing information.

---

<p align="center">
  Made with care.
  <br>
  <strong>Claviger</strong>
</p>
