
from AppDirektorij import LoadJsonConfig
from pynput.keyboard import Key, Controller
import pynput.keyboard
import time

"""	from pynput.keyboard import Key, Controller

	keyboard = Controller()

	keyboard.press(Key.ctrl)
	keyboard.press("v")

	keyboard.release("v")
	keyboard.release(Key.ctrl)

"""

keyboard = Controller()
KeyBinds = LoadJsonConfig() #Spremam Json u Rame
def KeyBind(index: int)-> None: # Trenutno mi sluzi samo za testiranje
	vrijednost = (KeyBinds[f"A{index}"])
	Action = vrijednost["action"]
	ACTIONS[Action](vrijednost)


def HotkeyAction(config :dict)-> None:
	"""
	Unutra je json po aktivnom<pritisnutim> indexom sa parametrima primjera:
	:param json:
	"config": {
			"action": "hotkey",
			"keys": ["ctrl", "c"],
			"repeat": {
				"mode": "once",
				"count": 1
			}
		},

	:return:
	"""

	Mode = config["repeat"].get("mode")
	Count = config["repeat"].get("count")
	KeysLen = len(config["keys"])
	Keys = config["keys"]
	SavedKeys = []
	print("Pauza")
	for value in Keys:
		SavedKeys.append(SPECIAL_KEYS.get(value, value))
	if str(Mode) == "once":
		for value in SavedKeys:
			keyboard.press(value)

		for value in reversed(SavedKeys):
			keyboard.release(value)
	else:
		Triger = 0
		while Triger < int(Count):
			for value in SavedKeys:
				keyboard.press(value)

			for value in reversed(SavedKeys):
				keyboard.release(value)
			Triger += 1



def Sleep():
	time.sleep(2)

def ProgramAction(config: dict) -> None:
	pass
def ScriptAction(config: dict) -> None:
	pass



SPECIAL_KEYS = {
    # Rjecnik specijalnih tipki koji daje pynput kod citanja<Key> i Pisanje<Value>
	#Budem ga spremio sa svakom tipkom koja je true u zaseban array i onda izvrsio petljom
    # CTRL
    "ctrl": Key.ctrl,
    "ctrl_l": Key.ctrl_l,
    "ctrl_r": Key.ctrl_r,

    # SHIFT
    "shift": Key.shift,
    "shift_l": Key.shift_l,
    "shift_r": Key.shift_r,

    # ALT
    "alt": Key.alt,
    "alt_l": Key.alt_l,
    "alt_r": Key.alt_r,
    "alt_gr": Key.alt_gr,

    # WINDOWS / CMD
    "cmd": Key.cmd,
    "cmd_l": Key.cmd_l,
    "cmd_r": Key.cmd_r,

    # Osnovne posebne tipke
    "enter": Key.enter,
    "esc": Key.esc,
    "tab": Key.tab,
    "space": Key.space,
    "backspace": Key.backspace,
    "delete": Key.delete,
    "insert": Key.insert,

    # Strelice
    "up": Key.up,
    "down": Key.down,
    "left": Key.left,
    "right": Key.right,

    # Navigacija
    "home": Key.home,
    "end": Key.end,
    "page_up": Key.page_up,
    "page_down": Key.page_down,

    # Lock tipke
    "caps_lock": Key.caps_lock,
    "num_lock": Key.num_lock,
    "scroll_lock": Key.scroll_lock,

    # Ostalo
    "pause": Key.pause,
    "print_screen": Key.print_screen,
    "menu": Key.menu,

    # Function keys
    "f1": Key.f1,
    "f2": Key.f2,
    "f3": Key.f3,
    "f4": Key.f4,
    "f5": Key.f5,
    "f6": Key.f6,
    "f7": Key.f7,
    "f8": Key.f8,
    "f9": Key.f9,
    "f10": Key.f10,
    "f11": Key.f11,
    "f12": Key.f12,
    "f13": Key.f13,
    "f14": Key.f14,
    "f15": Key.f15,
    "f16": Key.f16,
    "f17": Key.f17,
    "f18": Key.f18,
    "f19": Key.f19,
    "f20": Key.f20,

    # Media
    "media_play_pause": Key.media_play_pause,
    "media_next": Key.media_next,
    "media_previous": Key.media_previous,
    "media_volume_up": Key.media_volume_up,
    "media_volume_down": Key.media_volume_down,
    "media_volume_mute": Key.media_volume_mute,
}


ACTIONS = {
    "hotkey": HotkeyAction,
    "program": ProgramAction,
    "script": ScriptAction
}