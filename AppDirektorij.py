from pathlib import Path
import json
from tempfile import NamedTemporaryFile


		#-- Modul za kreiranje,manipulaciju aplikacijskih datoteka --#

def LoadJsonConfig() -> dict:
	putanja = ProvjeraDirektorija() / "Config.json"
	with putanja.open("r", encoding="utf-8") as f:
		return json.load(f)


def SpremiKonfiguraciju(konfiguracija: dict) -> None:
	putanja = ProvjeraDirektorija() / "Config.json"
	privremena = None
	try:
		with NamedTemporaryFile("w", dir=putanja.parent, encoding="utf-8", delete=False) as datoteka:
			privremena = Path(datoteka.name)
			json.dump(konfiguracija, datoteka, ensure_ascii=False, indent=4)
			datoteka.write("\n")
		privremena.replace(putanja)
	finally:
		if privremena is not None:
			privremena.unlink(missing_ok=True)

def CreateJsonConfig(Path_h: Path)-> None:
	"""
	# Pokreće se kada nedostaje Config.json.
	Kreira Json Defaultni config za Tipke
	:return:
	"""
	Direktorij = Path_h / "Config.json"
	jsonDefaultValue = {
		"A0": {
			"action": "hotkey",
			"keys": ["ctrl_l", "c"],
			"repeat": {
				"mode": "once",
				"count": 1
			}
		},

		"A1": {
			"action": "hotkey",
			"keys": ["ctrl_l", "v"],
			"repeat": {
				"mode": "once",
				"count": 1
			}
		},

		"A2": {
			"action": "hotkey",
			"keys": ["ctrl_l", "z"],
			"repeat": {
				"mode": "once",
				"count": 3
			}
		},

		"A3": {
			"action": "program",
			"keys": ["ctrl_l", "z"],
			"repeat": {
				"mode": "once",
				"count": 1
			}
		},

		"A4": {
			"action": "script",
			"keys": ["ctrl_l", "z"],
			"repeat": {
				"mode": "once",
				"count": 1
			}
		},

		"A5": {
			"action": "hotkey",
			"keys": ["ctrl_l", "v"],
			"repeat": {
				"mode": "once",
				"count": 1
			}
		},

		"A6": {
			"action": "hotkey",
			"keys": ["ctrl_l", "z"],
			"repeat": {
				"mode": "once",
				"count": 1
			}
		},

		"A7": {
			"action": "hotkey",
			"keys": ["ctrl_l", "z"],
			"repeat": {
				"mode": "once",
				"count": 1
			}
		},

		"B0": {
			"action": "hotkey",
			"keys": [],
			"repeat": {
				"mode": "once",
				"count": 1
			}
		},

		"B1": {
			"action": "hotkey",
			"keys": [],
			"repeat": {
				"mode": "once",
				"count": 1
			}
		},

		"B2": {
			"action": "hotkey",
			"keys": [],
			"repeat": {
				"mode": "once",
				"count": 1
			}
		},

		"B3": {
			"action": "hotkey",
			"keys": [],
			"repeat": {
				"mode": "once",
				"count": 1
			}
		},

		"B4": {
			"action": "hotkey",
			"keys": [],
			"repeat": {
				"mode": "once",
				"count": 1
			}
		},

		"B5": {
			"action": "hotkey",
			"keys": [],
			"repeat": {
				"mode": "once",
				"count": 1
			}
		},

		"B6": {
			"action": "hotkey",
			"keys": [],
			"repeat": {
				"mode": "once",
				"count": 1
			}
		},

		"B7": {
			"action": "hotkey",
			"keys": [],
			"repeat": {
				"mode": "once",
				"count": 1
			}
		}
	}
	with open(Direktorij, "w", encoding ="utf-8") as f:
		json.dump(jsonDefaultValue, f, indent=4)


def CreateCOMTxtDocument(Pat_h: Path) -> None:
	"""
	#1- Samo kreira COM.txt dokument
	:param Pat_h:
	:return None:
	"""
	(Pat_h / "COM.txt").touch(exist_ok=True)

def PisanjeCOM(com: str) -> None:
	"""
	#1- Pisem zadnji valjani COM u COM.txt dokument
	:param com:
	:return None:
	"""
	putanja = ProvjeraDirektorija()
	(putanja / "COM.txt").write_text(com, encoding="utf-8")

def CitanjeCOm() -> str:
	#- Citanje iz COM.txt
	putanja = ProvjeraDirektorija()
	with (putanja / "COM.txt").open("r", encoding="utf-8") as f:
		return f.readline().strip()
def HomeDirektorijKorisnika() -> Path:
	direktorijKorisnika = Path.home()
	return direktorijKorisnika

def ProvjeraDirektorija() -> Path:
	"""Pripremi mapu MacroPad i stvori datoteke koje nedostaju."""
	putanja = HomeDirektorijKorisnika() / "MacroPad"
	putanja.mkdir(parents=True, exist_ok=True)

	if not (putanja / "Config.json").exists():
		CreateJsonConfig(putanja)

	if not (putanja / "COM.txt").exists():
		CreateCOMTxtDocument(putanja)

	return putanja


def KreiranjeDirektorija():
	#- Kreira direktorij
	homeDirektorij = Path.home()
	aplikacijskiDirektorij = Path(homeDirektorij, "MacroPad")
	aplikacijskiDirektorij.mkdir(parents=True, exist_ok=True)
