import sys
from hashlib import sha256
from pathlib import Path
from tempfile import gettempdir
from threading import Event

from PyQt6.QtCore import QEvent, QLockFile, Qt, QThread, pyqtSignal
from PyQt6.QtGui import QIcon
from PyQt6.QtNetwork import QLocalServer, QLocalSocket
from PyQt6.QtWidgets import (
    QApplication, QButtonGroup, QComboBox, QDialog, QFrame, QGridLayout, QHBoxLayout,
    QLabel, QLineEdit, QMessageBox, QPlainTextEdit, QPushButton, QSpinBox, QVBoxLayout, QWidget,
)

from AppDirektorij import LoadJsonConfig, SpremiKonfiguraciju
from PyQt6.QtWidgets import QMenu, QSystemTrayIcon
from KeyBinds import ScriptAction, razrijesi_tipke


STIL = """
QWidget { background: #10191e; color: #eaf3f1; font: 10pt "Segoe UI"; }
QLabel { background: transparent; }
QLabel#naslov { font-size: 24pt; font-weight: 700; }
QLabel#strana { font-size: 12pt; font-weight: 600; }
QLabel#odabrana { font-size: 29pt; font-weight: 700; color: #9de7cf; }
QLabel#sekundarno { color: #b2c4c6; }
QLabel#status { background: #213438; color: #c4e5df; border-radius: 12px; padding: 6px 12px; }
QFrame#panel { background: #19272c; border-radius: 14px; }
QPushButton, QLineEdit, QComboBox { border: 1px solid #43575b; border-radius: 7px; padding: 8px; }
QPushButton { background: #223237; }
QPushButton:hover { background: #30464b; }
QPushButton:checked { background: #234b43; border: 2px solid #8ce2c4; color: #c2ffe6; }
QPushButton:focus, QLineEdit:focus, QComboBox:focus { border: 2px solid #8ce2c4; }
QPushButton#spremi { background: #9de7cf; color: #0e2921; font-weight: 700; }
QLineEdit:disabled, QPushButton#spremi:disabled { background: #29383c; color: #9aabad; }
"""

# Pozadina, obrub i naglasak za četiri bloka, redom slijeva nadesno.
BOJE_BLOKOVA = (
    ("#193c39", "#36625a", "#9ae4cc"),
    ("#20344d", "#405b7a", "#accfff"),
    ("#363049", "#615577", "#dbc5ff"),
    ("#403428", "#715c43", "#f4ce98"),
)


