import os
from tempfile import TemporaryDirectory
from threading import Event
from unittest import TestCase, main as test_main
from unittest.mock import MagicMock, patch

from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QApplication, QSystemTrayIcon

import main
import Uredjivac as ui


class Distribucija(TestCase):
    def test_tray(self):
        spreman, ponovljen, zavrsen = Event(), Event(), Event()
        greske = []

        def monitor(config, stop, status, greska, reconnect):
            spreman.set()
            while not stop.is_set():
                if reconnect.wait(0.01):
                    reconnect.clear()
                    ponovljen.set()
            zavrsen.set()

        def provjera():
            app = QApplication.instance()
            try:
                tray = app.findChild(QSystemTrayIcon)
                editor = next(w for w in app.topLevelWidgets() if isinstance(w, ui.Uredjivac))
                self.assertTrue(tray.isVisible() and not tray.icon().isNull() and spreman.wait(2))
                self.assertFalse(editor.isVisible())
                akcije = {a.text(): a for a in tray.contextMenu().actions()}
                akcije["Otvori MacroPad"].trigger()
                self.assertTrue(editor.isVisible())
                editor.close()
                self.assertFalse(editor.isVisible() or zavrsen.is_set())
                akcije["Ponovno poveži uređaj"].trigger()
                self.assertTrue(ponovljen.wait(2))
                akcije["Izlaz"].trigger()
            except BaseException as exc:
                greske.append(exc)
                app.quit()

        qt_exec = QApplication.exec

        def izvrsi(app):
            QTimer.singleShot(100, provjera)
            return qt_exec()

        with TemporaryDirectory() as putanja, patch.dict(os.environ, {"USERPROFILE": putanja}), \
                patch.object(QApplication, "exec", izvrsi):
            self.assertEqual(ui.pokreni(monitor, True), 0)
        if greske:
            raise greske[0]
        self.assertTrue(zavrsen.is_set())

    def test_usb_reconnect(self):
        stop, reconnect = Event(), Event()
        veze = [MagicMock(), MagicMock()]
        veze[0].readline.side_effect = OSError("USB")

        def kraj():
            stop.set()
            return b""

        veze[1].readline.side_effect = kraj
        with patch.object(main, "IdentificationHandshake", side_effect=veze):
            main.prati_uredaj(dict, stop, lambda s: reconnect.set() if s == "Čekam uređaj" else None,
                              lambda _: None, reconnect)
        for veza in veze:
            veza.__exit__.assert_called_once()


if __name__ == "__main__":
    test_main()
