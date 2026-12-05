import argparse
from threading import Event

from AppDirektorij import LoadJsonConfig
from Handshake import IdentificationHandshake
from KeyBinds import KeyBind


def obradi_poruku(poruka: bytes, konfiguracija: dict, prethodno: dict[bytes, bytes],
                  prekinuto=lambda: False, greske=print, pritisak=None) -> None:
    strana, razmak, bitovi = poruka.rstrip(b"\r\n").partition(b" ")
    if strana not in (b"A", b"B") or not razmak or len(bitovi) != 8:
        return
    if any(bit not in b"01" for bit in bitovi):
        return

    stari_bitovi = prethodno.get(strana, b"00000000")
    prethodno[strana] = bitovi
    for indeks, bit in enumerate(bitovi):
        if bit == ord("1") and stari_bitovi[indeks] == ord("0"):
            oznaka = f"{strana.decode('ascii')}{indeks}"
            if pritisak is not None:
                pritisak(oznaka)
            try:
                KeyBind(oznaka, konfiguracija, prekinuto)
            except (ValueError, OSError) as greska:
                greske(f"{oznaka}: {greska}")


def prati_uredaj(dohvati_konfiguraciju, prekid: Event, status, greske=print):
    while not prekid.is_set():
        try:
            veza = IdentificationHandshake(prekid.is_set)
            if veza is not None:
                with veza:
                    prethodno = {}
                    def prikazi_pritisak(oznaka):
                        status(f"Povezan · {veza.port} · Zadnja tipka: {oznaka}")

                    status(f"Povezan · {veza.port}")
                    while not prekid.is_set():
                        poruka = veza.readline()
                        if poruka and not prekid.is_set():
                            obradi_poruku(poruka, dohvati_konfiguraciju(), prethodno, prekid.is_set, greske,
                                          prikazi_pritisak)
        except OSError as greska:
            greske(str(greska))
        status("Čekam uređaj")
        prekid.wait(2)


def main() -> int:
    parser = argparse.ArgumentParser(description="MacroPad")
    parser.add_argument("--bez-sucelja", action="store_true", help="Pokreni u terminalu.")
    opcije = parser.parse_args()
    if not opcije.bez_sucelja:
        from Uredjivac import pokreni
        return pokreni(prati_uredaj)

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
