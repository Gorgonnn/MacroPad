# MacroPad 1.2.0 za Windows 11 x64

`release/MacroPad_Setup.exe` instalira aplikaciju za trenutačnog korisnika. `release/MacroPad.exe` je ista aplikacija u samostalnoj datoteci. Oba paketa koriste isporučenu ikonu. Za pokretanje nisu potrebni zasebni Python, Qt ili IDE. Izdanja nisu potpisana izdavačkim certifikatom.

## Ponovna izrada

Na Windowsu 11 x64 instaliraj **64-bitni Python 3.12** i **Inno Setup 6.7.4**. Iz PowerShella u korijenu projekta pokreni:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install PyInstaller==6.22.3
.\.venv\Scripts\python.exe -B -m unittest -v test_distribucija
.\build-windows.ps1 -ISCC 'C:\Program Files (x86)\Inno Setup 6\ISCC.exe'
```

Prilagodi putanju do `ISCC.exe` svojoj instalaciji. Ako je kompajler u PATH-u, dovoljan je `.\build-windows.ps1`. Opcija `-AppOnly` izrađuje samo aplikaciju. [Službeni Inno Setup](https://jrsoftware.org/inno-setup/downloads)

## Pokretanje, nadogradnja i izlaz

- Start otvara uređivač. Prečac `MacroPad.lnk` u korisničkom `shell:startup` pokreće isti EXE s argumentom `--startup`. U tom načinu uređivač ostaje skriven, a tray i nadzor serijskog uređaja pokreću se odmah. Windows može smjestiti ikonu među skrivene ikone.
- Klik na ikonu otvara uređivač. Desni klik nudi otvaranje, ponovno povezivanje i izlaz. X skriva prozor i čuva trenutačne izmjene u obrascu. Izlaz nudi provjeru nespremljenih promjena.
- Brava po korisniku i lokalni Qt kanal omogućuju da ponovno pokretanje iz izbornika Start otvori već aktivnu instancu. Ponovno povezivanje koristi postojeću serijsku petlju. Pri prekidu veze gase se njezina ponavljanja i zatvara port. Pri izlazu aplikacija čeka završetak radne niti.
- Inno koristi isti AppId kao prethodna projektna distribucija. Imena prečaca su stalna. Standardni uninstaller uklanja instalirane datoteke i oba prečaca. Korisnički `%USERPROFILE%\MacroPad\Config.json`, `COM.txt` i dijeljeni USB driver izvan su njegova popisa datoteka.

## CP2102 i licenca

Pregledana je datoteka `SLAB_License_Agreement_VCP_Windows.txt` iz lokalnog Universal paketa **11.5.0.417**. Odjeljci 3(e) i 4(g) redistribuciju vežu uz izmjene INF/XML datoteka i uvjete za primatelja. Paket se zato ne ugrađuje u ova izdanja. [Službeni Silicon Labs CP210x Universal Windows Driver](https://www.silabs.com/software-and-tools/usb-to-uart-bridge-vcp-drivers)

Instalater provjerava CP2102 PnP identitet `USB\VID_10C4&PID_EA60`, stanje prisutnog uređaja te pakete klase Ports u Driver Storeu. Uspoređuje izdavača, originalni INF, hardverski ID i podršku za AMD64. Prihvaća i prikladan postojeći `slabvcp.inf`.

Ako odgovarajući driver nedostaje, instalater ga pokušava preuzeti izravno od proizvođača. Ako preuzimanje ne uspije, možeš otvoriti službenu stranicu i odabrati preuzeti ZIP. Provjeravaju se INF i potpis kataloga. Nakon prihvaćanja priložene licence samo Windowsov `pnputil /add-driver … /install` traži administratorske ovlasti. Windows pritom provjerava paket. Za tihu instalaciju driver treba prethodno postaviti. Ako Windows zatraži restart, instalater ga prijavljuje i preskače ponudu pokretanja aplikacije.

## Datoteke izdanja

| Datoteka | Uloga |
|---|---|
| `main.py` | Argument za Startup, provjera platforme zapakiranog EXE-a i prekid serijske petlje radi ponovnog povezivanja. |
| `Uredjivac.py` | Tray, izbornik, prikaz uređivača, upravljanje jednom instancom i gašenje. |
| `MacroPad.ico` | Devet veličina ikone izrađenih iz priloženog PNG-a. |
| `MacroPad.iss` | Instalacija, prečaci, nadogradnja, provjera drivera i deinstalacija. |
| `cp210x.ps1` | Detekcija i uvjetna instalacija službenog drivera. |
| `build-windows.ps1`, `windows-version.txt` | Izrada oba EXE-a i Windows podaci o verziji. |
| `test_distribucija.py` | Test tray izbornika, završetka radne niti i simuliranog reconnecta. |
| `BUILD.md` | Postupak izrade i provjere izdanja. |
| `release/MacroPad.exe`, `release/MacroPad_Setup.exe` | Samostalna aplikacija i završni instalater. |

## Provjere na ciljnom računalu

Na razvojnom Windowsu 11 x64 provjereni su samostalno pokretanje bez Pythona u PATH-u, skriveni Startup način, ručno otvaranje iste instance, tray izbornik, X, izlaz, završetak radne niti i simulirani USB reconnect. Detekcija je prepoznala već pohranjeni Silicon Labs x64 driver. Posebno je potvrđen valjan WHQL potpis kataloga iz lokalnog Universal ZIP-a.

Instalacijski test koristio je izdvojeni AppId, testna imena prečaca i privremeni profil. Simulirana nadogradnja s verzije 1.1.0, ponovljena instalacija 1.2.0, putanje i argumenti obaju prečaca, verzija i sadržaj instaliranog EXE-a te deinstalacija prošli su provjeru. Nakon deinstalacije prečaci i testni registracijski zapis bili su uklonjeni, a sadržaj oba korisnička dokumenta očuvan.

Na čistom Windowsu 11 x64 bez Pythona provjeri svježu instalaciju, oba slučaja prisutnosti drivera, UAC, eventualni restart i stvarnu odjavu/prijavu. Zasebno provjeri fizički CP2102 priključen prije i poslije instalacije, odspajanje i ponovno spajanje, svih 16 tipki, once/repeat/hold i CMD skriptu. Nadogradnju stvarnog v1.1.0 instalera provjeri s postojećom korisničkom konfiguracijom.
