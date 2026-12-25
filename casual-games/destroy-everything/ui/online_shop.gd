extends RefCounted
# The shop page of the online view (ui/online_view.gd): what is running now, the pass, sets, single
# parts, and offers for coins and crystals. Every price comes from the server, for real money from
# Google. Something is only called cheaper if that is true at this moment.
const Cosmetics = preload("res://core/cosmetics.gd")
const Pass = preload("res://core/destroyer_pass.gd")
const Look = preload("res://ui/cosmetic_art.gd")
const Art = preload("res://ui/arcade_art.gd")
const AtlasSkin = preload("res://ui/world_eater_skin.gd")
const StyleStage = preload("res://ui/style_stage.gd")
const LINE := Color("#33445f")
const WARM := Color("#2d2616")
# Google's own price is the one that is charged, so it is the one on the button.
const GOOGLE_STATES := {
	"app":["ONLY IN THE ANDROID APP","NUR IN DER ANDROID-APP"],"pending":["PAYMENT PENDING","ZAHLUNG AUSSTEHEND"],
	"checking":["CHECKING PAYMENT…","ZAHLUNG WIRD GEPRÜFT …"],"unreachable":["GOOGLE PLAY NOT AVAILABLE","GOOGLE PLAY NICHT VERFÜGBAR"],
	"unknown":["NOT AVAILABLE RIGHT NOW","GERADE NICHT VERFÜGBAR"],"loading":["LOADING PRICE…","PREIS WIRD GELADEN …"]}

var v: Control                  # the online view
var singles_open := false
var tried := ""                 # offer whose live preview is open; "-" = closed on purpose
var wanted := ""                # offer to scroll to, set by the menu or the pass
var cards: Dictionary = {}      # offer id -> its card
var shop: Dictionary = {}

func _init(view: Control) -> void:
	v = view

static func looks(offer: Dictionary) -> Array:
	return offer.get("items",[]).filter(func(id): return Cosmetics.ITEMS.has(id))

func build() -> void:
	shop = v.state.get("shop",{})
	cards.clear()
	if shop.is_empty():
		v._text(v._card(),v.say("Loading offers…","Angebote werden geladen…"),18,v.SOFT)
		return
	if v.wallet_provider.is_valid():
		var wallet: Dictionary = v.wallet_provider.call()
		var purse: Container = v._row(v._card())
		for entry in [["coins","loot_coins"],["crystals","loot_crystals"]]:
			v._picture(purse,AtlasSkin.art(entry[1]),36)
			v._text(purse,v.number(wallet.get(entry[0],0)),21,v.GOLD)
	if shop.get("test_payments",false):
		v._text(v._card(v.DANGER,Color("#33201f")),v.say("TEST SERVER: purchases here are only a test. No real money is charged.","TESTSERVER: Käufe sind hier nur ein Test. Es wird kein echtes Geld abgebucht."),18,Color("#ffc9b8"))
	var offers: Array = shop.get("products",[])
	if not shop.get("enabled",false) or offers.is_empty():
		v._text(v._card(),v.say("There are no offers right now.","Gerade gibt es keine Angebote."),19,v.SOFT)
		return
	var now := []; var passes := []; var sets := []; var singles := []; var earned := []
	for offer in offers:
		if str(offer.get("theme",""))!="" or _cheaper_now(offer):
			now.append(offer)
		elif Cosmetics.PASS_PREMIUM in offer.get("items",[]):
			passes.append(offer)
		elif offer.pay!="eur":
			earned.append(offer)
		elif looks(offer).size()>=3 or (looks(offer).size()==2 and looks(offer).any(func(id): return Cosmetics.ITEMS[id].kind=="mech")):
			sets.append(offer)
		else:
			singles.append(offer)
	if wanted!="" and singles.any(func(offer): return offer.id==wanted):
		singles_open = true
	if tried!="-" and not offers.any(func(offer): return offer.id==tried):
		tried = ""
		# The first set shows itself in action; one live preview at a time.
		for offer in now+sets:
			if tried=="" and looks(offer).any(func(id): return Cosmetics.ITEMS[id].kind=="mech") and not offer.get("owned",false):
				tried = offer.id
	now = now.filter(func(offer): return offer.pay=="free")+now.filter(func(offer): return offer.pay!="free")
	_section("ONLY FOR A WHILE","NUR FÜR KURZE ZEIT",now,_offer)
	_section("DESTROYER PASS","DESTROYER PASS",passes,_pass)
	_section("SETS","SETS",sets,_offer)
	if not singles.is_empty():
		v._act(v._card(),("HIDE SINGLE PARTS (%d)" if singles_open else "SHOW SINGLE PARTS (%d)") % singles.size(),("EINZELTEILE (%d) SCHLIESSEN" if singles_open else "EINZELTEILE (%d) ZEIGEN") % singles.size(),func() -> void:
			singles_open = not singles_open
			v._refresh())
		if singles_open:
			for offer in singles:
				_single(offer)
	_section("FOR WHAT YOU EARNED","FÜR ERSPIELTES",earned,_offer)
	if v.billing!=null and v.billing.available() and _google():
		var again: Container = v._card()
		v._text(again,v.say("New phone or a purchase is missing?","Neues Handy oder ein Kauf fehlt?"),17,v.SOFT)
		v._act(again,"RESTORE PURCHASES","KÄUFE WIEDERHERSTELLEN",v.billing.restore)
	v._text(v._card(),v.say("Purchases change your look only, never your strength. Prices include VAT.","Käufe ändern nur dein Aussehen, nie deine Stärke. Preise inklusive Mehrwertsteuer."),17,v.SOFT)
	v.client.offers_seen(offers)
	if cards.has(wanted):
		_go_to(cards[wanted])
	wanted = ""

