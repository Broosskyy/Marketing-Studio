extends RefCounted
# Fills the online pages with example answers, without any server. For tools/layout_check.gd -- online.
# Long names and big numbers on purpose: the page has to cope with the widest case.
const LONG := "Wummsmeister_1234567"
const SCREENS := ["menu","pass","signin","recovery","home","shop","friends","person","guild","guild_list","duel","duel_run","live","search","search_team","not_offered","elsewhere","nolobby","lobby","countdown","arena","arena_team","arena_down","arena_signs","boss","result","result_team","result_lost","ranks","board_arena"]

static func fighter(id: int, name: String, at: Vector2, hp: int, more: Dictionary = {}) -> Dictionary:
	var player := {"id":id,"name":name,"x":at.x,"y":at.y,"hp":hp,"seq":900,"team":(id+1)%2,"kills":12,"deaths":11,"left":false,"look":{"mech":"mech_neon"} if id==1 else {}}
	player.merge(more,true)
	return player

static func arena(step: int, mode: String, players: Array, more: Dictionary = {}) -> Dictionary:
	var state := {"id":1000+step,"tick":step,"status":"active","mode":mode,"source":"search","wait":0,"goal":10,"waves":5,"wave":4,"kills":128,"team_scores":[9,8],"you":1,"remaining":228,"players":players,"packs":[true,false,true],"enemies":[],"shots":[],"marks":[],"events":[],"winner":null,"winner_team":null,"success":false}
	state.merge(more,true)
	# Every page shows another place, with the plan the server really sends.
	state["place"] = places()[state.get("map","scrapyard")].place
	return {"arena":state}

static func places() -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string("res://tests/arena_places.json"))

# Only the public search gives ranking points.
static func table(mode: String, counts: bool = true) -> Array:
	var rows := []
	for i in range(4):
		rows.append({"id":i+1,"name":["Kiro77",LONG,"Zoe_X","Ida"][i],"team":i%2,"kills":14-i,"deaths":10+i,"damage":12812-i*999,"rescues":3 if mode=="coop" and i<2 else 0,"left":i==1,"points":10-i*2 if counts else 0,"took_part":true})
	return rows

