py -m pip install -r requirements.txt pyinstaller pytest || exit /b 1
py -m pytest -q || exit /b 1
py -m PyInstaller --noconfirm --windowed --name Claviger --icon claviger.ico --add-data "claviger.ico;." --add-data "claviger.png;." --add-data "arrow.png;." main.py