func _go_to(card: Control) -> void:
	await v.get_tree().process_frame
	await v.get_tree().process_frame
	if is_instance_valid(card) and card.is_inside_tree():
		v.scroll.scroll_vertical = int(card.position.y)

func _section(en: String, de: String, offers: Array, build_card: Callable) -> void:
	if offers.is_empty():
		return
	var head: Label = v._head(v.body,en,de)
	head.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	for offer in offers:
		build_card.call(offer)

func _google() -> bool:
	return str(shop.get("payments",""))=="google" and not shop.get("test_payments",false)

# ---------- one offer ----------
func _frame(offer: Dictionary, accent: Color, fill: Color = Color("#17253b")) -> VBoxContainer:
	var done := _done(offer)
	var column: VBoxContainer = v._card(LINE if done else accent,fill)
	cards[offer.id] = column.get_parent()
	var head: Container = v._row(column)
	v._head(head,v._words(offer,"title"),v._words(offer,"title"))
	var badge := _badge(offer)
	if badge!="" and not done:
		var ribbon: Label = v._text(head,badge,17,v.CLAIM)
		ribbon.size_flags_horizontal = Control.SIZE_SHRINK_END
		ribbon.autowrap_mode = TextServer.AUTOWRAP_OFF
	return column

func _done(offer: Dictionary) -> bool:
	return offer.get("owned",false) or int(offer.get("left",1))<=0

func _badge(offer: Dictionary) -> String:
	if offer.pay=="free":
		return v.say("GIFT","GESCHENK")
	if _cheaper_now(offer):
		return v.say("SALE","AKTION")
	if str(offer.get("theme",""))!="":
		return "EVENT"
	return {"new":v.say("NEW","NEU"),"popular":v.say("POPULAR","BELIEBT"),"limited":v.say("LIMITED","BEGRENZT")}.get(str(offer.get("badge","")),"")

