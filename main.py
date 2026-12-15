import ctypes, sys
from ctypes import wintypes
from math import ceil
from pathlib import Path
from urllib.parse import urlparse
from PySide6.QtCore import (Qt, QTimer, QEvent, QMimeData, QUrl, QSize, QLocale,
                            QTranslator, QLibraryInfo)
from PySide6.QtGui import QPixmap, QPainter, QColor, QIcon, QDesktopServices
from PySide6.QtWidgets import *
from pynput.keyboard import Controller
import vault as core, settings, i18n
from i18n import tr, LANGS
from theme import QSS

GOLD = "#D9A441"
ISSUES = {"short": "i_short", "reused": "i_reused", "old": "i_old"}
_qt_translator = None


# ---------------------------------------------------------------- utilità

def resource(name):
    """Percorso di un file incluso nel programma (anche dentro l'exe di PyInstaller)."""
    return str(Path(getattr(sys, "_MEIPASS", Path(__file__).parent)) / name)

def btn(text, action=None, primary=False, checkable=False):
    b = QPushButton(text)
    b.setCursor(Qt.PointingHandCursor)
    b.setProperty("primary", primary)
    b.setCheckable(checkable)
    if action:
        b.clicked.connect(lambda: action())
    return b

def label(text="", muted=False, size=None, bold=False, wrap=False):
    l = QLabel(text)
    l.setProperty("muted", muted)
    l.setWordWrap(wrap)
    style = [f"font-size:{size}px"] if size else []
    if bold:
        style.append("font-weight:600")
    if style:
        l.setStyleSheet(";".join(style))
    return l

def secret_field():
    f = QLineEdit()
    f.setEchoMode(QLineEdit.Password)
    return f

def clear(layout):
    while layout.count():
        item = layout.takeAt(0)
        widget, sub = item.widget(), item.layout()
        if widget:
            widget.setParent(None)
            widget.deleteLater()
        elif sub:
            clear(sub)

def avatar(text, size=36):
    l = QLabel((text.strip() or "?")[0].upper())
    l.setFixedSize(size, size)
    l.setAlignment(Qt.AlignCenter)
    l.setStyleSheet(f"background:#2B323D;color:{GOLD};border-radius:{size // 4}px;"
                    f"font-weight:600;font-size:{int(size * 0.42)}px")
    return l

def host(url):
    url = url.strip()
    try:
        return urlparse(url if "//" in url else "//" + url).hostname or url
    except ValueError:
        return url

def strength(pw):
    """0 = vuota, da 1 (debole) a 4 (robusta)."""
    if not pw:
        return 0
    kinds = sum(any(test(c) for c in pw)
                for test in (str.islower, str.isupper, str.isdigit, lambda c: not c.isalnum()))
    n = len(pw)
    return max(1, (n >= 8) + (n >= 12) + (n >= 16) + (kinds >= 3))

def load_qt_translation(code):
    """Traduce anche i pulsanti standard di Qt (Sì/No, Apri, Annulla…)."""
    global _qt_translator
    app = QApplication.instance()
    if _qt_translator:
        app.removeTranslator(_qt_translator)
    _qt_translator = QTranslator(app)
    if _qt_translator.load(QLocale(code), "qtbase", "_", QLibraryInfo.path(QLibraryInfo.TranslationsPath)):
        app.installTranslator(_qt_translator)


# ---------------------------------------------------------------- widget

class StrengthMeter(QWidget):
    COLORS = ("#2B323D", "#E5604D", "#F0B25A", "#9CCB6B", "#5BC08A")
    NAMES = ("", "s_weak", "s_fair", "s_good", "s_strong")

    def __init__(self):
        super().__init__()
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(4)
        self.bars = [QFrame() for _ in range(4)]
        for bar in self.bars:
            bar.setFixedSize(28, 4)
            row.addWidget(bar)
        row.addSpacing(6)
        self.text = label(muted=True)
        row.addWidget(self.text)
        row.addStretch()
        self.set_password("")

    def set_password(self, pw):
        score = strength(pw)
        for i, bar in enumerate(self.bars):
            color = self.COLORS[score] if i < score else self.COLORS[0]
            bar.setStyleSheet(f"background:{color};border-radius:2px")
        self.text.setText(tr(self.NAMES[score]) if score else "")


