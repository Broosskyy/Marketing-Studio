extends VBoxContainer
# Privacy and licences. The full policy and the contact come from the project settings app_info/privacy_url and
# app_info/contact (tools/set_app_info.py); while they are empty nothing is shown in their place.
const Look = preload("res://ui/look.gd")
const FONTS := {"Lilita One":"res://ui/fonts/OFL-LilitaOne.txt","Nunito":"res://ui/fonts/OFL-Nunito.txt"}
const OTHERS := "+"
var picker := OptionButton.new()
var licence: Label

static func info(key: String) -> String:
	return String(ProjectSettings.get_setting("app_info/"+key,"")).strip_edges()

# What this very build does with data. Must match docs/store/DATENSCHUTZ.md.
static func privacy(german: bool, web: bool) -> Array[String]:
	var parts: Array[String] = ["Das Spiel sammelt keine Daten über dich. Es gibt keine Konten, keine Werbung, keine Käufe und kein Tracking." if german else "The game collects no data about you. There are no accounts, no ads, no purchases and no tracking."]
	if web: parts.append("Dein Fortschritt liegt nur in diesem Browser. Beim Laden der Seite sieht der Anbieter der Webseite deine IP-Adresse, wie bei jeder Webseite." if german else "Your progress is stored only in this browser. When the page loads, the host of the website sees your IP address, as with every website.")
	else: parts.append("Dein Fortschritt liegt auf deinem Gerät. Ist die Android-Sicherung eingeschaltet, gehört er auch zu deiner eigenen Sicherung in deinem Google-Konto. Wir können sie nicht einsehen." if german else "Your progress is stored on your device. If Android backup is switched on, it is also part of your own backup in your Google account. We cannot see it.")
	return parts

func setup(view) -> void:
	add_theme_constant_override("separation",10)
	var scroll := ScrollContainer.new()
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.custom_minimum_size.y = clampf(view.size.y-250.0,200.0,560.0)
	add_child(scroll)
	var list := VBoxContainer.new()
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	list.add_theme_constant_override("separation",10)
	scroll.add_child(list)
	for part in privacy(view.german,OS.has_feature("web")): list.add_child(_text(part))
	if info("contact")!="": list.add_child(_text(view.say("Questions about privacy: ","Fragen zum Datenschutz: ")+info("contact")))
	if info("privacy_url").begins_with("https://"):
		var open := Button.new()
		open.text = view.say("OPEN THE FULL PRIVACY POLICY","GANZE DATENSCHUTZERKLÄRUNG ÖFFNEN")
		open.custom_minimum_size.y = 54
		Look.action(open,Color("#34506e"))
		open.pressed.connect(func() -> void: OS.shell_open(info("privacy_url")))
		list.add_child(open)
	list.add_child(_text(view.say("Made with Godot Engine. The licence texts are in English.","Gemacht mit der Godot Engine. Die Lizenztexte sind auf Englisch.")))
	picker.custom_minimum_size.y = 54
	picker.fit_to_longest_item = false
	Look.action(picker,Color("#34506e"))
	picker.add_item("Godot Engine")
	picker.set_item_metadata(0,"")
	for font in FONTS:
		picker.add_item(font)
		picker.set_item_metadata(picker.item_count-1,font)
	picker.add_item(view.say("Components inside Godot","Bausteine in Godot"))
	picker.set_item_metadata(picker.item_count-1,OTHERS)
	for title in Engine.get_license_info():
		picker.add_item(String(title))
		picker.set_item_metadata(picker.item_count-1,"text:"+String(title))
	picker.item_selected.connect(show_licence)
	list.add_child(picker)
	licence = _text("")
	licence.add_theme_font_size_override("font_size",15)
	list.add_child(licence)
	show_licence(0)

func _text(text: String) -> Label:
	var label := Label.new()
	label.text = text
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	label.add_theme_font_size_override("font_size",18)
	return label

func show_licence(index: int) -> void:
	var what := String(picker.get_item_metadata(index))
	if what=="": licence.text = Engine.get_license_text()
	elif FONTS.has(what): licence.text = FileAccess.get_file_as_string(FONTS[what])
	elif what==OTHERS:
		var lines: Array[String] = []
		for part in Engine.get_copyright_info():
			lines.append(String(part.name))
			for piece in part.parts:
				for owner_name in piece.copyright: lines.append("  © "+String(owner_name))
				lines.append("  "+String(piece.license))
		licence.text = "\n".join(lines)
	else: licence.text = String(Engine.get_license_info()[what.substr(5)])
