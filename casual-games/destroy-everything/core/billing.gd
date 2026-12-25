extends Node
# Purchases through Google Play. The plugin only exists in the online edition for Android
# (tools/fetch_billing.sh); everywhere else this node does nothing.
# The app never decides whether something is paid: it hands the receipt to our server, the server asks
# Google, unlocks the look and confirms the purchase. A receipt is handed in again until that worked
# (lost connection, app closed, payment that comes later), so nobody pays for nothing.
const PLUGIN := "GodotGooglePlayBilling"
const OK := 0
const CANCELLED := 1
const UNAVAILABLE := 3
const ALREADY_OWNED := 7
const PAID := 1
const PENDING := 2
const FIRST_RETRY := 15.0
const LAST_RETRY := 300.0
# Answers of our server that will not change by asking again.
const FINAL := [400,402,403,404,409]
const STILL_PENDING := "Payment is still pending"

signal changed
signal told(en: String, de: String, good: bool)
signal refused(answer: Dictionary)
signal unlocked

var client: Node
var store: Object
var state := "off":                 # off (no plugin), idle, connecting, ready, missing (no Google Play), failed
	set(value):
		if value!=state:
			print("Google Play: ",value)
		state = value
var prices: Dictionary = {}         # Google product id -> {text, option, offer, micros, currency}
var asked: Array[String] = []       # product ids Google was asked for
var waiting: Dictionary = {}        # product id -> true: payment not finished yet
var receipts: Dictionary = {}       # purchase token -> product id, still to be confirmed by our server
var checking: Dictionary = {}       # purchase token -> true: at the server right now
var restoring := false
var restored := 0
var buying := ""
var session := ""
var retry: Timer
var retry_after := FIRST_RETRY
var fresh_prices := false

func setup(online_client: Node, plugin: Object = null) -> void:
	client = online_client
	store = plugin
	if store==null and Engine.has_singleton(PLUGIN):
		store = Engine.get_singleton(PLUGIN)
	retry = Timer.new()
	retry.one_shot = true
	add_child(retry)
	retry.timeout.connect(_hand_in)
	if store==null:
		return
	state = "idle"
	store.initPlugin()
	# Google answers from its own thread.
	store.connect("connected",_connected,CONNECT_DEFERRED)
	store.connect("disconnected",_disconnected,CONNECT_DEFERRED)
	store.connect("connect_error",_connect_failed,CONNECT_DEFERRED)
	store.connect("query_product_details_response",_got_products,CONNECT_DEFERRED)
	store.connect("query_purchases_response",_got_purchases,CONNECT_DEFERRED)
	store.connect("on_purchase_updated",_purchase_updated,CONNECT_DEFERRED)
	client.session_changed.connect(_session_changed)
	_session_changed()

func available() -> bool:
	return store!=null

# ---------- connection ----------
func _session_changed() -> void:
	if session==client.token:
		return
	session = client.token
	receipts.clear()
	checking.clear()
	waiting.clear()
	buying = ""
	restoring = false
	retry.stop()
	if client.signed_in():
		look()
	changed.emit()

# Asks Google for finished and open purchases (start, sign-in, return to the app, shop page).
func look() -> void:
	if store==null or not client.signed_in():
		return
	if state=="ready":
		store.queryPurchases("inapp",false)
	elif state!="connecting":
		state = "connecting"
		changed.emit()
		store.startConnection()

func _connected() -> void:
	state = "ready"
	if not asked.is_empty():
		store.queryProductDetails(PackedStringArray(asked),"inapp")
	look()
	changed.emit()

func _disconnected() -> void:
	# The plugin connects again by itself with the next question.
	pass

func _connect_failed(code: int, _message: String) -> void:
	state = "failed" if code!=UNAVAILABLE else "missing"
	if restoring:
		restoring = false
		_no_store()
	changed.emit()

func _no_store() -> void:
	told.emit("Google Play cannot be reached. Please check your connection and your Google account.","Google Play ist nicht erreichbar. Prüf bitte die Verbindung und dein Google-Konto.",false)

func _notification(what: int) -> void:
	# A payment may have been finished outside of the game.
	if what==NOTIFICATION_APPLICATION_RESUMED and store!=null and client!=null and client.signed_in():
		buying = ""
		look()

# ---------- prices ----------
func ask_prices(ids: Array) -> void:
	if store==null:
		return
	var wanted: Array[String] = []
	for id in ids:
		wanted.append(str(id))
	if wanted.is_empty():
		return
	asked = wanted
	if state=="ready":
		store.queryProductDetails(PackedStringArray(asked),"inapp")
	else:
		look()

func _got_products(answer: Dictionary) -> void:
	if int(answer.get("response_code",-1))!=OK:
		changed.emit()
		return
	fresh_prices = true
	var found := {}
	for product in _list(answer.get("product_details")):
		var best := {}
		for offer in _list(product.get("one_time_purchase_offer_details_list")):
			if offer.get("rental_details")==null and (best.is_empty() or int(offer.get("price_amount_micros",0))<int(best.price_amount_micros)):
				best = offer
		if not best.is_empty():
			found[str(product.get("product_id",""))] = {"text":str(best.get("formatted_price","")),"option":_word(best.get("purchase_option_id")),"offer":_word(best.get("offer_id")),"micros":int(best.get("price_amount_micros",0)),"currency":str(best.get("price_currency_code",""))}
	prices = found
	changed.emit()