static func show(game: Node, name: String) -> void:
	var view = game.online_view
	var net = view.client
	# Nothing may leave this machine: a request that never ends keeps the line busy.
	net.base = "http://127.0.0.1:9"
	net.request = HTTPRequest.new() if net.request==null else net.request
	net.active = {"path":"/blocked","quiet":true,"token":"","auth":false,"done":Callable()}
	net.queue.clear()
	net.config = {"news":{"de":"Am Wochenende gibt es doppelte Münzen!","en":"Double coins this weekend!"},"events":[{"title_de":"Münzfest","title_en":"Coin fest","text_de":"Mehr Münzen in jeder Runde","text_en":"More coins in every run","starts":1,"ends":4102444800,"coin_bonus":50}],"min_code":0,"spotlight":[{"id":"a","title_de":"Kirschblüten-Gründerpaket XL","title_en":"Cherry blossom founder pack","items":["mech_blossom"],"ends":4102444800,"why":"promo"}]}
	net.me = {"inbox":3}
	net.player_name = LONG
	net.token = "" if name=="signin" else "demo"
	game.online_shown = name in ["menu","pass"]
	if game.online_shown:
		# The menu with its line for an offer, and the pass with the premium track.
		net.seen = []
		game._show_menu()
		if name=="pass":
			game._open_pass()
			game.pass_page = 2
			game._apply_pass_page()
		return
	view.endpoint.hide()
	view.poll.stop()
	view.arena_timer.stop()
	view.recovery_code = "K7M2-Q9XR-4TFA-ZP3W" if name=="recovery" else ""
	for thing in ["match_data","lobby_data","arena_data","arena_search","reporting"]:
		view.set(thing,{})
	view.arena_closed = -1
	view.arena_result = false
	view.arena_gift = false
	view.arena_elsewhere = name=="elsewhere"
	view.opened_person = 0
	view.shop_page.singles_open = true
	var wide := [{"id":3,"name":"Anna_77","state":"incoming"},{"id":4,"name":LONG,"state":"accepted"},{"id":5,"name":"Ben","state":"outgoing"}]
	view.state = {
		"inbox":{"gifts":[{"id":7,"title_de":"Willkommen","title_en":"Welcome","text_de":"Schön, dass du da bist","text_en":"Good to have you here","items":["mech_frost","aura_ice"],"coins":25000,"crystals":50,"scrap":400},{"id":8,"title_de":"Live-Arena 1/3","title_en":"Live arena 1/3","text_de":"","text_en":"","items":[],"coins":800,"crystals":0,"scrap":0}]},
		"shop":{"enabled":true,"test_payments":true,"payments":"test","products":[
			{"id":"gift","title_de":"Frühlings-Geschenk","title_en":"Spring gift","text_de":"Der Blüten-Laser als Geschenk zum Event.","text_en":"The blossom laser as a gift for the event.","pay":"free","price":0,"items":["beam_blossom"],"coins":0,"crystals":0,"scrap":0,"badge":"","theme":"blossom","ends":4102444800,"left":1,"owned":false},
			{"id":"a","title_de":"Kirschblüten-Gründerpaket XL","title_en":"Cherry blossom founder pack","text_de":"Mech und Aura","text_en":"Mech and aura","pay":"eur","price":1299,"was":1999,"promo":true,"promo_ends":4102444800,"separately":["one","one"],"items":["mech_blossom","aura_blossom","supporter"],"coins":0,"crystals":0,"scrap":0,"badge":"new","ends":4102444800,"left":1,"owned":false},
			{"id":"pass_premium_s1","title_de":"Destroyer Pass Premium (Saison 1)","title_en":"Destroyer Pass Premium (Season 1)","text_de":"Acht zusätzliche Looks auf der Premium-Spur, der erste sofort.","text_en":"Eight extra looks on the premium track, the first one at once.","pay":"eur","price":499,"items":["pass_premium_s1"],"coins":0,"crystals":0,"scrap":0,"badge":"popular","ends":0,"left":1,"owned":false},
			{"id":"one","title_de":"Laser und Aura Magma","title_en":"Magma laser and aura","text_de":"","text_en":"","pay":"eur","price":999,"items":["beam_magma","aura_magma"],"coins":0,"crystals":0,"scrap":0,"badge":"","ends":0,"left":1,"owned":false},
			{"id":"b","title_de":"Kiste","title_en":"Crate","text_de":"","text_en":"","pay":"coins","price":999999999,"items":[],"coins":0,"crystals":0,"scrap":50,"badge":"","ends":0,"left":1,"owned":false}]},
		"friends":{"friends":wide},"blocks":{"blocked":[{"id":6,"name":"Zoe_X"}]},
		"invites":[{"id":3,"name":LONG}] if name=="nolobby" else [],
		"guild":{"guild":{"id":1,"name":"Abrisskommando Nord 24","role":"leader","you":9,"about":"Los","approval":true},"roster":[{"id":9,"name":LONG,"role":"leader","damage":1234567,"active_today":true},{"id":10,"name":"Cleo","role":"officer","damage":0,"active_today":false}],"posts":[{"id":5,"player":10,"name":"Cleo","at":1700000000,"text":"Boss?"}],"requests":[{"id":11,"name":LONG}],"week":{"damage":170000,"goals":[60000,200000,500000],"rewards":[{"coins":1000},{"crystals":3},{"crystals":6}],"claimed":[true,false,false],"ready":[true,false,false]}},
		"boss":{"damage":1500000,"max_hp":5000000,"my_damage":42000,"hits_left_today":2,"tier_percent":[25,50,100],"tier_rewards":[{"crystals":2},{"crystals":4},{"crystals":6,"coins":2000}],"eligible_tiers":[true,true,false],"claimed_tiers":[true,false,false],"defeated":false,"region":2},
		"board_arena_week":{"you":9,"scores":[{"id":2,"name":LONG,"value":123456},{"id":9,"name":"Kiro77","value":98}]},
		"board_score_week":{"you":9,"scores":[{"id":2,"name":LONG,"value":4999999}]}}
	if name=="guild_list":
		view.state.guild = {"guild":null,"asked":null}
		view.state.guild_list = [{"id":2,"name":"Abrisskommando Nord 24","about":"Los","approval":false,"members":28,"size":30}]
	view.board = "arena_week" if name=="board_arena" else "score_week"
	view.open(game.data.language)
	view.poll.stop()
	var pages := {"shop":view.SHOP,"friends":view.FRIENDS,"person":view.FRIENDS,"guild":view.GUILD,"guild_list":view.GUILD,"ranks":view.RANKS,"board_arena":view.RANKS}
	view.fight_tab = "duel" if name.begins_with("duel") else "lobby" if name.ends_with("lobby") else "arena"
	view._select_page(pages.get(name,view.HOME if name in ["signin","recovery","home"] else view.FIGHT))
	var crew := [fighter(1,"Kiro77",Vector2(480,220),62),fighter(2,LONG,Vector2(430,470),80),fighter(3,"Zoe_X",Vector2(700,300),100),fighter(4,"Ida",Vector2(850,490),20)]
	var foes := [{"id":1,"kind":"boss","x":640,"y":250,"hp":900,"max":1530},{"id":2,"kind":"runner","x":380,"y":180,"hp":30,"max":44},{"id":3,"kind":"swarm","x":350,"y":420,"hp":20,"max":20},{"id":4,"kind":"bomber","x":300,"y":320,"hp":36,"max":36},{"id":5,"kind":"shooter","x":820,"y":330,"hp":50,"max":50}]
	match name:
		"person": view.opened_person = 4
		"duel_run": view._got_match({"match":{"id":1,"status":"active","turn":2,"you":9,"next":9,"hp_a":80,"hp_b":55,"name_a":LONG,"name_b":"Rival","winner":null,"private":true,"last":"guard","look_a":{"mech":"mech_neon"},"look_b":{"mech":"mech_magma"}}})
		"live": view._got_search({"searching":{"pvp":1,"tdm":0,"coop":12},"search":null})
		"not_offered": net.config.live_arena = false
		"search","search_team":
			view.search_since = Time.get_ticks_msec()-754000
			view._got_search({"searching":{"pvp":0,"tdm":2,"coop":0},"search":{"mode":"coop" if name=="search" else "tdm","seconds":0,"need":2}})
		"lobby": view._got_lobby({"lobby":{"id":4,"owner":9,"you":9,"code":"W7M2Q","members":[{"id":9,"name":LONG,"ready":1},{"id":10,"name":"Kiro77","ready":0}]},"invites":[]})
		"countdown": view._got_arena(arena(20,"pvp",crew,{"wait":2.4,"map":"magma"}))
		"arena": view._got_arena(arena(700,"pvp",[fighter(1,"Kiro77",Vector2(480,220),0,{"respawn":2.4,"power":3.0})]+crew.slice(1),{"map":"frost"}))
		"arena_team": view._got_arena(arena(701,"tdm",crew,{"map":"reactor"}))
		"arena_down": view._got_arena(arena(702,"coop",[fighter(1,"Kiro77",Vector2(480,220),0,{"rescue":0.5})]+crew.slice(1),{"enemies":foes.slice(1)}))
		"arena_signs":
			view._got_arena(arena(710,"tdm",crew,{"map":"frost"}))
			view._got_arena({"arena":arena(710,"tdm",crew,{"map":"frost","events":range(4).map(func(i): return {"n":i+1,"t":711,"k":"sign","a":i+1,"w":3-i})}).arena.merged({"tick":711},true)})
			view.arena_sign_list.show()
		"boss": view._got_arena(arena(703,"coop",crew,{"wave":5,"map":"magma","enemies":foes,"shots":[{"id":9,"x":600,"y":400}],"marks":[{"x":480,"y":220,"r":78,"t":0.4},{"x":365,"y":400,"r":62,"t":0.7,"vent":true},{"x":595,"y":200,"r":62,"t":0.7,"vent":true}]}))
		"result": view._got_arena(arena(900,"coop",crew,{"status":"done","success":true,"map":"frost","wave":5,"result":table("coop")}))
		"result_team": view._got_arena(arena(901,"tdm",crew,{"status":"done","winner_team":0,"source":"lobby","result":table("tdm",false)}))
		"result_lost": view._got_arena(arena(902,"coop",crew,{"status":"done","source":"solo","result":table("coop",false).slice(0,1)}))
	view.arena_gift = name=="result"
	view._refresh()
