import serial
from serial.serialutil import SerialException
from serial.tools import list_ports
from AppDirektorij import PisanjeCOM
from AppDirektorij import CitanjeCOm

def LastUsedCOM() -> str | None:
	LastCom = CitanjeCOm()
	if LastCom is None or LastCom == "":
		return None
	else:
		return LastCom


def SerialSendReceive(com: str) -> serial.Serial | None:
	"""
	#1- Funkcija koja sluzi za provjeru COM veze sa uredajem
	#2- Dodjeljen je ser = None, ako baci Exception ser nije dobio nikakvu vrijednost
	:param com: str: Serijski Port
	:return Serial object | None:
	:
	"""
	ser = None
	try:
		ser = serial.Serial(
			port=com,
			baudrate=115200,
			timeout=1,
			write_timeout=1
		)
		ser.write(b"Tko si ti\n")
		Response = ser.readline().decode("utf-8").strip()
		if Response == "MacroPad_v1":
			print("Ovdje je proslo ali citam i dalje od tamo")
			print(com)
			return ser
		else:
			ser.close()
			return None
	except (SerialException, UnicodeDecodeError) as e:
		print(e)
		if ser is not None and ser.is_open:
			ser.close()


		return None



def portList() -> tuple[list[str], int]: #2
	listaPortova: list[str]  = []
	ports = list_ports.comports()
	brojPortova = len(ports)
	for portovi in ports:
		listaPortova.append(portovi.device)
	return listaPortova, brojPortova



def IdentificationHandshake() -> tuple[str,bool] | None | serial.Serial:
	portDevices,portNumber,  = portList()
	#Todo: Ovdje je greska, moras i pisati zadnjiCom ako valja, sada moram na POSAO! aj bok
	Zadnjicom = LastUsedCOM()
	ValidnostCOMA = SerialSendReceive(Zadnjicom)
	if ValidnostCOMA is not None:
		IspravnaVeza = SerialSendReceive(Zadnjicom)
		print("IspravnaVeza")
		PisanjeCOM("da")
		return IspravnaVeza
	else:
		for portovi in portDevices:
			IspravnaVeza = SerialSendReceive(portovi)
			print("Literacija")
			if IspravnaVeza is not None:
				return IspravnaVeza
			else:
				continue