static func _list(value: Variant) -> Array:
	return (value as Array).filter(func(entry): return entry is Dictionary) if value is Array else []

static func _word(value: Variant) -> String:
	return value if value is String else ""

# What the button of an offer says: "buy" plus Google's own price, or why not.
func offer_state(play_id: String) -> String:
	if store==null:
		return "app"
	if waiting.has(play_id):
		return "pending"
	if receipts.values().has(play_id):
		return "checking"
	if state=="missing" or state=="failed":
		return "unreachable"
	if prices.has(play_id):
		return "buy"
	return "unknown" if state=="ready" and fresh_prices else "loading"

# ---------- buying ----------
# account_tag comes from our server and ties the receipt to this game account.
func buy(play_id: String, account_tag: String) -> void:
	if offer_state(play_id)!="buy" or buying!="":
		return
	buying = play_id
	store.setObfuscatedAccountId(account_tag)
	var price: Dictionary = prices[play_id]
	var answer: Variant = store.purchase(play_id,price.option,price.offer,false)
	var code: int = int(answer.get("response_code",-1)) if answer is Dictionary else -1
	if code!=OK:
		_not_bought(code)

func _not_bought(code: int) -> void:
	buying = ""
	if code==CANCELLED:
		told.emit("Purchase cancelled. Nothing was charged.","Kauf abgebrochen. Es wurde nichts abgebucht.",true)
	elif code==ALREADY_OWNED:
		told.emit("You already bought this. Restoring it…","Das hast du schon gekauft. Es wird wiederhergestellt …",true)
		restore()
	else:
		told.emit("Google Play could not start the purchase. Nothing was charged.","Google Play konnte den Kauf nicht abschließen. Es wurde nichts abgebucht.",false)
	changed.emit()

func _purchase_updated(answer: Dictionary) -> void:
	var code := int(answer.get("response_code",-1))
	if code!=OK:
		_not_bought(code)
		return
	buying = ""
	_take(_list(answer.get("purchases")),true)

# ---------- receipts ----------
func restore() -> void:
	if store==null or restoring:
		return
	restoring = true
	restored = 0
	look()

func _got_purchases(answer: Dictionary) -> void:
	if int(answer.get("response_code",-1))!=OK:
		if restoring:
			restoring = false
			_no_store()
		return
	waiting.clear()
	var list := _list(answer.get("purchases"))
	_take(list,restoring)
	if restoring and receipts.is_empty():
		restoring = false
		told.emit("No purchases found for this Google account.","Für dieses Google-Konto gibt es keine Käufe.",true)
	changed.emit()

# everything: also purchases that are already confirmed (restore button, fresh purchase).
func _take(purchases: Array, everything: bool) -> void:
	if not client.signed_in():
		return
	for purchase in purchases:
		var token := str(purchase.get("purchase_token",""))
		var ids: Variant = purchase.get("product_ids")
		if token=="" or not (ids is Array or ids is PackedStringArray) or ids.is_empty():
			continue
		var play_id := str(ids[0])
		match int(purchase.get("purchase_state",0)):
			PENDING:
				waiting[play_id] = true
				told.emit("Payment pending. The look arrives as soon as it is paid.","Zahlung ausstehend. Der Look kommt, sobald sie eingegangen ist.",true)
			PAID:
				waiting.erase(play_id)
				if everything or purchase.get("is_acknowledged",false)!=true:
					receipts[token] = play_id
	_hand_in()
	changed.emit()

func _hand_in() -> void:
	for token in receipts.keys():
		if checking.has(token):
			continue
		checking[token] = true
		client.send("/shop/google/verify",{"play_id":receipts[token],"purchase_token":token},_verified.bind(token,session),true)

func _verified(code: int, answer: Dictionary, token: String, asked_by: String) -> void:
	if asked_by!=session:
		return
	checking.erase(token)
	if code==200 and answer.get("confirmed",true)==true:
		receipts.erase(token)
		restored += 1
		retry_after = FIRST_RETRY
		if not restoring:
			told.emit("Thank you! The look is ready to wear.","Danke! Der Look liegt im Kleiderschrank.",true)
		unlocked.emit()
	elif code in FINAL:
		var play_id: String = receipts.get(token,"")
		receipts.erase(token)
		if str(answer.get("error",""))==STILL_PENDING:
			waiting[play_id] = true
		refused.emit(answer)
	else:
		if code==200:
			unlocked.emit()
		else:
			told.emit("Your payment arrived. The look follows as soon as our server answers.","Deine Zahlung ist da. Der Look kommt, sobald unser Server antwortet.",true)
		restoring = false
		if retry.is_stopped():
			retry.start(retry_after)
			retry_after = minf(LAST_RETRY,retry_after*2.0)
	if restoring and receipts.is_empty():
		restoring = false
		if restored>0:
			told.emit("Purchases restored: %d" % restored,"Käufe wiederhergestellt: %d" % restored,true)
	changed.emit()