class Nav(QPushButton):
    """Voce della barra laterale con il contatore a destra."""
    def __init__(self, text, count, warn=False):
        super().__init__(text)
        self.count, self.warn = count, warn
        self.setObjectName("nav")
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)

    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setPen(QColor("#F0B25A" if self.warn else "#9AA3AF"))
        painter.drawText(self.rect().adjusted(0, 0, -12, 0), Qt.AlignRight | Qt.AlignVCenter, str(self.count))


class EntryDialog(QDialog):
    def __init__(self, parent, entry, categories):
        super().__init__(parent)
        self.setWindowTitle(tr("entry_title"))
        self.setMinimumWidth(480)
        self.entry = dict(entry)
        form = QFormLayout(self)
        form.setContentsMargins(24, 24, 24, 20)
        form.setSpacing(10)
        self.inputs = {}
        for key, name in (("name", "f_name"), ("user", "f_user"), ("password", "f_password"),
                          ("url", "f_site"), ("category", "f_category"), ("notes", "f_notes")):
            text = entry.get(key, "")
            if key == "password":
                field = secret_field()
                field.setText(text)
                show = btn(tr("show"), checkable=True)
                show.toggled.connect(lambda on, f=field, b=show: (
                    f.setEchoMode(QLineEdit.Normal if on else QLineEdit.Password),
                    b.setText(tr("hide") if on else tr("show"))))
                row = QHBoxLayout()
                row.addWidget(field, 1)
                row.addWidget(show)
                form.addRow(tr(name), row)
            else:
                if key == "category":
                    field = QComboBox()
                    field.setEditable(True)
                    field.addItems([""] + categories)
                    field.setCurrentText(text)
                elif key == "notes":
                    field = QPlainTextEdit(text)
                    field.setFixedHeight(80)
                else:
                    field = QLineEdit(text)
                form.addRow(tr(name), field)
            self.inputs[key] = field
        self.fav = QCheckBox(tr("favorite"))
        self.fav.setChecked(entry.get("fav", False))
        form.addRow(self.fav)
        form.addRow(btn(tr("generate"), lambda: self.inputs["password"].setText(core.generate())))
        box = QDialogButtonBox()
        self.save = box.addButton(tr("save"), QDialogButtonBox.AcceptRole)
        self.save.setProperty("primary", True)
        box.addButton(tr("cancel"), QDialogButtonBox.RejectRole)
        box.accepted.connect(self.accept)
        box.rejected.connect(self.reject)
        form.addRow(box)
        self.inputs["name"].textChanged.connect(self.validate)
        self.validate()

    def validate(self):
        self.save.setEnabled(bool(self.inputs["name"].text().strip()))

    def result_entry(self):
        for key, field in self.inputs.items():
            if isinstance(field, QPlainTextEdit):
                self.entry[key] = field.toPlainText()
            elif isinstance(field, QComboBox):
                self.entry[key] = field.currentText().strip()
            else:
                self.entry[key] = field.text()
        self.entry["fav"] = self.fav.isChecked()
        return self.entry


class CategoryDialog(QDialog):
    def __init__(self, parent, existing):
        super().__init__(parent)
        self.setWindowTitle(tr("new_category"))
        self.setMinimumWidth(380)
        self.existing = {c.casefold() for c in existing}
        v = QVBoxLayout(self)
        v.setContentsMargins(24, 24, 24, 20)
        v.setSpacing(12)
        v.addWidget(label(tr("new_category"), size=17, bold=True))
        v.addWidget(label(tr("cat_name"), muted=True))
        self.field = QLineEdit()
        self.field.textChanged.connect(self.validate)
        self.field.returnPressed.connect(lambda: self.ok.isEnabled() and self.accept())
        v.addWidget(self.field)
        v.addSpacing(8)
        box = QDialogButtonBox()
        self.ok = box.addButton(tr("create"), QDialogButtonBox.AcceptRole)
        self.ok.setProperty("primary", True)
        box.addButton(tr("cancel"), QDialogButtonBox.RejectRole)
        box.accepted.connect(self.accept)
        box.rejected.connect(self.reject)
        v.addWidget(box)
        self.validate()

    def validate(self):
        name = self.field.text().strip()
        self.ok.setEnabled(bool(name) and name.casefold() not in self.existing)

    def name(self):
        return self.field.text().strip()


