import serial
import re
from time import monotonic
from serial.tools import list_ports

from AppDirektorij import CitanjeCOm, PisanjeCOM


def LastUsedCOM() -> str | None:
    return CitanjeCOm() or None


def SerialSendReceive(com: str, spremljeni: bool = False) -> serial.Serial | None:
    try:
        veza = serial.Serial(com, baudrate=115200, timeout=1, write_timeout=1)
    except serial.SerialException:
        return None

    prepoznat = False
    try:
        # Otvaranje porta može ponovno pokrenuti ESP32.
        strane = set()
        for _ in range(2):
            veza.write(b"Tko si ti\n")
            kraj = monotonic() + 1.2
            while monotonic() < kraj:
                red = veza.readline().rstrip(b"\r\n")
                if red == b"MacroPad_v1":
                    prepoznat = True
                    return veza
                # Stariji firmware nakon prvog upita samo šalje stanja A i B.
                if spremljeni and re.fullmatch(rb"[AB] [01]{8}", red):
                    strane.add(red[:1])
                    if len(strane) == 2:
                        prepoznat = True
                        return veza
    except serial.SerialException:
        pass
    finally:
        if not prepoznat:
            veza.close()
    return None


def portList() -> tuple[list[str], int]:
    portovi = [port.device for port in list_ports.comports()]
    return portovi, len(portovi)


def IdentificationHandshake(prekinuto=lambda: False) -> serial.Serial | None:
    spremljeni = LastUsedCOM()
    portovi, _ = portList()
    if spremljeni in portovi:
        portovi.remove(spremljeni)
        portovi.insert(0, spremljeni)

    for port in portovi:
        if prekinuto():
            return None
        veza = SerialSendReceive(port, port == spremljeni)
        if veza is not None:
            if port != spremljeni:
                try:
                    PisanjeCOM(port)
                except OSError as greska:
                    print(f"Ne mogu spremiti {port} u COM.txt: {greska}")
            return veza
    return None
