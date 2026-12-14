"""Tema scuro con accento ottone."""
QSS = """
* { font-family: "Segoe UI", "Inter", sans-serif; font-size: 14px; color: #E8EAED; }
QWidget { background: transparent; }
QMainWindow, QWidget#page { background: #171A20; }
QDialog, QMessageBox, QInputDialog { background: #1E232B; }
QLabel { background: transparent; }
QLabel[muted="true"] { color: #9AA3AF; font-size: 12px; }
QLabel#foot { padding: 12px 16px; border-top: 1px solid #242A33; }
QLabel#warn { background: #2A2416; border: 1px solid #6B5622; border-radius: 8px; padding: 10px 12px; color: #F0D9A0; }
QFrame#side { background: #101317; }
QFrame#listcol { border-left: 1px solid #242A33; border-right: 1px solid #242A33; }
QFrame#frow { border-bottom: 1px solid #242A33; }

QLineEdit, QPlainTextEdit, QComboBox {
  background: #101317; border: 1px solid #2A313B; border-radius: 8px; padding: 9px 12px;
  selection-background-color: #D9A441; selection-color: #1A1305; }
QLineEdit:focus, QPlainTextEdit:focus, QComboBox:focus { border-color: #D9A441; }
QComboBox::drop-down { border: none; width: 26px; }
QComboBox::down-arrow { image: url(ARROW); width: 12px; height: 8px; }
QComboBox QAbstractItemView { background: #1E232B; border: 1px solid #333B47; selection-background-color: #2A313B; }

QPushButton { border: 1px solid #333B47; background: transparent; border-radius: 8px; padding: 8px 14px; min-height: 20px; }
QPushButton:hover { background: #222831; }
QPushButton:focus { border-color: #D9A441; }
QPushButton:checked { border-color: #D9A441; background: #222831; }
QPushButton:disabled { color: #6B7380; border-color: #2A313B; }
QPushButton[primary="true"] { background: #D9A441; border-color: #D9A441; color: #1A1305; font-weight: 600; }
QPushButton[primary="true"]:hover { background: #E4B356; }
QPushButton[primary="true"]:disabled { background: #4A412A; border-color: #4A412A; color: #9A8E6E; }
QPushButton#plus { padding: 0; min-height: 0; font-size: 16px; }
QPushButton#nav { border: none; text-align: left; padding: 9px 40px 9px 12px; color: #AEB6C2; border-radius: 8px; }
QPushButton#nav:hover { background: #1A1F26; }
QPushButton#nav:checked { background: #222831; color: #FFFFFF; }

QListWidget { border: none; outline: 0; }
QListWidget::item { padding: 0; }
QListWidget::item:hover { background: #1D222A; }
QListWidget::item:selected { background: #222831; border-left: 3px solid #D9A441; }
QScrollArea { border: none; }
QScrollBar:vertical { background: transparent; width: 10px; margin: 0; }
QScrollBar::handle:vertical { background: #333B47; border-radius: 5px; min-height: 30px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QCheckBox::indicator { width: 16px; height: 16px; border: 1px solid #333B47; border-radius: 4px; background: #101317; }
QCheckBox::indicator:checked { background: #D9A441; border-color: #D9A441; }
QToolTip { background: #222831; color: #E8EAED; border: 1px solid #333B47; padding: 4px 8px; }
"""
