extends RefCounted
# A save as one line of text, to take it to another device by message or mail: no account, no server.
# "DE1:<gzip, base64>:<checksum>". The checksum finds codes that were cut off on the way; it is no
# protection against editing, and it does not have to be: a loaded save passes the same checks as a
# file on disk (core/progress_store.gd).
const HEAD := "DE1"
const MAX_TEXT := 400000
const MAX_BYTES := 2000000

static func encode(save: Dictionary) -> String:
	var packed := JSON.stringify(save).to_utf8_buffer().compress(FileAccess.COMPRESSION_GZIP)
	var body := Marshalls.raw_to_base64(packed)
	return "%s:%s:%s" % [HEAD,body,body.sha256_text().substr(0,8)]

# Finds the code inside whatever was pasted (greeting, line breaks). Empty when nothing usable is there.
static func decode(text: String) -> Dictionary:
	if text.length()>MAX_TEXT:
		return {}
	var tight := ""
	for part in text.split("\n"):
		tight += part.strip_edges()
	var pattern := RegEx.create_from_string(HEAD+":([A-Za-z0-9+/=]+):([0-9a-f]{8})")
	var hit := pattern.search(tight)
	if hit==null or hit.get_string(1).sha256_text().substr(0,8)!=hit.get_string(2):
		return {}
	var raw := Marshalls.base64_to_raw(hit.get_string(1))
	if raw.size()<18:
		return {}
	var plain := raw.decompress_dynamic(MAX_BYTES,FileAccess.COMPRESSION_GZIP)
	var json := JSON.new()
	if plain.is_empty() or json.parse(plain.get_string_from_utf8())!=OK or not json.data is Dictionary:
		return {}
	return json.data
