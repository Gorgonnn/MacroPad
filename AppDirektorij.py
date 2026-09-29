from pathlib import Path
import json


		#-- Modul za kreiranje,manipulaciju aplikacijskih datoteka --#

def LoadJsonConfig()-> json: #Todo Tu sam stao!
	HomeDirektorij = HomeDirektorijKorisnika()
	JsonPutanja = HomeDirektorij  /"MacroPad"/"Config.json"
	with open(JsonPutanja , "r", encoding="utf'8") as f:
		config = json.load(f)
	return config
def CreateJsonConfig(Path_h: Path)-> None:
	"""
	# pokreče se samo ako nema cijelog direktorija
	Kreira Json Defaultni config za Tipke
	:return:
	"""
	Direktorij = Path_h / "Config.json"
	jsonDefaultValue = {
		"A0": {"action": "hotkey", "keys": ["ctrl", "c"]},
		"A1": {"action": "hotkey", "keys": ["ctrl", "v"]},
		"A2": {"action": "hotkey", "keys": ["ctrl", "z"]},
		"A3": {"action": "hotkey", "keys": ["ctrl", "c"]},
		"A4": {"action": "hotkey", "keys": ["ctrl", "c"]},
		"A5": {"action": "hotkey", "keys": ["ctrl", "c"]},
		"A6": {"action": "hotkey", "keys": ["ctrl", "c"]},
		"A7": {"action": "hotkey", "keys": ["ctrl", "c"]},

		"B0": {"action": "hotkey", "keys": []},
		"B1": {"action": "hotkey", "keys": []},
		"B2": {"action": "hotkey", "keys": []},
		"B3": {"action": "hotkey", "keys": []},
		"B4": {"action": "hotkey", "keys": []},
		"B5": {"action": "hotkey", "keys": []},
		"B6": {"action": "hotkey", "keys": []},
		"B7": {"action": "hotkey", "keys": []}
	}
	with open(Direktorij, "w", encoding ="utf-8") as f:
		json.dump(jsonDefaultValue, f, indent=4)


def CreateCOMTxtDocument(Pat_h: Path) -> None:
	"""
	#1- Samo kreira COM.txt dokument
	:param Pat_h:
	:return None:
	"""
	with open(Pat_h / "COM.txt","w") as f:
		f.close()

def PisanjeCOM(com: str) -> None:
	"""
	#1- Pisem zadnji valjani COM u COM.txt dokument
	:param com:
	:return None:
	"""
	putanja = ProvjeraDirektorija()
	with open(putanja /"COM.txt","w") as f:
		f.write(com)

def CitanjeCOm() -> str:
	#- Citanje iz COM.txt
	putanja = ProvjeraDirektorija()
	with open(putanja /"COM.txt","r") as f:
		return f.readline()
def HomeDirektorijKorisnika() -> Path:
	direktorijKorisnika = Path.home()
	return direktorijKorisnika

def ProvjeraDirektorija() -> Path:		#-> Pocetna funkcija u Modulu
	#Todo: ako se obrise samo .txt ne stvara novi, baca gresku; jedino ako je obrisan cijeli dir onda stvara novo sve!!! #!

	"""
	#1- Provjerava istinitost postojeceg direktorija
	#2- Sukladno kreira direktorij i COM.txt
	:return istinitost: 
	"""
	putanja = Path(str(HomeDirektorijKorisnika()) + r"\MacroPad")
	TxtDocument = Path(str(HomeDirektorijKorisnika()) + r"\MacroPad" + r"COM.txt")
	if (putanja.is_dir()):
		CreateJsonConfig(putanja) #Todo obrisi me
		return putanja


	else:
		KreiranjeDirektorija()
		CreateCOMTxtDocument(putanja)
		CreateJsonConfig(putanja)
		return putanja


def KreiranjeDirektorija():
	#- Kreira direktorij
	homeDirektorij = Path.home()
	aplikacijskiDirektorij = Path(homeDirektorij, "MacroPad")
	aplikacijskiDirektorij.mkdir(parents=True, exist_ok=True)
