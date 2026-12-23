extends VBoxContainer
# Settings page "take your save along": copy this save as a code, or load a code from another device.
# Nothing is replaced before the player has seen both saves and pressed the button; the replaced save
# stays on the device and can be brought back here.
const Code = preload("res://core/save_code.gd")
const Clip = preload("res://core/clipboard.gd")
const Art = preload("res://ui/arcade_art.gd")
const Hero = preload("res://core/hero_progress.gd")
const BLUE := Color("#3d9bff")
const NEUTRAL := Color("#34506e")

var game
var copy_button: Button
var copy_note: Label
var field: LineEdit
var paste_button: Button
var found_label: Label
var load_button: Button
var undo_button: Button
var found: Dictionary = {}

func setup(owner_game) -> void:
	game = owner_game
	add_theme_constant_override("separation",12)
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_head(say("1. ON THIS DEVICE","1. AUF DIESEM GERÄT"))
	copy_button = game._button(say("COPY SAVE CODE","SPIELSTAND-CODE KOPIEREN"),_copy)
	Art.action(copy_button,BLUE)
	add_child(copy_button)
	copy_note = game._label("",18)
	add_child(copy_note)
	_head(say("2. ON THE OTHER DEVICE","2. AUF DEM ANDEREN GERÄT"))
	field = LineEdit.new()
	field.placeholder_text = say("Paste the code here","Code hier einfügen")
	field.custom_minimum_size.y = 60
	field.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	field.add_theme_font_size_override("font_size",19)
	for look in ["normal","focus"]:
		var frame: StyleBoxFlat = Art.panel(Color("#0d1626"),BLUE if look=="focus" else Color("#7799b5"),12,2)
		frame.content_margin_left = 14
		frame.content_margin_right = 14
		field.add_theme_stylebox_override(look,frame)
	field.text_changed.connect(_read)
	add_child(field)
	paste_button = game._button(say("PASTE","EINFÜGEN"),_paste)
	Art.action(paste_button,NEUTRAL)
	add_child(paste_button)
	found_label = game._label("",20)
	add_child(found_label)
	load_button = game._button(say("REPLACE AND LOAD","ERSETZEN UND LADEN"),_load)
	Art.action(load_button,BLUE)
	add_child(load_button)
	undo_button = game._button(say("BRING BACK THE SAVE FROM BEFORE","VORIGEN SPIELSTAND ZURÜCKHOLEN"),_undo)
	Art.action(undo_button,NEUTRAL)
	add_child(undo_button)
	reset()

func say(en: String, de: String) -> String:
	return de if game.data.get("language","en")=="de" else en

func _head(text: String) -> void:
	var label: Label = game._label(text,22)
	label.add_theme_color_override("font_color",Color("#ffd98a"))
	add_child(label)

func reset() -> void:
	field.text = ""
	copy_note.text = say("Then send it to yourself in a message.","Schick ihn dir danach selbst als Nachricht.")
	_read("")

func summary(save: Dictionary) -> String:
	var level := Hero.level(save.hero)
	return say("hero level %d • wins: %d • coins: %s","Heldenstufe %d • Siege: %d • Münzen: %s") % [level,int(save.eater_wins),game._short_number(int(save.coins))]

func _copy() -> void:
	Clip.copy(Code.encode(game._cloud_save_data()),"destroy-everything-save.txt",_copied)

func _copied(result: int) -> void:
	match result:
		Clip.COPIED: copy_note.text = say("Copied. Send it to yourself in a message and copy it again on the other device.","Kopiert. Schick ihn dir selbst als Nachricht und kopiere ihn dort auf dem anderen Gerät.")
		Clip.SAVED_AS_FILE: copy_note.text = say("Your browser does not allow copying. The code is now a text file in your downloads.","Dein Browser erlaubt kein Kopieren. Der Code liegt jetzt als Textdatei in deinen Downloads.")
		_: copy_note.text = say("Copying did not work. Please try again.","Kopieren hat nicht geklappt. Bitte versuch es noch einmal.")

func _paste() -> void:
	Clip.paste(say("Paste your save code here","Füge hier deinen Spielstand-Code ein"),_pasted)

func _pasted(text: String) -> void:
	field.text = text
	_read(text)
	if text.strip_edges()=="":
		found_label.text = say("There is no code to paste yet. Copy it on the other device first.","Es gibt noch keinen Code zum Einfügen. Kopiere ihn zuerst auf dem anderen Gerät.")

func _read(text: String) -> void:
	found = {}
	load_button.hide()
	undo_button.visible = game.has_replaced_save()
	if text.strip_edges()=="":
		found_label.text = ""
		return
	var raw := Code.decode(text)
	if raw.is_empty():
		found_label.text = say("This is not a complete save code. Copy the whole message.","Das ist kein vollständiger Spielstand-Code. Kopiere die ganze Nachricht.")
		return
	if game.Store.is_newer(raw):
		found_label.text = say("This save comes from a newer version. Update the game here first.","Dieser Spielstand kommt aus einer neueren Version. Aktualisiere hier zuerst das Spiel.")
		return
	var save: Dictionary = game.checked_save(raw)
	if save.is_empty():
		found_label.text = say("This save cannot be read.","Dieser Spielstand ist nicht lesbar.")
		return
	found = raw
	undo_button.hide()
	found_label.text = say("In the code: ","Im Code: ")+summary(save)+"\n"+say("Here now: ","Hier jetzt: ")+summary(game.data)
	load_button.show()

func _load() -> void:
	if found.is_empty():
		return
	if not game.replace_save(found):
		found_label.text = say("Loading failed. Nothing was changed.","Laden fehlgeschlagen. Es wurde nichts geändert.")

func _undo() -> void:
	if not game.restore_replaced_save():
		found_label.text = say("The save from before cannot be read. Nothing was changed.","Der vorige Spielstand ist nicht lesbar. Es wurde nichts geändert.")
