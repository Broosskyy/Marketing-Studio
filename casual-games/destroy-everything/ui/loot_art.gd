extends RefCounted

const Art = preload("res://ui/arcade_art.gd")
const COLORS = ["#9ab1c6", "#52a9ff", "#b981ff", "#ffc24b", "#ff7596"]
const CHEST_BODY = '<path d="M22 60 L35 45 L99 45 L117 61 L117 106 L102 118 L32 118 L22 107Z" fill="#573e2f" stroke="#181d2b" stroke-width="4"/><path d="M24 64 L105 64 L105 108 L24 108Z" fill="url(#wood)"/><path d="M105 64 L117 61 L117 106 L105 108Z" fill="#74482c"/><path d="M29 70 H100 M29 84 H100 M29 98 H100" stroke="#51301d" stroke-width="2"/><path d="M28 64 H39 V110 H28 Z M91 64 H102 V110 H91Z" fill="url(#gold)" stroke="#65421b" stroke-width="2"/><path d="M23 104 H106 V114 H29Z" fill="url(#gold)"/><rect x="57" y="67" width="19" height="23" rx="4" fill="url(#gold)" stroke="#4e351b" stroke-width="2"/><path d="M66 74v9" stroke="#523318" stroke-width="4" stroke-linecap="round"/>'
const LID = '<path d="M21 62 Q23 32 48 30 H92 Q116 32 119 58 L105 69 H25Z" fill="url(#wood)" stroke="#211b1c" stroke-width="4"/><path d="M30 43 Q48 29 92 35 L104 42 L104 58 H28Z" fill="#c78347" opacity=".8"/><path d="M25 57 H108 L119 51 V61 L106 70 H24Z" fill="url(#gold)" stroke="#745122" stroke-width="2"/><path d="M30 57 Q31 34 47 30 L57 30 Q43 36 42 57Z M89 57 Q89 34 76 30 H88 Q101 35 102 57Z" fill="url(#gold)"/>'
const SWORD = '<path d="M30 102L47 85L39 77L46 70L56 80L99 35L114 25L110 42L67 87L77 97L70 104L61 95L44 112Z" fill="url(#metal)" stroke="#253249" stroke-width="4"/><path d="M64 84L105 35L99 48L70 88Z" fill="#f3fbff"/><path d="M39 78L71 103" stroke="url(#gold)" stroke-width="8" stroke-linecap="round"/><path d="M53 94L34 113" stroke="#54404a" stroke-width="8" stroke-linecap="round"/>'
const ARMOR = '<path d="M37 38L54 27L70 34L86 27L103 38L119 55L102 70L96 60L98 108Q70 120 42 108L44 60L38 70L21 55Z" fill="url(#metal)" stroke="#253249" stroke-width="4"/><path d="M54 31L70 50L86 31L97 46L87 77H53L43 46Z" fill="#fff" opacity=".25"/><path d="M42 86Q70 100 98 86V108Q70 120 42 108Z" fill="#33435a" opacity=".45"/><path d="M70 53L82 63L70 76L58 63Z" fill="url(#gold)" stroke="#59431f" stroke-width="2"/>'
const AMULET = '<path d="M37 30Q70 6 103 30L94 45L70 68L46 45Z" fill="none" stroke="url(#gold)" stroke-width="6"/><path d="M70 51L93 65L97 90L70 115L43 90L47 65Z" fill="url(#gold)" stroke="#5c472b" stroke-width="4"/><path d="M70 60L85 70L88 86L70 104L52 86L55 70Z" fill="url(#metal)" stroke="#30455b" stroke-width="2"/><path d="M70 60L70 104L52 86L55 70Z" fill="#fff" opacity=".25"/>'

static func texture(slot: int, tier: int) -> Texture2D:
	var accent: String = COLORS[clampi(tier, 0, 4)]
	var body: String = [SWORD, ARMOR, AMULET][clampi(slot,0,2)]
	return Art.texture(_wrap(body, accent))

static func chest(opened: bool = false) -> Texture2D:
	var lid := LID if not opened else '<g transform="translate(0,-17) rotate(-13 70 60)">' + LID + '</g><path d="M33 59Q70 35 107 59L100 67H36Z" fill="#fff4b1"/>'
	return Art.texture(_wrap(CHEST_BODY + lid, "#ffcb62"))

static func _wrap(body: String, accent: String) -> String:
	return '<svg xmlns="http://www.w3.org/2000/svg" width="192" height="192" viewBox="0 0 140 140"><defs><linearGradient id="wood" x2="0.8" y2="1"><stop stop-color="#e5a464"/><stop offset="1" stop-color="#85512e"/></linearGradient><linearGradient id="gold" x2="0.8" y2="1"><stop stop-color="#fff3ac"/><stop offset=".45" stop-color="#e9b64d"/><stop offset="1" stop-color="#916028"/></linearGradient><linearGradient id="metal" x2="0.8" y2="1"><stop stop-color="#e8f4ff"/><stop offset=".48" stop-color="' + accent + '"/><stop offset="1" stop-color="#394762"/></linearGradient><radialGradient id="glow"><stop stop-color="' + accent + '" stop-opacity=".35"/><stop offset="1" stop-color="' + accent + '" stop-opacity="0"/></radialGradient></defs><circle cx="70" cy="73" r="63" fill="url(#glow)"/><ellipse cx="70" cy="122" rx="44" ry="7" fill="#101825" opacity=".5"/>' + body + '</svg>'