class SettingsDialog(QDialog):
    def __init__(self, parent, cfg, change_master):
        super().__init__(parent)
        self.setWindowTitle(tr("settings"))
        self.setMinimumWidth(420)
        form = QFormLayout(self)
        form.setContentsMargins(24, 24, 24, 20)
        form.setSpacing(12)
        self.lang, self.lock, self.clip = QComboBox(), QComboBox(), QComboBox()
        for code, name in LANGS.items():
            self.lang.addItem(name, code)
        self.lang.setCurrentIndex(list(LANGS).index(i18n.current()))
        for combo, choices, unit, key in ((self.lock, settings.LOCK_CHOICES, "min", "lock_min"),
                                          (self.clip, settings.CLIP_CHOICES, "s", "clip_s")):
            for value in choices:
                combo.addItem(f"{value} {unit}", value)
            combo.setCurrentIndex(choices.index(cfg[key]))
        form.addRow(tr("language"), self.lang)
        form.addRow(tr("autolock"), self.lock)
        form.addRow(tr("clip_clear"), self.clip)
        form.addRow(btn(tr("change_master"), change_master))
        box = QDialogButtonBox()
        ok = box.addButton(tr("save"), QDialogButtonBox.AcceptRole)
        ok.setProperty("primary", True)
        box.addButton(tr("cancel"), QDialogButtonBox.RejectRole)
        box.accepted.connect(self.accept)
        box.rejected.connect(self.reject)
        form.addRow(box)

    def values(self):
        return {"language": self.lang.currentData(), "lock_min": self.lock.currentData(),
                "clip_s": self.clip.currentData()}


# ---------------------------------------------------------------- finestra

