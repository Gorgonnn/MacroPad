import argparse
import sys
from contextlib import closing
from threading import Event

from AppDirektorij import LoadJsonConfig
from Handshake import IdentificationHandshake
from KeyBinds import KeyBind, Ponavljanja


def obradi_poruku(poruka: bytes, konfiguracija: dict, prethodno: dict[bytes, bytes],
                  prekinuto=lambda: False, greske=print, pritisak=None, ponavljanja=None) -> None:
    strana, razmak, bitovi = poruka.rstrip(b"\r\n").partition(b" ")
    if strana not in (b"A", b"B") or not razmak or len(bitovi) != 8:
        return
    if any(bit not in b"01" for bit in bitovi):
        return

    stari_bitovi = prethodno.get(strana, b"00000000")
    prethodno[strana] = bitovi
    for indeks, bit in enumerate(bitovi):
        if bit == stari_bitovi[indeks]:
            continue
        oznaka = f"{strana.decode('ascii')}{indeks}"
        if bit == ord("1"):
            if pritisak is not None:
                pritisak(oznaka)
            try:
                if ponavljanja is None:
                    KeyBind(oznaka, konfiguracija, prekinuto)
                else:
                    ponavljanja.pritisni(oznaka, konfiguracija, prekinuto, greske)
            except (ValueError, OSError) as greska:
                greske(f"{oznaka}: {greska}")
        elif ponavljanja is not None:
            ponavljanja.otpusti(oznaka)


def prati_uredaj(dohvati_konfiguraciju, prekid: Event, status, greske=print, ponovno=None):
    ponovno = ponovno or Event()
    def zaustavi_vezu():
        return prekid.is_set() or ponovno.is_set()

    while not prekid.is_set():
        ponovno.clear()
        try:
            veza = IdentificationHandshake(zaustavi_vezu)
            if veza is not None:
                with veza, closing(Ponavljanja()) as ponavljanja:
                    prethodno = {}
                    def prikazi_pritisak(oznaka):
                        broj = int(oznaka[1:]) + (1 if oznaka[0] == "A" else 9)
                        status(f"Povezan · {veza.port} · Zadnja tipka: {broj}")

                    status(f"Povezan · {veza.port}")
                    while not zaustavi_vezu():
                        poruka = veza.readline()
                        if poruka and not zaustavi_vezu():
                            obradi_poruku(poruka, dohvati_konfiguraciju(), prethodno, zaustavi_vezu, greske,
                                          prikazi_pritisak, ponavljanja)
        except OSError as greska:
            greske(str(greska))
        status("Čekam uređaj")
        if not prekid.is_set():
            ponovno.wait(2)


def main() -> int:
    if getattr(sys, "frozen", False):
        import ctypes
        from ctypes import wintypes
        os_ver = sys.getwindowsversion()
        proces, sustav = wintypes.USHORT(), wintypes.USHORT()
        kernel = ctypes.windll.kernel32
        kompatibilno = (os_ver.major == 10 and os_ver.build >= 22000 and os_ver.product_type == 1
                        and kernel.IsWow64Process2(wintypes.HANDLE(-1), ctypes.byref(proces), ctypes.byref(sustav))
                        and sustav.value == 0x8664)
        if not kompatibilno:
            ctypes.windll.user32.MessageBoxW(None, "MacroPad zahtijeva Windows 11 x64.", "MacroPad", 16)
            return 1
    parser = argparse.ArgumentParser(description="MacroPad")
    parser.add_argument("--bez-sucelja", action="store_true", help="Pokreni u terminalu.")
    parser.add_argument("--startup", action="store_true", help="Pokreni u području obavijesti.")
    opcije = parser.parse_args()
    if not opcije.bez_sucelja:
        from Uredjivac import pokreni
        return pokreni(prati_uredaj, opcije.startup)

    try:
        konfiguracija = LoadJsonConfig()
        if not isinstance(konfiguracija, dict):
            raise ValueError("Očekivan je JSON objekt s oznakama tipki.")
    except (OSError, ValueError) as greska:
        print(f"Ne mogu učitati Config.json: {greska}")
        return 1

    print("Tražim MacroPad. Za izlaz pritisni Ctrl+C.")
    try:
        prati_uredaj(lambda: konfiguracija, Event(), print)
    except KeyboardInterrupt:
        return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