class SnimanjeTipki(QDialog):
    posebne = {
        Qt.Key.Key_Control: "ctrl", Qt.Key.Key_Shift: "shift",
        Qt.Key.Key_Alt: "alt", Qt.Key.Key_AltGr: "alt_gr", Qt.Key.Key_Meta: "cmd",
        Qt.Key.Key_Return: "enter", Qt.Key.Key_Enter: "enter", Qt.Key.Key_Space: "space",
        Qt.Key.Key_Tab: "tab", Qt.Key.Key_Backtab: "tab", Qt.Key.Key_Escape: "esc",
        Qt.Key.Key_Backspace: "backspace", Qt.Key.Key_Delete: "delete",
        Qt.Key.Key_Insert: "insert", Qt.Key.Key_PageUp: "page_up",
        Qt.Key.Key_PageDown: "page_down", Qt.Key.Key_CapsLock: "caps_lock",
        Qt.Key.Key_NumLock: "num_lock", Qt.Key.Key_ScrollLock: "scroll_lock",
        Qt.Key.Key_Print: "print_screen", Qt.Key.Key_Pause: "pause",
        Qt.Key.Key_Menu: "menu", Qt.Key.Key_Home: "home", Qt.Key.Key_End: "end",
        Qt.Key.Key_Left: "left", Qt.Key.Key_Right: "right",
        Qt.Key.Key_Up: "up", Qt.Key.Key_Down: "down",
        Qt.Key.Key_VolumeUp: "media_volume_up", Qt.Key.Key_VolumeDown: "media_volume_down",
        Qt.Key.Key_VolumeMute: "media_volume_mute", Qt.Key.Key_MediaNext: "media_next",
        Qt.Key.Key_MediaPrevious: "media_previous", Qt.Key.Key_MediaTogglePlayPause: "media_play_pause",
    }

    def __init__(self, roditelj, oznaka):
        super().__init__(roditelj)
        self.tipke = []
        self.nepodrzana_tipka = False
        self.setWindowTitle(f"Snimanje tipki · {oznaka}")
        self.setMinimumWidth(420)
        forma = QVBoxLayout(self)
        forma.setContentsMargins(22, 18, 22, 18)
        forma.setSpacing(12)
        forma.addWidget(QLabel(f"Pritisni kombinaciju za {oznaka}."))
        self.prikaz = QLabel("Čekam pritisak…")
        self.prikaz.setTextFormat(Qt.TextFormat.PlainText)
        self.prikaz.setWordWrap(True)
        self.prikaz.setObjectName("strana")
        forma.addWidget(self.prikaz)
        gumbi = QHBoxLayout()
        odustani = QPushButton("Odustani")
        odustani.clicked.connect(self.reject)
        self.zaustavi = QPushButton("Zaustavi snimanje")
        self.zaustavi.setObjectName("spremi")
        self.zaustavi.setEnabled(False)
        self.zaustavi.clicked.connect(self.accept)
        for gumb in (odustani, self.zaustavi):
            gumb.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            gumb.setAutoDefault(False)
            gumbi.addWidget(gumb)
        forma.addLayout(gumbi)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setFocus()

    def event(self, dogadjaj):
        vrsta = dogadjaj.type()
        if vrsta == QEvent.Type.ShortcutOverride:
            dogadjaj.accept()
            return True
        if vrsta != QEvent.Type.KeyPress:
            return super().event(dogadjaj)
        if dogadjaj.isAutoRepeat() or self.nepodrzana_tipka:
            return True
        kod = dogadjaj.key()
        naziv = self.posebne.get(kod)
        if Qt.Key.Key_F1 <= kod <= Qt.Key.Key_F35:
            naziv = f"f{kod - Qt.Key.Key_F1 + 1}"
        elif naziv is None:
            # Ctrl+C može dati kontrolni znak u text(); key() zadržava slovo.
            if 0 < kod <= 0x10ffff and chr(kod).isprintable():
                naziv = chr(kod).lower()
            else:
                naziv = dogadjaj.text()
        try:
            razrijesi_tipke([naziv])
        except ValueError:
            self.prikaz.setText("Ova tipka nije podržana. Odustani i snimi novu kombinaciju.")
            self.zaustavi.setEnabled(False)
            self.tipke.clear()
            self.nepodrzana_tipka = True
            return True
        if naziv not in self.tipke:
            self.tipke.append(naziv)
        self.prikaz.setText(" + ".join(self.tipke))
        self.zaustavi.setEnabled(True)
        return True


class Uredaj(QThread):
    status = pyqtSignal(str)
    greska = pyqtSignal(str)

    def __init__(self, prati, konfiguracija):
        super().__init__()
        self.prati = prati
        self.konfiguracija = konfiguracija
        self.prekid = Event()
        self.ponovno = Event()

    def run(self):
        self.prati(lambda: self.konfiguracija, self.prekid, self.status.emit, self.greska.emit, self.ponovno)

    def postavi_konfiguraciju(self, nova):
        self.konfiguracija = nova


