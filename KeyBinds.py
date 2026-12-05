from contextlib import ExitStack
from functools import cache
import os
from pathlib import Path
import subprocess
from tempfile import NamedTemporaryFile
from threading import Thread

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


def HotkeyAction(config: dict, prekinuto=lambda: False) -> None:
    tipke = razrijesi_tipke(config.get("keys"))

    ponavljanje = config.get("repeat", {})
    if not isinstance(ponavljanje, dict):
        raise ValueError("Polje repeat mora biti objekt.")
    broj = 1
    if ponavljanje.get("mode", "once") != "once":
        broj = ponavljanje.get("count")
        if isinstance(broj, str) and broj.strip().isdecimal():
            broj = int(broj)
        if type(broj) is not int or broj < 0:
            raise ValueError("U repeat.count upiši cijeli broj veći ili jednak 0.")

    tipkovnica = _tipkovnica()
    try:
        for _ in range(broj):
            if prekinuto():
                return
            with ExitStack() as otpustanje:
                for tipka in tipke:
                    tipkovnica.press(tipka)
                    otpustanje.callback(tipkovnica.release, tipka)
    except Controller.InvalidKeyException as greska:
        raise ValueError(f"Tipkovnica ne podržava tipku: {greska}") from greska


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
