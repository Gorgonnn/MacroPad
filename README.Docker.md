# MacroPad

## Pokretanje na Windowsu

U PowerShellu iz mape projekta pokreni:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

U prozoru odaberi jednu od 16 tipki, primjerice B7. U polje **Tipke** upiši `ctrl_l c`, odaberi **Jednom** ili **Ponovi**, upiši broj ponavljanja i klikni **Spremi prečac**. Za slobodnu tipku spremi prazno polje. Izmjene vrijede odmah i možeš ih spremiti i dok je uređaj odspojen.

Prečaci su u `%USERPROFILE%\MacroPad\Config.json`. Aplikacija u pozadini traži uređaj koji odgovara s `MacroPad_v1` i nakon prekida veze ponavlja pretragu. Poruka `A 10000000` označava pritisnutu A0, a `B 00000001` pritisnutu B7. Prečac se pokreće pri prijelazu tipke s 0 na 1. Dok uređaj šalje 1 za istu tipku, držanje izvršava samo početno zadani broj ponavljanja. Za sljedeći pritisak uređaj mora javiti otpuštanje te tipke (0). Za rad samo u terminalu dodaj `--bez-sucelja`. Docker koristi taj način rada.

## Docker na Linuxu s X11

Za pristup serijskom uređaju i tipkovnici grafičke sesije pokreni Compose iz terminala te sesije. Prilagodi putanju do USB uređaja svojem računalu.

```sh
export MACROPAD_DEVICE=/dev/ttyUSB0
export MACROPAD_UID="$(id -u)"
export MACROPAD_DEVICE_GID="$(stat -c %g "$MACROPAD_DEVICE")"
export MACROPAD_XAUTHORITY="${XAUTHORITY:-$HOME/.Xauthority}"
docker compose up --build
```

Uređaj mora biti spojen pri pokretanju spremnika. Datoteka Xauthority mora biti čitljiva korisniku grafičke sesije. Konfiguracija se čuva u Docker volumenu `macropad-home`.
