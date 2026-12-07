from contextlib import ExitStack
from functools import cache
import os
from pathlib import Path
import subprocess
from tempfile import NamedTemporaryFile
from threading import Event, Lock, Thread
from time import sleep

from pynput.keyboard import Controller, Key

from AppDirektorij import LoadJsonConfig


@cache
def _tipkovnica() -> Controller:
    return Controller()


@cache
def _konfiguracija() -> dict:
    return LoadJsonConfig()


def KeyBind(oznaka: str | int, konfiguracija: dict | None = None, prekinuto=lambda: False) -> None:
    if isinstance(oznaka, int):
        oznaka = f"A{oznaka}"
    if konfiguracija is None:
        konfiguracija = _konfiguracija()
    postavke = konfiguracija.get(oznaka)
    if not isinstance(postavke, dict):
        raise ValueError("Nedostaju postavke tipke.")

    naziv = postavke.get("action")
    if not isinstance(naziv, str) or naziv not in ACTIONS:
        raise ValueError(f"Nepoznata akcija: {naziv!r}.")
    if naziv == "hotkey":
        HotkeyAction(postavke, prekinuto)
    else:
        ACTIONS[naziv](postavke)


def razrijesi_tipke(nazivi: list):
    if not isinstance(nazivi, list):
        raise ValueError("Polje keys mora biti popis tipki.")
    tipke = []
    for naziv in nazivi:
        if not isinstance(naziv, str):
            raise ValueError(f"Neispravna tipka: {naziv!r}.")
        if len(naziv) == 1:
            tipke.append(naziv)
        elif naziv in Key.__members__:
            tipke.append(Key[naziv])
        else:
            raise ValueError(f"Nepoznata tipka: {naziv!r}.")
    return tipke


def raspored_ponavljanja(config):
    ponavljanje = config.get("repeat", {})
    if not isinstance(ponavljanje, dict):
        raise ValueError("Polje repeat mora biti objekt.")
    mod = ponavljanje.get("mode", "once")
    razmak = ponavljanje.get("delay_ms", 100 if mod == "hold" else 0)
    if type(razmak) is not int or not 0 <= razmak <= 2147483647:
        raise ValueError("Razmak mora biti cijeli broj milisekundi od 0 do 2147483647.")
    if mod == "hold":
        return None, max(1, razmak) / 1000
    broj = 1
    if mod != "once":
        broj = ponavljanje.get("count")
        if isinstance(broj, str) and broj.strip().isdecimal():
            broj = int(broj)
        if type(broj) is not int or broj < 0:
            raise ValueError("U repeat.count upiši cijeli broj veći ili jednak 0.")

    return broj, razmak / 1000


_slanje = Lock()


def posalji_kombinaciju(tipke, prekinuto):
    try:
        with _slanje:
            if prekinuto():
                return
            tipkovnica = _tipkovnica()
            with ExitStack() as otpustanje:
                for tipka in tipke:
                    tipkovnica.press(tipka)
                    otpustanje.callback(tipkovnica.release, tipka)
    except Controller.InvalidKeyException as greska:
        raise ValueError(f"Tipkovnica ne podržava tipku: {greska}") from greska


def HotkeyAction(config: dict, prekinuto=lambda: False) -> None:
    tipke = razrijesi_tipke(config.get("keys"))
    broj, razmak = raspored_ponavljanja(config)
    if broj is None:
        raise ValueError("Za ponavljanje tijekom držanja potreban je signal otpuštanja.")
    for i in range(broj):
        if prekinuto() or not tipke:
            break
        if i and razmak:
            sleep(razmak)
        posalji_kombinaciju(tipke, prekinuto)


class Ponavljanja:
    """Jedna serijska veza posjeduje sva svoja aktivna ponavljanja."""

    def __init__(self):
        self.poslovi = []
        self.drzanja = {}

    def otpusti(self, oznaka):
        prekid = self.drzanja.pop(oznaka, None)
        if prekid is not None:
            prekid.set()

    def pritisni(self, oznaka, konfiguracija, prekinuto, greske):
        config = konfiguracija.get(oznaka)
        if not isinstance(config, dict) or config.get("action") != "hotkey":
            KeyBind(oznaka, konfiguracija, prekinuto)
            return
        tipke = razrijesi_tipke(config.get("keys"))
        broj, razmak = raspored_ponavljanja(config)
        if broj == 0 or not tipke or prekinuto():
            return
        posalji_kombinaciju(tipke, prekinuto)
        if broj == 1:
            return
        prekid = Event()
        if broj is None:
            self.drzanja[oznaka] = prekid

        def prekinuto_ponavljanje():
            return prekid.is_set() or prekinuto()

        def ponavljaj():
            izvrseno = 1
            try:
                while broj is None or izvrseno < broj:
                    if prekid.wait(razmak) or prekinuto():
                        return
                    posalji_kombinaciju(tipke, prekinuto_ponavljanje)
                    izvrseno += 1
            except (ValueError, OSError) as greska:
                greske(f"{oznaka}: {greska}")

        self.poslovi = [(p, t) for p, t in self.poslovi if t.is_alive()]
        nit = Thread(target=ponavljaj, daemon=True)
        self.poslovi.append((prekid, nit))
        nit.start()

    def close(self):
        for prekid, _ in self.poslovi:
            prekid.set()
        for _, nit in self.poslovi:
            nit.join()


def ProgramAction(config: dict) -> None:
    raise ValueError("Akcija program još nije podržana.")


def ScriptAction(config: dict) -> None:
    tekst = config.get("script")
    if not isinstance(tekst, str) or not tekst.strip():
        raise ValueError("Upiši CMD skriptu za ovu tipku.")
    if os.name != "nt":
        raise ValueError("CMD skripte možeš pokrenuti na Windowsu.")

    with NamedTemporaryFile(suffix=".cmd", delete=False) as datoteka:
        putanja = Path(datoteka.name)
    try:
        putanja.write_text("@chcp 65001 >nul\n" + tekst + "\n", encoding="utf-8")
        cmd = Path(os.environ["SystemRoot"]) / "System32" / "cmd.exe"
        proces = subprocess.Popen(
            'cmd.exe /d /s /c ""%MACROPAD_CMD_FILE%""',
            executable=cmd,
            env={**os.environ, "MACROPAD_CMD_FILE": str(putanja)},
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
    except (OSError, ValueError):
        putanja.unlink(missing_ok=True)
        raise

    def pocisti():
        proces.wait()
        putanja.unlink(missing_ok=True)

    Thread(target=pocisti, daemon=True).start()


ACTIONS = {"hotkey": HotkeyAction, "program": ProgramAction, "script": ScriptAction}