class Uredjivac(QWidget):
    spremljeno = pyqtSignal(dict)

    def __init__(self, konfiguracija):
        super().__init__()
        self.konfiguracija = konfiguracija
        self.oznaka = "A0"
        self.gumbi = {}
        self.setWindowTitle("MacroPad · Uređivač tipki")
        self.resize(990, 590)
        self.setStyleSheet(STIL)
        okvir = QVBoxLayout(self)
        okvir.setContentsMargins(30, 22, 30, 22)
        okvir.setSpacing(18)
        zaglavlje = QHBoxLayout()
        naslov = QLabel("MacroPad")
        naslov.setObjectName("naslov")
        zaglavlje.addWidget(naslov)
        zaglavlje.addStretch()
        self.status = QLabel("Čekam uređaj")
        self.status.setObjectName("status")
        zaglavlje.addWidget(self.status)
        okvir.addLayout(zaglavlje)

        sadrzaj = QHBoxLayout()
        sadrzaj.setSpacing(22)
        okvir.addLayout(sadrzaj, 1)
        raspored = QVBoxLayout()
        sadrzaj.addLayout(raspored, 3)
        grupa = QButtonGroup(self)
        mreza = QGridLayout()
        mreza.setSpacing(8)
        mreza.setColumnMinimumWidth(2, 10)
        mreza.setRowMinimumHeight(2, 10)
        raspored.addLayout(mreza)
        for i in range(16):
            red, stupac = divmod(i, 4)
            strana = "A" if i < 8 else "B"
            oznaka = f"{strana}{i % 8}"
            pozadina, obrub, naglasak = BOJE_BLOKOVA[2 * (red // 2) + stupac // 2]
            gumb = QPushButton()
            gumb.setMinimumSize(86, 78)
            gumb.setStyleSheet(f"""
                QPushButton {{ background: {pozadina}; border: 1px solid {obrub};
                               border-radius: 12px; color: {naglasak}; font-weight: 600; }}
                QPushButton:hover, QPushButton:focus {{ border: 2px solid {naglasak}; }}
                QPushButton:checked {{ background: {naglasak}; color: #172027;
                                       border: 2px solid {naglasak}; }}
            """)
            gumb.setProperty("brojTipke", i + 1)
            gumb.setCheckable(True)
            gumb.setAccessibleName(f"Tipka {i + 1} ({oznaka})")
            grupa.addButton(gumb)
            self.gumbi[oznaka] = gumb
            self.osvjezi_gumb(oznaka)
            gumb.clicked.connect(lambda _, k=oznaka: self.odaberi(k))
            mreza.addWidget(gumb, red + red // 2, stupac + stupac // 2)
        raspored.addStretch()

        panel = QFrame()
        panel.setObjectName("panel")
        sadrzaj.addWidget(panel, 2)
        forma = QVBoxLayout(panel)
        forma.setContentsMargins(22, 18, 22, 20)
        forma.setSpacing(8)
        forma.addWidget(QLabel("Postavke tipke"))
        self.naslov_tipke = QLabel()
        self.naslov_tipke.setObjectName("odabrana")
        forma.addWidget(self.naslov_tipke)
        self.tipke = QLineEdit()
        self.tipke.setPlaceholderText("npr. ctrl_l c")
        self.mod = QComboBox()
        self.mod.addItem("Jednom", "once")
        self.mod.addItem("Ponovi", "repeat")
        self.mod.addItem("Dok je tipka pritisnuta", "hold")
        self.mod.addItem("CMD skripta", "script")
        self.skripta = QPlainTextEdit()
        self.skripta.setPlaceholderText('start "" chrome.exe\nstart "" "spotify:"')
        self.skripta.setTabChangesFocus(True)
        self.broj = QLineEdit()
        self.broj.setMaximumWidth(110)
        self.razmak = QSpinBox()
        self.razmak.setRange(0, 2147483647)
        self.razmak.setSuffix(" ms")
        self.polja_precaca = []
        for naziv, polje in (("Način rada", self.mod), ("Tipke (odvoji razmakom)", self.tipke),
                             ("Broj ponavljanja", self.broj), ("Razmak između pritisaka", self.razmak),
                             ("CMD naredbe", self.skripta)):
            labela = QLabel(naziv)
            labela.setBuddy(polje)
            forma.addWidget(labela)
            forma.addWidget(polje)
            if polje in (self.tipke, self.broj):
                self.polja_precaca.extend((labela, polje))
            if polje is self.skripta:
                self.naslov_skripte = labela
            if polje is self.razmak:
                self.naslov_razmaka = labela
            if polje is self.broj:
                self.naslov_broja = labela
            if polje is self.tipke:
                snimi = QPushButton("Snimi kombinaciju…")
                snimi.clicked.connect(self.snimi_kombinaciju)
                forma.addWidget(snimi)
                self.polja_precaca.append(snimi)
        self.poruka = QLabel()
        self.poruka.setWordWrap(True)
        self.poruka.setObjectName("sekundarno")
        forma.addWidget(self.poruka)
        forma.addStretch()
        self.spremi = QPushButton("Spremi prečac")
        self.spremi.setObjectName("spremi")
        forma.addWidget(self.spremi)
        self.pokreni = QPushButton("Pokreni spremljenu skriptu")
        self.pokreni.clicked.connect(self.pokreni_skriptu)
        forma.addWidget(self.pokreni)
        self.spremi.clicked.connect(self.zapisi)
        self.tipke.textChanged.connect(self.promjena)
        self.broj.textChanged.connect(self.promjena)
        self.razmak.valueChanged.connect(self.promjena)
        self.skripta.textChanged.connect(self.promjena)
        self.mod.currentIndexChanged.connect(self.promjena)
        self.ucitaj("A0")

    def snimi_kombinaciju(self):
        dijalog = SnimanjeTipki(self, self.oznaka)
        if dijalog.exec() == QDialog.DialogCode.Accepted:
            self.tipke.setText(" ".join(dijalog.tipke))
        dijalog.deleteLater()

    def osvjezi_gumb(self, oznaka):
        postavke = self.konfiguracija.get(oznaka)
        prikaz = "Slobodno"
        if isinstance(postavke, dict):
            if postavke.get("action") == "script":
                prikaz = "CMD skripta"
            elif postavke.get("action") != "hotkey":
                prikaz = str(postavke.get("action", "—"))
            elif isinstance(postavke.get("keys"), list) and postavke["keys"]:
                prikaz = " + ".join(map(str, postavke["keys"]))
        gumb = self.gumbi[oznaka]
        kratak = gumb.fontMetrics().elidedText(prikaz, Qt.TextElideMode.ElideRight, 78)
        gumb.setText(f"{gumb.property('brojTipke')}\n{kratak.replace('&', '&&')}")
        gumb.setToolTip(f"{oznaka} · {prikaz}")

    def vrijednosti(self):
        if self.mod.currentData() == "script":
            return "script", self.skripta.toPlainText()
        return self.tipke.text(), self.mod.currentData(), self.broj.text(), self.razmak.value()

    def promjena(self):
        skripta = self.mod.currentData() == "script"
        for polje in self.polja_precaca:
            polje.setVisible(not skripta)
        self.skripta.setVisible(skripta)
        self.naslov_skripte.setVisible(skripta)
        self.spremi.setText("Spremi skriptu" if skripta else "Spremi prečac")
        mod = self.mod.currentData()
        self.broj.setVisible(mod == "repeat")
        self.naslov_broja.setVisible(mod == "repeat")
        broj = self.broj.text().strip().lstrip("0")
        prikazi_razmak = mod == "hold" or (mod == "repeat" and broj.isdecimal() and broj != "1")
        self.razmak.setVisible(prikazi_razmak)
        self.naslov_razmaka.setVisible(prikazi_razmak)
        if mod == "hold" and self.razmak.value() == 0:
            self.razmak.setValue(100)
        self.razmak.setMinimum(1 if mod == "hold" else 0)
        self.spremi.setEnabled(self.vrijednosti() != getattr(self, "pocetne", None))
        self.pokreni.setVisible(skripta)
        self.pokreni.setEnabled(skripta and not self.spremi.isEnabled() and bool(self.skripta.toPlainText().strip()))
        self.poruka.clear()

    def pokreni_skriptu(self):
        try:
            ScriptAction(self.konfiguracija[self.oznaka])
        except (ValueError, OSError) as greska:
            self.poruka.setText(f"{self.oznaka}: {greska}")
        else:
            self.poruka.setText(f"{self.oznaka}: Skripta je pokrenuta.")

    def ucitaj(self, oznaka):
        self.oznaka = oznaka
        self.gumbi[oznaka].setChecked(True)
        self.naslov_tipke.setText(f"{self.gumbi[oznaka].property('brojTipke')} · {oznaka}")
        postavke = self.konfiguracija.get(oznaka)
        if not isinstance(postavke, dict):
            postavke = {}
        ponovi = postavke.get("repeat")
        if not isinstance(ponovi, dict):
            ponovi = {}
        tipke = postavke.get("keys")
        self.tipke.setText(" ".join("space" if k == " " else str(k) for k in tipke)
                           if isinstance(tipke, list) else "")
        tekst = postavke.get("script", "")
        self.skripta.setPlainText(tekst if isinstance(tekst, str) else "")
        mod = ponovi.get("mode", "once")
        if mod not in ("once", "hold"):
            mod = "repeat"
        self.mod.setCurrentIndex(self.mod.findData("script" if postavke.get("action") == "script" else mod))
        self.broj.setText(str(ponovi.get("count", 1)))
        razmak = ponovi.get("delay_ms", 100 if mod == "hold" else 0)
        self.razmak.setValue(min(2147483647, max(0, razmak)) if type(razmak) is int else 0)
        self.pocetne = self.vrijednosti()
        self.promjena()
        if postavke.get("action", "hotkey") not in ("hotkey", "script"):
            self.poruka.setText("Spremanjem ove postavke tipka postaje prečac.")
            self.spremi.setEnabled(True)

    def odbaci_izmjene(self):
        if self.vrijednosti() == self.pocetne:
            return True
        odgovor = QMessageBox.question(self, "Nespremljene promjene",
                                       f"Odbaciti promjene za {self.oznaka}?",
                                       QMessageBox.StandardButton.Discard | QMessageBox.StandardButton.Cancel,
                                       QMessageBox.StandardButton.Cancel)
        return odgovor == QMessageBox.StandardButton.Discard

    def odaberi(self, oznaka):
        if oznaka != self.oznaka and self.odbaci_izmjene():
            self.ucitaj(oznaka)
        else:
            self.gumbi[self.oznaka].setChecked(True)

    def zapisi(self):
        tipke = self.tipke.text().split()
        mod = self.mod.currentData()
        stare = self.konfiguracija.get(self.oznaka)
        postavke = dict(stare) if isinstance(stare, dict) else {}
        if mod == "script":
            tekst = self.skripta.toPlainText()
            if not tekst.strip():
                self.poruka.setText("Upiši barem jednu CMD naredbu.")
                return
            postavke.update(action="script", script=tekst)
        else:
            try:
                razrijesi_tipke(tipke)
                if mod == "repeat" and not self.broj.text().strip().isdecimal():
                    raise ValueError("Upiši cijeli broj ponavljanja od 0 nadalje.")
                broj = int(self.broj.text()) if mod == "repeat" else 1
            except ValueError as greska:
                self.poruka.setText(str(greska))
                return
            postavke.update(action="hotkey", keys=tipke,
                            repeat={"mode": mod, "count": broj, "delay_ms": self.razmak.value()})
        nova = {**self.konfiguracija, self.oznaka: postavke}
        try:
            SpremiKonfiguraciju(nova)
        except OSError as greska:
            self.poruka.setText(f"Spremanje nije uspjelo: {greska}")
            return
        self.konfiguracija = nova
        self.spremljeno.emit(nova)
        self.osvjezi_gumb(self.oznaka)
        self.ucitaj(self.oznaka)
        self.poruka.setText("Promjene su spremljene.")

    def closeEvent(self, dogadjaj):
        if not QApplication.instance().quitOnLastWindowClosed():
            self.hide()
            dogadjaj.ignore()
            return
        if self.odbaci_izmjene():
            dogadjaj.accept()
        else:
            dogadjaj.ignore()


def pokreni(prati, startup=False):
    app = QApplication(sys.argv)
    app.setApplicationName("MacroPad")
    app.setApplicationVersion("1.2.0")
    app.setStyle("Fusion")
    ikona = QIcon(str(Path(__file__).with_name("MacroPad.ico")))
    app.setWindowIcon(ikona)
    ime = "MacroPad-" + sha256(str(Path.home()).casefold().encode()).hexdigest()[:20]
    brava = QLockFile(str(Path(gettempdir()) / (ime + ".lock")))
    brava.setStaleLockTime(0)
    if not brava.tryLock():
        if not startup:
            veza = QLocalSocket()
            veza.connectToServer(ime)
            if veza.waitForConnected(1500):
                veza.disconnectFromServer()
        return 0
    server = QLocalServer()
    server.setSocketOptions(QLocalServer.SocketOption.UserAccessOption)
    QLocalServer.removeServer(ime)
    if not server.listen(ime):
        QMessageBox.critical(None, "MacroPad", server.errorString())
        return 1
    try:
        konfiguracija = LoadJsonConfig()
        if not isinstance(konfiguracija, dict):
            raise ValueError("Config.json mora sadržavati objekt s oznakama tipki.")
    except (OSError, ValueError) as greska:
        QMessageBox.critical(None, "Ne mogu otvoriti konfiguraciju", str(greska))
        return 1
    prozor = Uredjivac(konfiguracija)
    uredaj = Uredaj(prati, konfiguracija)
    prozor.spremljeno.connect(uredaj.postavi_konfiguraciju)
    uredaj.status.connect(prozor.status.setText)
    uredaj.greska.connect(prozor.poruka.setText)
    def otvori():
        prozor.showNormal()
        prozor.raise_()
        prozor.activateWindow()

    def druga_instanca():
        while server.hasPendingConnections():
            server.nextPendingConnection().deleteLater()
        otvori()

    server.newConnection.connect(druga_instanca)
    tray = QSystemTrayIcon(ikona, app)
    tray.setToolTip("MacroPad")
    meni = QMenu()
    meni.addAction("Otvori MacroPad", otvori)
    meni.addAction("Ponovno poveži uređaj", uredaj.ponovno.set)
    meni.addSeparator()
    def izlaz():
        if prozor.vrijednosti() != prozor.pocetne:
            otvori()
        if prozor.odbaci_izmjene():
            app.quit()

    meni.addAction("Izlaz", izlaz)
    tray.setContextMenu(meni)
    tray.activated.connect(lambda razlog: otvori() if razlog == QSystemTrayIcon.ActivationReason.Trigger else None)
    koristi_tray = sys.platform == "win32" or QSystemTrayIcon.isSystemTrayAvailable()
    if koristi_tray:
        app.setQuitOnLastWindowClosed(False)
        tray.show()
    if not startup or not koristi_tray:
        prozor.show()
    uredaj.start()
    try:
        return app.exec()
    finally:
        uredaj.prekid.set()
        uredaj.ponovno.set()
        uredaj.wait()
        tray.hide()
        server.close()
        brava.unlock()
