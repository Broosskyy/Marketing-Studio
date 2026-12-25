extends RefCounted
# Stand-in for the Google Play plugin in tests: same names, same answers, no Google, no money.
signal connected
signal disconnected
signal connect_error(code: int, message: String)
signal query_product_details_response(answer: Dictionary)
signal query_purchases_response(answer: Dictionary)
signal on_purchase_updated(answer: Dictionary)

var calls: Array[String] = []
var broken := 0                     # code of the next connection
var known := {"skin_neon":"2,19 €"} # what the Play Console offers
var bought: Array = []              # what this Google account has
var account := ""
var next := 0                       # code of the next purchase
var state := 1

func initPlugin() -> void:
	calls.append("init")

func startConnection() -> void:
	calls.append("connect")
	if broken!=0:
		connect_error.emit(broken,"test")
	else:
		connected.emit()

func queryProductDetails(ids: PackedStringArray, type: String) -> void:
	calls.append("prices "+type)
	var details := []
	for id in ids:
		if known.has(id):
			# Google answers with nothing where there is no value.
			details.append({"product_id":id,"one_time_purchase_offer_details_list":[
				{"formatted_price":"9,99 €","price_amount_micros":9990000,"purchase_option_id":"full","offer_id":null,"rental_details":null},
				{"formatted_price":"0,10 €","price_amount_micros":100000,"purchase_option_id":"rent","offer_id":null,"rental_details":{"start_time_millis":"P1D"}},
				{"formatted_price":known[id],"price_amount_micros":2190000,"price_currency_code":"EUR","purchase_option_id":"buy","offer_id":null,"rental_details":null}]})
	query_product_details_response.emit({"response_code":0,"debug_message":"","product_details":details,"unfetched_products":[]})

func queryPurchases(type: String, _suspended: bool) -> void:
	calls.append("purchases "+type)
	query_purchases_response.emit({"response_code":0,"debug_message":"","purchases":bought.duplicate(true)})

func setObfuscatedAccountId(value: String) -> void:
	account = value

func receipt(id: String) -> Dictionary:
	return {"purchase_token":"receipt.%s.%s.%d" % [account,id,Time.get_ticks_usec()],"purchase_state":state,"is_acknowledged":false,"product_ids":PackedStringArray([id])}

func purchase(id: String, option: String, offer: String, _personalized: bool) -> Dictionary:
	calls.append("buy %s %s %s" % [id,option,offer])
	if next!=0:
		on_purchase_updated.emit({"response_code":next,"debug_message":"test"})
		return {"response_code":0,"debug_message":""}
	var paid := receipt(id)
	bought.append(paid)
	on_purchase_updated.emit({"response_code":0,"debug_message":"","purchases":[paid]})
	return {"response_code":0,"debug_message":""}