class Window(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Claviger")
        self.setMinimumSize(920, 600)
        self.resize(1120, 700)
        self.cfg = settings.load()
        self.system_lang = QLocale.system().name()[:2]
        self.apply_language(self.cfg["language"] or self.system_lang)
        self.vault = self.copied = self.sel_id = self.clip_label = None
        self.mode, self.cat, self.revealed, self.issues = "all", None, False, {}
        self.idle = QTimer(self, singleShot=True)
        self.idle.timeout.connect(self.lock)
        self.clip = QTimer(self, singleShot=True)
        self.clip.timeout.connect(self.clear_clipboard)
        self.tick = QTimer(self, interval=1000)  # aggiorna il conto alla rovescia degli appunti
        self.tick.timeout.connect(self.update_clip)
        self.tick.start()
        self.apply_prefs()
        QApplication.instance().installEventFilter(self)
        self.show_login() if core.PATH.exists() else self.show_setup()
        if sys.platform == "win32":  # avvisa quando il PC viene bloccato
            ctypes.windll.wtsapi32.WTSRegisterSessionNotification(wintypes.HWND(int(self.winId())), 0)

    # --- sistema

    def nativeEvent(self, event_type, message):
        if sys.platform == "win32":
            msg = wintypes.MSG.from_address(int(message))
            locked = msg.message == 0x02B1 and msg.wParam == 0x7  # Win+L
            suspend = msg.message == 0x0218 and msg.wParam == 0x4  # sospensione
            if locked or suspend:
                self.lock()
        return False, 0

    def eventFilter(self, obj, event):
        if self.vault and event.type() in (QEvent.KeyPress, QEvent.MouseButtonPress, QEvent.MouseMove, QEvent.Wheel):
            self.idle.start()
        return False

    def apply_language(self, code):
        i18n.set_language(code)
        load_qt_translation(i18n.current())

    def apply_prefs(self):
        self.idle.setInterval(self.cfg["lock_min"] * 60_000)
        self.clip.setInterval(self.cfg["clip_s"] * 1000)

    def save_cfg(self):
        try:
            settings.save(self.cfg)
        except OSError as e:
            self.error(e)

    def msg(self, e):
        return tr(e.key, **e.params) if isinstance(e, core.VaultError) else str(e)

    def error(self, e):
        QMessageBox.warning(self, "Claviger", self.msg(e))

    def logo(self, size):
        return QPixmap(resource("claviger.png")).scaled(size, size, Qt.KeepAspectRatio, Qt.SmoothTransformation)

    def page(self, layout=QVBoxLayout):
        w = QWidget()
        w.setObjectName("page")
        self.setCentralWidget(w)
        self.clip_label = None
        lay = layout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)
        return lay

    def card(self, width):
        """Colonna centrata per sblocco e primo avvio."""
        outer = self.page()
        inner = QWidget()
        inner.setFixedWidth(width)
        column = QVBoxLayout(inner)
        column.setContentsMargins(0, 0, 0, 0)
        column.setSpacing(14)
        row = QHBoxLayout()
        row.addStretch()
        row.addWidget(inner)
        row.addStretch()
        outer.addStretch()
        outer.addLayout(row)
        outer.addStretch()
        return column

    # --- primo avvio

    def show_setup(self, step=0):
        v = self.card(560)
        head = QHBoxLayout()
        logo = QLabel()
        logo.setPixmap(self.logo(40))
        head.addWidget(logo)
        head.addStretch()
        progress = QVBoxLayout()
        progress.setSpacing(6)
        progress.addWidget(label(tr("setup_step", n=step + 1), muted=True), alignment=Qt.AlignRight)
        bars = QHBoxLayout()
        bars.setSpacing(4)
        bars.addStretch()
        for i in range(3):
            bar = QFrame()
            bar.setFixedSize(36, 4)
            bar.setStyleSheet(f"background:{GOLD if i <= step else '#2B323D'};border-radius:2px")
            bars.addWidget(bar)
        progress.addLayout(bars)
        head.addLayout(progress)
        v.addLayout(head)
        v.addSpacing(8)
        (self.setup_language, self.setup_password, self.setup_prefs)[step](v)

    def setup_language(self, v):
        v.addWidget(label(tr("welcome"), size=24, bold=True))
        v.addWidget(label(tr("choose_lang"), muted=True, wrap=True))
        grid, group = QGridLayout(), QButtonGroup(self)
        grid.setSpacing(10)
        for i, (code, name) in enumerate(LANGS.items()):
            b = btn(name, checkable=True)
            b.setMinimumHeight(44)
            b.setChecked(code == i18n.current())
            b.clicked.connect(lambda _, c=code: self.pick_language(c))
            group.addButton(b)
            grid.addWidget(b, i // 2, i % 2)
        v.addLayout(grid)
        v.addWidget(label(tr("lang_detected", lang=LANGS.get(self.system_lang, LANGS["en"])), muted=True))
        v.addSpacing(12)
        foot = QHBoxLayout()
        foot.addWidget(btn(tr("restore_backup"), self.restore))
        foot.addStretch()
        foot.addWidget(btn(tr("continue"), self.finish_language, primary=True))
        v.addLayout(foot)

    def pick_language(self, code):
        self.apply_language(code)
        self.cfg["language"] = code
        self.show_setup(0)

    def finish_language(self):
        self.cfg["language"] = i18n.current()
        self.save_cfg()
        self.show_setup(1)

    def setup_password(self, v):
        v.addWidget(label(tr("create_master"), size=24, bold=True))
        v.addWidget(label(tr("master_label"), muted=True))
        pw = secret_field()
        v.addWidget(pw)
        v.addWidget(label(tr("repeat_pw"), muted=True))
        again = secret_field()
        v.addWidget(again)
        meter = StrengthMeter()
        v.addWidget(meter)
        hint = label()
        hint.setStyleSheet("color:#F0B25A")
        v.addWidget(hint)
        warn = QLabel(tr("no_recovery"))
        warn.setObjectName("warn")
        warn.setWordWrap(True)
        v.addWidget(warn)
        create = btn(tr("create_vault"), primary=True)

        def check():
            meter.set_password(pw.text())
            hint.setText(tr("err_nomatch") if again.text() and pw.text() != again.text() else "")
            create.setEnabled(len(pw.text()) >= 12 and pw.text() == again.text())

        def make():
            if not create.isEnabled():
                return
            try:
                self.vault = core.Vault.create(pw.text())
            except (core.VaultError, OSError) as e:
                return self.error(e)
            self.show_setup(2)

        pw.textChanged.connect(lambda _: check())
        again.textChanged.connect(lambda _: check())
        again.returnPressed.connect(make)
        create.clicked.connect(lambda: make())
        v.addSpacing(8)
        foot = QHBoxLayout()
        foot.addWidget(btn(tr("back"), lambda: self.show_setup(0)))
        foot.addStretch()
        foot.addWidget(create)
        v.addLayout(foot)
        check()
        pw.setFocus()

    def setup_prefs(self, v):
        # il vault esiste già (passo 2): qui non si torna indietro
        v.addWidget(label(tr("prefs_title"), size=24, bold=True))
        for title, key, choices, unit in ((tr("autolock"), "lock_min", settings.LOCK_CHOICES, "min"),
                                          (tr("clip_clear"), "clip_s", settings.CLIP_CHOICES, "s")):
            v.addWidget(label(title, muted=True))
            row, group = QHBoxLayout(), QButtonGroup(self)
            for value in choices:
                b = btn(f"{value} {unit}", checkable=True)
                b.setChecked(self.cfg[key] == value)
                b.clicked.connect(lambda _, k=key, x=value: self.cfg.__setitem__(k, x))
                group.addButton(b)
                row.addWidget(b)
            row.addStretch()
            v.addLayout(row)
        v.addWidget(label(tr("change_later"), muted=True))
        v.addSpacing(12)

        def done():
            self.save_cfg()
            self.apply_prefs()
            self.show_vault()

        foot = QHBoxLayout()
        foot.addStretch()
        foot.addWidget(btn(tr("start_using"), done, primary=True))
        v.addLayout(foot)

    # --- sblocco

    def show_login(self):
        v = self.card(420)
        logo = QLabel()
        logo.setPixmap(self.logo(72))
        logo.setAlignment(Qt.AlignCenter)
        v.addWidget(logo)
        v.addWidget(label("Claviger", size=24, bold=True), alignment=Qt.AlignHCenter)
        v.addWidget(label(tr("enter_master"), muted=True), alignment=Qt.AlignHCenter)
        pw = secret_field()
        v.addWidget(pw)

        def enter():
            try:
                self.vault = core.Vault.open(pw.text())
            except (core.VaultError, OSError) as e:
                return self.error(e)
            self.show_vault()

        pw.returnPressed.connect(enter)
        v.addWidget(btn(tr("unlock"), enter, primary=True))
        v.addWidget(btn(tr("restore_backup"), self.restore))
        pw.setFocus()

    # --- schermata principale

    def show_vault(self):
        root = self.page(QHBoxLayout)
        root.addWidget(self.build_side())
        root.addWidget(self.build_list())
        detail = QWidget()
        self.detail = QVBoxLayout(detail)
        self.detail.setContentsMargins(36, 28, 36, 28)
        root.addWidget(detail, 1)
        self.refresh()
        self.idle.start()

    def build_side(self):
        side = QFrame()
        side.setObjectName("side")
        side.setFixedWidth(220)
        v = QVBoxLayout(side)
        v.setContentsMargins(12, 20, 12, 16)
        v.setSpacing(4)
        head = QHBoxLayout()
        head.setContentsMargins(12, 0, 12, 14)
        head.setSpacing(10)
        logo = QLabel()
        logo.setPixmap(self.logo(28))
        head.addWidget(logo)
        head.addWidget(label("Claviger", size=16, bold=True))
        head.addStretch()
        v.addLayout(head)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        inner = QWidget()
        self.nav_box = QVBoxLayout(inner)
        self.nav_box.setContentsMargins(0, 0, 0, 0)
        self.nav_box.setSpacing(4)
        self.nav_box.setAlignment(Qt.AlignTop)
        scroll.setWidget(inner)
        v.addWidget(scroll, 1)
        v.addWidget(btn(tr("settings"), self.settings_dialog))
        v.addWidget(btn(tr("backup"), self.backup))
        v.addWidget(btn(tr("lock_now"), self.lock, primary=True))
        return side

    def build_list(self):
        col = QFrame()
        col.setObjectName("listcol")
        col.setFixedWidth(340)
        v = QVBoxLayout(col)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(0)
        top = QHBoxLayout()
        top.setContentsMargins(16, 16, 16, 8)
        top.setSpacing(8)
        self.search = QLineEdit()
        self.search.setPlaceholderText(tr("search_ph"))
        self.search.textChanged.connect(lambda _: self.refresh())
        top.addWidget(self.search, 1)
        top.addWidget(btn(tr("new_btn"), lambda: self.edit(new=True), primary=True))
        v.addLayout(top)
        self.list = QListWidget()
        self.list.currentItemChanged.connect(self.on_select)
        self.list.itemDoubleClicked.connect(lambda _: self.edit())
        v.addWidget(self.list, 1)
        self.note = label(tr("no_results"), muted=True)
        self.note.setAlignment(Qt.AlignCenter)
        v.addWidget(self.note)
        self.clip_label = label()
        self.clip_label.setObjectName("foot")
        v.addWidget(self.clip_label)
        return col

    def refresh_nav(self, entries, cats):
        clear(self.nav_box)

        def nav(text, count, mode, cat=None, warn=False):
            n = Nav(text, count, warn)
            n.setChecked(self.mode == mode and self.cat == cat)
            n.clicked.connect(lambda: self.set_mode(mode, cat))
            self.nav_box.addWidget(n)

        nav(tr("all_items"), len(entries), "all")
        nav(tr("favorites"), sum(bool(e.get("fav")) for e in entries), "fav")
        nav(tr("sec_check"), len(self.issues), "audit", warn=bool(self.issues))
        head = QHBoxLayout()
        head.setContentsMargins(12, 18, 0, 6)
        head.addWidget(label(tr("categories").upper(), muted=True))
        head.addStretch()
        add = btn("+", self.add_category)
        add.setObjectName("plus")
        add.setFixedSize(28, 28)
        add.setToolTip(tr("new_category"))
        add.setAccessibleName(tr("new_category"))
        head.addWidget(add)
        self.nav_box.addLayout(head)
        for c in cats:
            nav(c, sum(e.get("category") == c for e in entries), "cat", c)

    def set_mode(self, mode, cat=None):
        self.mode, self.cat = mode, cat
        self.refresh()

    def row_widget(self, e):
        w = QWidget()
        w.setAttribute(Qt.WA_TransparentForMouseEvents)  # i clic arrivano alla lista
        row = QHBoxLayout(w)
        row.setContentsMargins(16, 8, 16, 8)
        row.setSpacing(12)
        row.addWidget(avatar(e["name"]))
        col = QVBoxLayout()
        col.setSpacing(0)
        col.addWidget(label(("★ " if e.get("fav") else "") + e["name"], bold=True))
        col.addWidget(label(e.get("user", ""), muted=True))
        row.addLayout(col, 1)
        return w

    def refresh(self):
        if not self.vault:
            return
        entries, cats = self.vault.entries, self.vault.all_categories()
        self.issues = {e["id"]: found for e, found in self.vault.audit()}
        if self.mode == "cat" and self.cat not in cats:
            self.mode, self.cat = "all", None
        self.refresh_nav(entries, cats)
        query, chosen = self.search.text().lower(), None
        self.list.blockSignals(True)
        self.list.clear()
        for e in sorted(entries, key=lambda e: (not e.get("fav"), e["name"].lower())):
            if (self.mode == "fav" and not e.get("fav")) or (self.mode == "audit" and e["id"] not in self.issues) \
                    or (self.mode == "cat" and e.get("category") != self.cat):
                continue
            if query not in f"{e['name']} {e['user']} {e['url']} {e.get('category', '')}".lower():
                continue
            item = QListWidgetItem()
            item.setData(Qt.UserRole, e["id"])
            item.setSizeHint(QSize(0, 60))
            self.list.addItem(item)
            self.list.setItemWidget(item, self.row_widget(e))
            if e["id"] == self.sel_id:
                chosen = item
        chosen = chosen or (self.list.item(0) if self.list.count() else None)
        self.list.setCurrentItem(chosen)
        self.list.blockSignals(False)
        self.sel_id = chosen.data(Qt.UserRole) if chosen else None
        self.note.setVisible(self.list.count() == 0)
        self.update_clip()
        self.render_detail()

    def on_select(self, current, _previous):
        self.sel_id = current.data(Qt.UserRole) if current else None
        self.revealed = False
        self.render_detail()

    def selected(self):
        return next((e for e in self.vault.entries if e["id"] == self.sel_id), None) if self.vault else None

    def field(self, name, value, buttons=(), extra=None):
        f = QFrame()
        f.setObjectName("frow")
        row = QHBoxLayout(f)
        row.setContentsMargins(0, 14, 0, 14)
        col = QVBoxLayout()
        col.setSpacing(4)
        col.addWidget(label(name, muted=True))
        col.addWidget(value)
        if extra:
            col.addWidget(extra)
        row.addLayout(col, 1)
        for text, action, primary in buttons:
            row.addWidget(btn(text, action, primary))
        return f

    def render_detail(self):
        clear(self.detail)
        e = self.selected()
        if not e:
            self.detail.addStretch()
            empty = label(tr("empty_detail"), muted=True)
            empty.setAlignment(Qt.AlignCenter)
            self.detail.addWidget(empty)
            self.detail.addStretch()
            return
        head = QHBoxLayout()
        head.setSpacing(16)
        head.addWidget(avatar(e["name"], 56))
        info = QVBoxLayout()
        info.setSpacing(2)
        info.addWidget(label(e["name"], size=22, bold=True))
        sub = " · ".join(x for x in (host(e.get("url", "")), e.get("category", "")) if x)
        if sub:
            info.addWidget(label(sub, muted=True))
        head.addLayout(info, 1)
        head.addWidget(btn(tr("edit"), self.edit))
        head.addWidget(btn(tr("delete"), self.delete))
        self.detail.addLayout(head)
        found = self.issues.get(e["id"])
        if found:
            warn = label(tr("to_check", issues=", ".join(tr(ISSUES[i]) for i in found)), wrap=True)
            warn.setStyleSheet("color:#F0B25A")
            self.detail.addSpacing(10)
            self.detail.addWidget(warn)
        self.detail.addSpacing(8)

        def value(text, mono=False):
            l = label(text, wrap=True)
            l.setTextInteractionFlags(Qt.TextSelectableByMouse)
            if mono:
                l.setStyleSheet("font-family:Consolas,'Courier New',monospace")
            return l

        if e.get("user"):
            self.detail.addWidget(self.field(tr("f_user"), value(e["user"]),
                                             [(tr("copy"), lambda: self.copy("user"), False)]))
        meter = StrengthMeter()
        meter.set_password(e["password"])
        shown = value(e["password"], mono=True) if self.revealed else value("•" * 16, mono=True)
        self.detail.addWidget(self.field(
            tr("f_password"), shown,
            [(tr("hide") if self.revealed else tr("show"), self.toggle_reveal, False),
             (tr("copy_pw"), lambda: self.copy("password"), True)], extra=meter))
        if e.get("url"):
            self.detail.addWidget(self.field(tr("f_site"), value(e["url"]), [(tr("open"), self.open_url, False)]))
        if e.get("notes"):
            self.detail.addWidget(self.field(tr("f_notes"), value(e["notes"])))
        self.detail.addStretch()
        self.detail.addWidget(btn(tr("autotype"), self.autotype), alignment=Qt.AlignLeft)

    def toggle_reveal(self):
        self.revealed = not self.revealed
        self.render_detail()

    def open_url(self):
        e = self.selected()
        url = e["url"].strip() if e else ""
        if url:
            url = url if "://" in url else "https://" + url
            if urlparse(url).scheme in ("http", "https"):  # mai file:, javascript: e simili
                QDesktopServices.openUrl(QUrl(url))

    # --- azioni

    def edit(self, new=False):
        entry = {"category": self.cat or "", "fav": self.mode == "fav"} if new else self.selected()
        if entry is None:
            return
        dialog = EntryDialog(self, entry, self.vault.all_categories())
        if dialog.exec() and self.vault:
            try:
                self.sel_id = self.vault.put(dialog.result_entry())["id"]
            except (core.VaultError, OSError) as e:
                self.error(e)
            self.refresh()

    def add_category(self):
        dialog = CategoryDialog(self, self.vault.all_categories())
        if dialog.exec() and self.vault:
            try:
                name = self.vault.add_category(dialog.name())
            except (core.VaultError, OSError) as e:
                return self.error(e)
            if name:
                self.mode, self.cat = "cat", name
            self.refresh()

    def delete(self):
        e = self.selected()
        if e and QMessageBox.question(self, tr("delete"), tr("delete_q", name=e["name"])) == QMessageBox.Yes and self.vault:
            try:
                self.vault.delete(e["id"])
            except (core.VaultError, OSError) as err:
                self.error(err)
            self.sel_id = None
            self.refresh()

    def settings_dialog(self):
        dialog = SettingsDialog(self, self.cfg, self.change_master)
        if dialog.exec() and self.vault:
            self.cfg.update(dialog.values())
            self.apply_language(self.cfg["language"])
            self.apply_prefs()
            self.save_cfg()
            self.show_vault()

    def copy(self, key):
        e = self.selected()
        if e:
            self.copied = e[key]
            mime = QMimeData()
            mime.setText(self.copied)
            # esclude il testo da cronologia Win+V e sincronizzazione cloud
            for name in ("ExcludeClipboardContentFromMonitorProcessing",
                         "CanIncludeInClipboardHistory", "CanUploadToCloudClipboard"):
                mime.setData(f'application/x-qt-windows-mime;value="{name}"', bytes(4))
            QApplication.clipboard().setMimeData(mime)
            self.clip.start()
            self.update_clip()

    def update_clip(self):
        if self.clip_label:
            self.clip_label.setText(
                tr("clip_cd", s=ceil(self.clip.remainingTime() / 1000)) if self.clip.isActive() else "")

    def change_master(self):
        values = []
        for key in ("cur_pw", "new_pw", "repeat_new"):
            text, ok = QInputDialog.getText(self, tr("master_title"), tr(key), QLineEdit.Password)
            if not ok or not self.vault:
                return
            values.append(text)
        try:
            if values[1] != values[2]:
                raise core.VaultError("err_nomatch")
            self.vault.change_password(values[0], values[1])
        except (core.VaultError, OSError) as e:
            return self.error(e)
        QMessageBox.information(self, "Claviger", tr("pw_changed"))

    def autotype(self):
        e = self.selected()
        if not e:
            return
        entry_id = e["id"]
        self.showMinimized()  # hai 3 secondi per cliccare sul campo password

        def send():
            # annulla se nel frattempo si è bloccato o sei ancora su Claviger
            if not self.vault or self.isActiveWindow():
                return
            entry = next((x for x in self.vault.entries if x["id"] == entry_id), None)
            if entry:
                Controller().type(entry["password"])

        QTimer.singleShot(3000, send)

    def clear_clipboard(self):
        if self.copied is not None and QApplication.clipboard().text() == self.copied:
            QApplication.clipboard().clear()
        self.copied = None
        self.update_clip()

    def backup(self):
        dest, _ = QFileDialog.getSaveFileName(self, tr("save_backup"), "claviger-backup.clv")
        if dest and self.vault:
            try:
                self.vault.backup(dest)
            except (core.VaultError, OSError) as e:
                self.error(e)

    def restore(self):
        source, _ = QFileDialog.getOpenFileName(self, tr("pick_backup"), "", "Vault (*.clv)")
        if not source:
            return
        pw, ok = QInputDialog.getText(self, tr("restore_title"), tr("backup_pw"), QLineEdit.Password)
        if ok:
            try:
                core.restore(source, pw)
            except (core.VaultError, OSError) as e:
                return self.error(e)
            self.show_login()

    def lock(self):
        if not self.vault:
            return
        self.vault = self.sel_id = None
        self.revealed = False
        self.idle.stop()
        self.clear_clipboard()
        while (dialog := QApplication.activeModalWidget()):
            dialog.close()
            if dialog.isVisible():
                break
        self.show_login()

    def closeEvent(self, event):
        self.clear_clipboard()
        event.accept()


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(QSS.replace("ARROW", Path(resource("arrow.png")).as_posix()))
    if sys.platform == "win32":  # icona corretta nella barra delle applicazioni
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Claviger.App")
    app.setWindowIcon(QIcon(resource("claviger.ico")))
    window = Window()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
