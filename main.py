import Handshake
import AppDirektorij


## -------------------- Pocetak ------------------------------
userDirektorij = AppDirektorij.ProvjeraDirektorija()
Handshake_validation = Handshake.IdentificationHandshake()
ser = Handshake_validation






StranaA = {
	"0" : "funkcija2",
	"1" : "funkcija2",
	"2" : "funkcija2",
	"3" : "funkcija3",
	"4" : "funkcija4",
	"5" : "funkcija5",
	"6" : "funkcija6",
	"7" : "funkcija7",
	"8" : "funkcija8",
	"9" : "funkcija9"
}
						# Koristim 2 rjecnika koji su pozivi na funkcije
						# Razlog je taj sto ne zelim imati nepotrebu perlju
StranaB = {
	"0" : "funkcija2",
	"1" : "funkcija2",
	"2" : "funkcija2",
	"3" : "funkcija3",
	"4" : "funkcija4",
	"5" : "funkcija5",
	"6" : "funkcija6",
	"7" : "funkcija7",
	"8" : "funkcija8",
	"9" : "funkcija9"
}

while True:
	line = ser.readline().decode("utf-8").strip()
									# Primjer ispisa str:|A 00000000|



	for index,value in enumerate(line):

		if line.startswith("A "):
			if value == "1":
				print(StranaA[str(index)])

		elif line.startswith("B "):
			if value == "1":
				print(StranaB[str(index)])
		else:
			continue






## -------------------- Pocetak ------------------------------