func _offer(offer: Dictionary) -> void:
	var timed: bool = str(offer.get("theme",""))!="" or _cheaper_now(offer)
	var card := _frame(offer,v.CLAIM if timed else v.SPEND,WARM if timed else Color("#17253b"))
	if v._words(offer,"text")!="":
		v._text(card,v._words(offer,"text"),17,v.SOFT)
	var has_mech := looks(offer).any(func(id): return Cosmetics.ITEMS[id].kind=="mech")
	if tried==offer.id and has_mech:
		var stage: Control = StyleStage.new()
		stage.custom_minimum_size.y = 190
		stage.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		card.add_child(stage)
		var worn := _outfit(offer)
		stage.show_look(worn.mech,worn.blast,worn.beam,worn.aura,false,v.effects_on)
	v._content(card,offer,72 if looks(offer).size()>4 else 88)
	_ending(card,offer)
	_facts(card,offer)
	var row: Container = v._row(card)
	if has_mech:
		var open: bool = tried==offer.id
		var look: Button = v._act(row,"HIDE" if open else "PREVIEW","ZU" if open else "ANSEHEN",func() -> void:
			tried = "-" if open else str(offer.id)
			v._refresh())
		v._small(look,120)
	_price(row,offer)

# What the mech wears in the preview: the parts of the offer, the rest plain.
func _outfit(offer: Dictionary) -> Dictionary:
	var result := {"mech":"mech_original","blast":"blast_original","beam":"beam_original","aura":"aura_original"}
	for id in looks(offer):
		var kind := String(Cosmetics.ITEMS[id].kind)
		if result[kind]==kind+"_original":
			result[kind] = id
	return result

func _single(offer: Dictionary) -> void:
	var column: VBoxContainer = v._card(LINE)
	cards[offer.id] = column.get_parent()
	var row: Container = v._row(column)
	for id in looks(offer):
		v._picture(row,Look.picture(id,"player_mk3"),58)
	v._text(row,v._words(offer,"title"),18)
	_facts(column,offer)
	_price(column,offer)

# The pass: its looks in a row with the tier that brings them, and what would be there at once.
func _pass(offer: Dictionary) -> void:
	var card := _frame(offer,v.CLAIM,WARM)
	if v._words(offer,"text")!="":
		v._text(card,v._words(offer,"text"),17,v.SOFT)
	var tier := int(v.wallet_provider.call().get("pass_tier",0)) if v.wallet_provider.is_valid() else 0
	pass_strip(card,tier,Cosmetics.PASS_PREMIUM in Cosmetics.entitled,v.german)
	var ready := Cosmetics.premium_looks().filter(func(id): return int(Cosmetics.ITEMS[id].tier)<=tier).size()
	if not _done(offer):
		v._text(card,v.say("You are at tier %d: %d of %d looks are yours at once.","Du bist auf Stufe %d: %d von %d Looks gehören dir sofort.") % [tier,ready,Cosmetics.premium_looks().size()] if ready>0 else v.say("The first look comes with tier 1, the last one with tier 30.","Den ersten Look gibt es mit Stufe 1, den letzten mit Stufe 30."),18,v.GOLD)
	_ending(card,offer)
	_price(card,offer)

# Also used on the pass page of the menu.
# small: all eight side by side, with the number of the tier only.
static func pass_strip(parent: Container, tier: int, bought: bool, german: bool, small: bool = false) -> GridContainer:
	var strip := GridContainer.new()
	strip.columns = 8 if small else 4
	strip.add_theme_constant_override("h_separation",3 if small else 6)
	strip.add_theme_constant_override("v_separation",6)
	strip.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	parent.add_child(strip)
	for id in Cosmetics.premium_looks():
		var at := int(Cosmetics.ITEMS[id].tier)
		var tile := PanelContainer.new()
		tile.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var box: StyleBox = Art.panel(Color("#33260f") if at<=tier else Color("#1b2a44"),Color("#e6bc69") if at<=tier else Color("#4a5d80"),12,2)
		if small:
			box.set_content_margin_all(4)
		tile.add_theme_stylebox_override("panel",box)
		strip.add_child(tile)
		var column := VBoxContainer.new()
		column.add_theme_constant_override("separation",0)
		tile.add_child(column)
		var picture := TextureRect.new()
		picture.texture = Look.picture(id,"player_mk3")
		picture.custom_minimum_size = Vector2(44,44) if small else Vector2(60,60)
		picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		column.add_child(picture)
		var note := Label.new()
		note.text = str(at) if small else ("Deins" if german else "Yours") if bought and at<=tier else ("Stufe %d" if german else "Tier %d") % at
		note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		note.add_theme_font_size_override("font_size",16)
		note.add_theme_color_override("font_color",Color("#ffe39a") if at<=tier else Color("#c3cede"))
		column.add_child(note)
	return strip

