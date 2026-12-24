extends Node
# Live connection to the arena: one WebSocket instead of a new request for every step. The server sends the
# arena 20 times a second; names and looks only once a second, they are kept here and put back in.
# If the line breaks it is opened again by itself. If it cannot be opened at all (a network that blocks it),
# usable() stays false and the online page keeps asking with normal requests.
signal arrived(arena: Dictionary)
signal changed

const PATH := "/arena/live"
const PING_EVERY := 1.5
const SILENCE := 6.0
const GIVE_UP := 8.0
const WAITS := [0.3,0.8,1.6,3.0,6.0]

var base := ""
var token := ""
var wanted := false
var signed := false
var replaced := false   # the same player opened the arena on another device
var lag_ms := -1
var you := -1
var reconnects := 0
var tries := 0
var pause := 0.0
var silence := 0.0
var ping_wait := 0.0
var socket: WebSocketPeer
var hello := false
var people: Dictionary = {}

func start(address: String, session: String) -> void:
	if wanted and address==base and session==token:
		return
	stop()
	base = address.trim_suffix("/")
	token = session
	wanted = true
	replaced = false
	tries = 0
	pause = 0.0

func stop() -> void:
	wanted = false
	_drop()
	people.clear()
	tries = 0

func usable() -> bool:
	return wanted and signed

func _drop() -> void:
	if socket!=null:
		socket.close()
		socket = null
	var was := signed
	signed = false
	hello = false
	lag_ms = -1
	if was:
		changed.emit()

func _open() -> void:
	socket = WebSocketPeer.new()
	socket.inbound_buffer_size = 262144
	silence = 0.0
	hello = false
	if socket.connect_to_url(base.replace("https://","wss://").replace("http://","ws://")+PATH)!=OK:
		_retry()

func _retry() -> void:
	if signed:
		reconnects += 1
		tries = 0
	_drop()
	pause = WAITS[mini(tries,WAITS.size()-1)]
	tries += 1

func send(message: Dictionary) -> void:
	if usable() and socket.get_ready_state()==WebSocketPeer.STATE_OPEN:
		socket.send_text(JSON.stringify(message))

func _process(delta: float) -> void:
	if not wanted or replaced:
		return
	if socket==null:
		pause -= delta
		if pause<=0.0:
			_open()
		return
	socket.poll()
	silence += delta
	match socket.get_ready_state():
		WebSocketPeer.STATE_OPEN:
			if not hello:
				hello = true
				if not OS.has_feature("web"):
					socket.set_no_delay(true)
				# The session goes in the first message, never in the address.
				socket.send_text(JSON.stringify({"token":token}))
			while socket!=null and socket.get_available_packet_count()>0:
				_read(socket.get_packet().get_string_from_utf8())
			if signed:
				ping_wait -= delta
				if ping_wait<=0.0:
					ping_wait = PING_EVERY
					send({"ping":Time.get_ticks_msec()&0xffffffff})
			if silence>SILENCE:
				_retry()
		WebSocketPeer.STATE_CLOSED:
			match socket.get_close_code():
				4000:
					replaced = true
					_drop()
					changed.emit()
				4401:
					# The session is over; the next normal request shows the sign-in.
					wanted = false
					_drop()
					changed.emit()
				_: _retry()
		_:
			if silence>GIVE_UP:
				_retry()

func _read(text: String) -> void:
	var json := JSON.new()
	if json.parse(text)!=OK or not json.data is Dictionary:
		return
	var message: Dictionary = json.data
	silence = 0.0
	if message.has("pong"):
		lag_ms = maxi(0,(Time.get_ticks_msec()&0xffffffff)-int(message.pong))
	elif message.has("you"):
		you = int(message.you)
		signed = true
		tries = 0
		ping_wait = 0.0
		changed.emit()
	elif message.has("arena"):
		arrived.emit(_complete(message.arena) if message.arena is Dictionary else {})

# Puts names and looks back in; the server only sends them now and then.
func _complete(arena: Dictionary) -> Dictionary:
	arena["you"] = you
	for player in arena.get("players",[]):
		var id := int(player.id)
		if player.has("name"):
			people[id] = {"name":player.name,"look":player.get("look",{})}
		elif people.has(id):
			player["name"] = people[id].name
			player["look"] = people[id].look
	return arena
