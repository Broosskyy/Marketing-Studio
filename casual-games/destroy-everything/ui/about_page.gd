extends VBoxContainer
# Settings page "privacy & licences". Google Play wants the privacy text inside the app as well, and the
# licences of the engine and the fonts want their text to travel with the game.
# The address of the full policy and the contact come from the project settings destroy_info/privacy_url and
# destroy_info/contact (docs/store/PLAY_CONSOLE.md); while they are empty nothing is shown in their place.
const Art = preload("res://ui/arcade_art.gd")
const FONTS := {"Lilita One":"res://ui/fonts/OFL-LilitaOne.txt","Nunito":"res://ui/fonts/OFL-Nunito.txt"}
const OTHERS := "+"

var game
var picker: OptionButton
var licence: Label

func setup(owner_game) -> void:
	game = owner_game
	add_theme_constant_override("separation",12)
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_head(say("PRIVACY","DATENSCHUTZ"))
	for part in privacy(game.BuildInfo.online_available(),OS.has_feature("web")):
		_text(part)
	var contact := info("contact")
	if contact!="":
		_text(say("Questions about privacy: ","Fragen zum Datenschutz: ")+contact)
	var address := policy_address(game.BuildInfo.online_url(),info("privacy_url"))
	if address!="":
		var open: Button = game._button(say("OPEN THE FULL PRIVACY POLICY","GANZE DATENSCHUTZERKLÄRUNG ÖFFNEN"),func() -> void: OS.shell_open(address))
		Art.action(open,Color("#34506e"))
		add_child(open)
	_head(say("LICENCES","LIZENZEN"))
	_text(say("Made with Godot Engine. The licence texts are in English.","Gemacht mit der Godot Engine. Die Lizenztexte sind auf Englisch."))
	picker = OptionButton.new()
	picker.custom_minimum_size.y = 60
	picker.add_theme_font_size_override("font_size",20)
	picker.auto_translate_mode = Node.AUTO_TRANSLATE_MODE_DISABLED
	picker.add_item("Godot Engine")
	picker.set_item_metadata(0,"")
	for font in FONTS:
		picker.add_item(font)
		picker.set_item_metadata(picker.item_count-1,font)
	picker.add_item(say("Components inside Godot","Bausteine in Godot"))
	picker.set_item_metadata(picker.item_count-1,OTHERS)
	for title in Engine.get_license_info():
		picker.add_item(String(title))
		picker.set_item_metadata(picker.item_count-1,"text:"+String(title))
	picker.item_selected.connect(_show_licence)
	add_child(picker)
	licence = _text("")
	licence.auto_translate_mode = Node.AUTO_TRANSLATE_MODE_DISABLED
	licence.set_meta("foreign",true)
	_show_licence(0)

func say(en: String, de: String) -> String:
	return de if game.data.get("language","en")=="de" else en

func _head(text: String) -> void:
	var label: Label = game._label(text,22)
	label.add_theme_color_override("font_color",Color("#ffd98a"))
	add_child(label)

func _text(text: String) -> Label:
	var label: Label = game._label(text,18)
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	add_child(label)
	return label

static func info(key: String) -> String:
	return String(ProjectSettings.get_setting("destroy_info/"+key,"")).strip_edges()

static func policy_address(server: String, address: String) -> String:
	if server.begins_with("https://"):
		return server+"/datenschutz"
	return address if address.begins_with("https://") else ""

# What this very build does with data. Must match docs/store/DATENSCHUTZ.md and DATENSCHUTZ_ONLINE.md.
func privacy(online: bool, web: bool) -> Array[String]:
	var parts: Array[String] = []
	if online:
		parts.append(say("Without an account everything stays on your device; at the start the game only asks our server for a new version. With an account the server stores only what the online game needs: name, save, friends, guild, matches and your messages to support.","Ohne Konto bleibt alles auf deinem Gerät; beim Start fragt das Spiel unseren Server nur nach einer neuen Version. Mit Konto speichert der Server nur, was das Online-Spiel braucht: Name, Spielstand, Freunde, Gilde, Matches und deine Nachrichten an den Support."))
		parts.append(say("You can delete your account at any time on the ONLINE page. No ads, no tracking.","Dein Konto kannst du jederzeit auf der Seite ONLINE löschen. Keine Werbung, kein Tracking."))
	else:
		parts.append(say("The game collects no data about you. There are no accounts, no ads and no tracking.","Das Spiel sammelt keine Daten über dich. Es gibt keine Konten, keine Werbung und kein Tracking."))
	if web:
		parts.append(say("Your progress is stored only in this browser. When the page loads, the host of the website sees your IP address, as with every website.","Dein Fortschritt liegt nur in diesem Browser. Beim Laden der Seite sieht der Anbieter der Webseite deine IP-Adresse, wie bei jeder Webseite."))
	else:
		parts.append(say("Your progress is stored on your device. If Android backup is switched on, it is also part of your own backup in your Google account. We cannot see it.","Dein Fortschritt liegt auf deinem Gerät. Ist die Android-Sicherung eingeschaltet, gehört er auch zu deiner eigenen Sicherung in deinem Google-Konto. Wir können sie nicht einsehen."))
	parts.append(say("Save codes and bug report info leave the device only if you send them to someone.","Spielstand-Codes und Infos für Fehlermeldungen verlassen das Gerät nur, wenn du sie selbst verschickst."))
	return parts

func _show_licence(index: int) -> void:
	var what := String(picker.get_item_metadata(index))
	if what=="":
		licence.text = _flow(Engine.get_license_text())
	elif FONTS.has(what):
		licence.text = _flow(FileAccess.get_file_as_string(FONTS[what]))
	elif what==OTHERS:
		var lines: PackedStringArray = []
		for component in Engine.get_copyright_info():
			lines.append(String(component.name))
			for part in component.parts:
				lines.append("  %s (%s)" % [", ".join(PackedStringArray(part.copyright)),part.license])
		licence.text = "\n".join(lines)
	else:
		licence.text = _flow(String(Engine.get_license_info().get(what.trim_prefix("text:"),"")))

# The texts are broken into short lines for a terminal; here the screen decides where a line ends.
static func _flow(text: String) -> String:
	return RegEx.create_from_string("(?<=[a-z,;\"])\\n(?=[A-Za-z\"(])").sub(text.replace("\r",""), " ",true)