func _ending(card: Container, offer: Dictionary) -> void:
	var ends := int(offer.get("promo_ends",0)) if _cheaper_now(offer) else int(offer.get("ends",0))
	if ends>0:
		v._text(card,v.say("until %s","bis %s") % v.date_text(ends),17,v.SOFT)

# ---------- true facts about the price ----------
# What one offer costs right now: {"amount","currency"}, empty if that is not known (yet).
func _cost(offer: Dictionary) -> Dictionary:
	if offer.pay!="eur" or not _google():
		return {"amount":int(offer.price)/100.0 if offer.pay=="eur" else float(offer.price),"currency":"EUR" if offer.pay=="eur" else str(offer.pay)}
	if v.billing==null:
		return {}
	if not v.billing.available():
		return {"amount":int(offer.price)/100.0,"currency":"EUR"}
	var price: Dictionary = v.billing.prices.get(str(offer.get("play_id","")),{})
	return {"amount":float(price.micros)/1000000.0,"currency":str(price.currency)} if float(price.get("micros",0))>0.0 else {}

# A promotion only counts if Google really charges the lower price as well.
func _cheaper_now(offer: Dictionary) -> bool:
	if not offer.get("promo",false):
		return false
	var cost := _cost(offer)
	return offer.pay!="eur" or (not cost.is_empty() and cost.currency=="EUR" and cost.amount<=int(offer.price)/100.0+0.001)

func money(amount: float, currency: String) -> String:
	var text := "%.2f" % amount
	if v.german:
		text = text.replace(".",",")
	return (text+" €" if v.german else "€"+text) if currency=="EUR" else text+" "+currency

# The same looks bought in smaller offers; "" if that is not possible or not dearer.
func separate_text(offer: Dictionary) -> String:
	var mine := _cost(offer)
	var sum := 0.0
	var parts: Array = offer.get("separately",[])
	if parts.is_empty() or mine.is_empty():
		return ""
	for id in parts:
		var found: Array = shop.get("products",[]).filter(func(entry): return entry.id==id)
		var cost := _cost(found[0]) if not found.is_empty() else {}
		if cost.is_empty() or cost.currency!=mine.currency:
			return ""
		sum += cost.amount
	return v.say("Bought separately: %s","Einzeln gekauft: %s") % money(sum,mine.currency) if sum>mine.amount+0.001 else ""

func _facts(card: Container, offer: Dictionary) -> void:
	if _done(offer):
		return
	if _cheaper_now(offer) and int(offer.get("was",0))>int(offer.price):
		var old := RichTextLabel.new()
		old.bbcode_enabled = true
		old.fit_content = true
		old.scroll_active = false
		old.mouse_filter = Control.MOUSE_FILTER_IGNORE
		old.add_theme_font_size_override("normal_font_size",18)
		old.add_theme_color_override("default_color",v.SOFT)
		old.text = v.say("Before: [s]%s[/s]","Vorher: [s]%s[/s]") % (money(int(offer.was)/100.0,"EUR") if offer.pay=="eur" else v.number(offer.was))
		card.add_child(old)
	var apart := separate_text(offer)
	if apart!="":
		v._text(card,apart,17,v.GOLD)
	var mine := _already(offer)
	if mine>0:
		v._text(card,v.say("You already own %d of %d parts.","%d von %d Teilen hast du schon.") % [mine,offer.items.size()],17,Color("#ffb38a"))

func _already(offer: Dictionary) -> int:
	return offer.get("items",[]).filter(func(id): return id in Cosmetics.entitled).size()

