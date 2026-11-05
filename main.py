import Handshake
import AppDirektorij


## -------------------- Pocetak ------------------------------
userDirektorij = AppDirektorij.ProvjeraDirektorija()
Handshake_validation = Handshake.IdentificationHandshake()
ser = Handshake_validation

#Tipke = KeyBinds.keyBind(AppDirektorij.LoadJsonConfig()) #Ovo je redudantno!



def funckica(index: int) -> None:
	import KeyBinds
	KeyBinds.KeyBind(index)


StranaA = {
	"0" : funckica,
	"1" : funckica,
	"2" : funckica,
	"3" : funckica,
	"4" : funckica,
	"5" : funckica,
	"6" : funckica,
	"7" : funckica,
	"8" : funckica,
	"9" : funckica
}
						# Koristim 2 rjecnika koji su pozivi na funkcije
						# Razlog je taj sto ne zelim imati nepotrebu perlju
StranaB = {
	"0" : funckica,
	"1" : funckica,
	"2" : funckica,
	"3" : funckica,
	"4" : funckica,
	"5" : funckica,
	"6" : funckica,
	"7" : funckica,
	"8" : funckica,
	"9" : funckica
}

while True:
	line = ser.readline().decode("utf-8").strip()
									# Primjer ispisa str:|A 00000000|



	for index,value in enumerate(line):

		if line.startswith("A "):
			if value == "1":
				StranaA[str(index)](index)

		elif line.startswith("B "):
			if value == "1":
				print(StranaB[str(index)])
		else:
			continue






## -------------------- Pocetak ------------------------------