func price_text(offer: Dictionary) -> String:
	match str(offer.pay):
		"eur": return money(int(offer.price)/100.0,"EUR")
		"coins": return v.number(offer.price)+" "+v.say("coins","Münzen")
		"crystals": return v.number(offer.price)+" "+v.say("crystals","Kristalle")
	return v.say("FREE","GRATIS")

func _price(card: Container, offer: Dictionary) -> void:
	if _done(offer):
		var set_items := looks(offer)
		if offer.get("owned",false) and not set_items.is_empty() and set_items.all(func(id): return id in Cosmetics.entitled):
			v._act(card,"WEAR IT","ANZIEHEN",func() -> void: v.wear_requested.emit(set_items),v.CLAIM)
			return
		var text := ["OWNED","IM BESITZ"] if offer.get("owned",false) else ["ALREADY USED","SCHON GENUTZT"]
		v._off(v._act(card,text[0],text[1],func() -> void: pass))
		return
	var price := price_text(offer)
	if offer.pay=="eur":
		if shop.get("test_payments",false):
			v._act(card,"TEST PURCHASE • "+price,"TESTKAUF • "+price,_buy_test.bind(offer),v.SPEND)
		elif _google() and v.billing!=null:
			_google_price(card,offer,price)
		else:
			# The server does not sell for real money yet: show the price, promise nothing.
			v._off(v._act(card,price+" • NOT YET AVAILABLE",price+" • NOCH NICHT VERFÜGBAR",func() -> void: pass))
		return
	var wallet: Dictionary = v.wallet_provider.call() if v.wallet_provider.is_valid() else {}
	var button: Button = v._act(card,"TAKE IT • FREE" if offer.pay=="free" else price,"ABHOLEN • GRATIS" if offer.pay=="free" else price,func() -> void: v.pay_requested.emit(offer),v.CLAIM if offer.pay=="free" else v.SPEND)
	if offer.pay!="free" and int(wallet.get(offer.pay,0))<int(offer.price):
		button.text += " • "+v.say("NOT ENOUGH","ZU WENIG")
		v._off(button)

func _google_price(card: Container, offer: Dictionary, price: String) -> void:
	var play_id := str(offer.get("play_id",""))
	var now: String = v.billing.offer_state(play_id)
	if now=="buy":
		var real := str(v.billing.prices[play_id].text)
		v._act(card,"BUY • "+real,"KAUFEN • "+real,_buy_google.bind(offer),v.SPEND)
		return
	var words: Array = GOOGLE_STATES.get(now,GOOGLE_STATES.unknown)
	var front := price+" • " if now=="app" else ""
	v._off(v._act(card,front+words[0],front+words[1],func() -> void: pass))

# ---------- buying ----------
# Whoever owns a part already is asked once more, so nobody pays twice by accident.
func _sure(offer: Dictionary) -> bool:
	if _already(offer)==0 or v._confirmed("offer_"+str(offer.id)):
		return true
	v._tell("You already own %d of %d parts. Tap again to buy the set anyway." % [_already(offer),offer.items.size()],"%d von %d Teilen hast du schon. Tippe nochmal, wenn du trotzdem kaufen willst." % [_already(offer),offer.items.size()],false)
	return false

# The order goes to our server first: it knows whether the offer still exists and is not owned yet.
func _buy_google(offer: Dictionary) -> void:
	if not _sure(offer):
		return
	v._ask("/shop/order",{"product":offer.id,"price":int(offer.price)},func(order: Dictionary) -> void:
		v.billing.buy(str(order.play_id),str(shop.get("account_tag",""))))

func _buy_test(offer: Dictionary) -> void:
	if not _sure(offer):
		return
	v._ask("/shop/order",{"product":offer.id,"price":int(offer.price)},func(order: Dictionary) -> void:
		v._ask("/shop/test/complete",{"order":order.order},func(_answer: Dictionary) -> void:
			v.sound.emit("purchase")
			v._tell("Test purchase done. The look is ready to wear.","Testkauf fertig. Der Look liegt im Kleiderschrank.")
			v._load_page()))
