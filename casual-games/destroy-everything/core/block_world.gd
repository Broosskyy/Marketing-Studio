extends RefCounted
# A city made of blocks of one metre. Everything can be broken except the rock at the bottom, and what no longer
# stands on anything falls down. Pure data and rules: no picture, no player (see core/city_fight.gd, ui/city_view.gd).
const W := 144
const H := 40
const D := 144
const LAYER := W*D
const GROUND := 3            # height of the streets
const CHUNK := 16
const AIR := 0
enum { ROAD=1, LINE_Z, LINE_X, ZEBRA_Z, ZEBRA_X, PAVING, GRASS, EARTH, BRICK, BRICK_GREY, CONCRETE, PLASTER, PLASTER_BLUE,
	WINDOW, WINDOW_LIT, STEEL, SHEET, WOOD, TILES, GRAVEL, TRUNK, LEAVES, CRATE, BARREL, SAND, ROCK, BUILT, NEON, VENT, POLE, LAMP }
# How much damage a block takes, by material.
const TOUGH := [0,120,120,120,120,120,110,70,60,90,95,140,75,75,8,8,220,110,45,90,90,60,10,30,18,60,1000000000,65,20,70,80,8]
# Material gained when the player breaks one.
const YIELD := [0,1,1,1,1,1,1,1,1,2,2,3,2,2,1,1,4,3,2,2,1,3,1,4,0,1,0,1,2,3,3,1]
const EDGE := 6
const STREET := 8
const LOT := 23
const LOTS := 4
const SEARCH := 5000

var cells := PackedByteArray()
var hurt := {}               # cell -> damage taken so far
var dirty := {}              # chunks (Vector3i) whose picture is out of date
var chests: Array[Vector3] = []
var parking: Array = []      # [place, direction]
var crossings: Array[Vector3] = []
var spawns: Array[Vector3] = []
var dice := RandomNumberGenerator.new()

static func at(x: int, y: int, z: int) -> int:
	return x+z*W+y*LAYER

static func place(cell: int) -> Vector3i:
	return Vector3i(cell%W,cell/LAYER,(cell%LAYER)/W)

func kind(x: int, y: int, z: int) -> int:
	if x<0 or z<0 or x>=W or z>=D or y>=H: return AIR
	return ROCK if y<0 else cells[x+z*W+y*LAYER]

# Outside the map there is an invisible wall for everybody who walks.
func solid(x: int, y: int, z: int) -> bool:
	if x<0 or z<0 or x>=W or z>=D: return true
	if y>=H: return false
	return y<0 or cells[x+z*W+y*LAYER]!=AIR

func put(x: int, y: int, z: int, what: int) -> void:
	if x<0 or z<0 or y<0 or x>=W or z>=D or y>=H: return
	cells[x+z*W+y*LAYER] = what

# Changes a block during a fight: the pictures of its chunk and of touching chunks must be drawn again.
func change(x: int, y: int, z: int, what: int) -> void:
	put(x,y,z,what)
	hurt.erase(at(x,y,z))
	for dx in ([-1,0] if x%CHUNK==0 else [0,1] if x%CHUNK==CHUNK-1 else [0]):
		for dy in ([-1,0] if y%CHUNK==0 else [0,1] if y%CHUNK==CHUNK-1 else [0]):
			for dz in ([-1,0] if z%CHUNK==0 else [0,1] if z%CHUNK==CHUNK-1 else [0]):
				var c := Vector3i(x/CHUNK+dx,y/CHUNK+dy,z/CHUNK+dz)
				if c.x>=0 and c.y>=0 and c.z>=0 and c.x*CHUNK<W and c.y*CHUNK<H and c.z*CHUNK<D: dirty[c] = true

# Damages a block. Returns its material when it breaks, otherwise 0.
func strike(cell: Vector3i, damage: float) -> int:
	var what := kind(cell.x,cell.y,cell.z)
	if what==AIR or what==ROCK or cell.y<0: return 0
	var id := at(cell.x,cell.y,cell.z)
	var total := float(hurt.get(id,0.0))+damage
	if total<TOUGH[what]:
		hurt[id] = total
		return 0
	change(cell.x,cell.y,cell.z,AIR)
	return what

# Which blocks hang in the air after these were removed? They are taken out and returned as [place, material].
func collapse(gone: Array) -> Array:
	var fallen: Array = []
	var safe := {}
	var step := [LAYER,1,-1,W,-W,-LAYER]
	for from in gone:
		var hole := at(from.x,from.y,from.z)
		for way in step:
			var start: int = hole+way
			if start<LAYER*GROUND or start>=cells.size() or cells[start]==AIR or safe.has(start): continue
			var seen := {start:true}
			var stack := [start]
			var holds := false
			while not stack.is_empty():
				var here: int = stack.pop_back()
				# The search goes down first, so a house that stands is found out within a few steps.
				if here<LAYER*GROUND or safe.has(here) or seen.size()>SEARCH:
					holds = true
					break
				var x := here%W
				var z := (here%LAYER)/W
				for go in step:
					var next: int = here+go
					if next>=cells.size() or (go==1 and x==W-1) or (go==-1 and x==0) or (go==W and z==D-1) or (go==-W and z==0): continue
					if cells[next]!=AIR and not seen.has(next):
						seen[next] = true
						stack.append(next)
			if holds:
				safe.merge(seen)
			else:
				for id in seen:
					var p := place(id)
					fallen.append([p,cells[id]])
					change(p.x,p.y,p.z,AIR)
	return fallen

# First block on a line: {cell, normal, far} or empty.
func ray(from: Vector3, way: Vector3, reach: float) -> Dictionary:
	var cell := Vector3i(from.floor())
	var step := Vector3i(int(signf(way.x)),int(signf(way.y)),int(signf(way.z)))
	var next := Vector3(INF,INF,INF)
	var each := Vector3(INF,INF,INF)
	for i in 3:
		if absf(way[i])>0.000001:
			each[i] = absf(1.0/way[i])
			next[i] = ((float(cell[i])+1.0-from[i]) if way[i]>0.0 else (from[i]-float(cell[i])))*each[i]
	var far := 0.0
	var normal := Vector3i.ZERO
	while far<=reach:
		if kind(cell.x,cell.y,cell.z)!=AIR: return {"cell":cell,"normal":normal,"far":far}
		if cell.y<0 and step.y<=0: return {}
		var axis := 0 if next.x<next.y and next.x<next.z else 1 if next.y<next.z else 2
		far = next[axis]
		next[axis] += each[axis]
		cell[axis] += step[axis]
		normal = Vector3i.ZERO
		normal[axis] = -step[axis]
	return {}

func clear_line(from: Vector3, to: Vector3) -> bool:
	var way := to-from
	return ray(from,way.normalized(),way.length()-0.05).is_empty()

# Is there room for a body standing here?
func room_for(feet: Vector3, half: float, tall: float) -> bool:
	for y in range(floori(feet.y+0.001),floori(feet.y+tall-0.001)+1):
		for z in range(floori(feet.z-half),floori(feet.z+half)+1):
			for x in range(floori(feet.x-half),floori(feet.x+half)+1):
				if solid(x,y,z): return false
	return true

# Height of the ground below a point.
func floor_below(p: Vector3) -> float:
	for y in range(floori(p.y+0.01),-1,-1):
		if solid(floori(p.x),y,floori(p.z)): return float(y+1)
	return 0.0

# ---------------------------------------------------------------- the city
func build(seed_number: int) -> void:
	dice.seed = seed_number
	cells.resize(W*H*D)
	cells.fill(AIR)
	hurt.clear(); dirty.clear(); chests.clear(); parking.clear(); crossings.clear(); spawns.clear()
	var pitch := STREET+LOT
	for z in D:
		for x in W:
			var top := GRASS
			var sx := x-EDGE
			var sz := z-EDGE
			var inside := sx>=0 and sz>=0 and sx<LOTS*pitch+STREET and sz<LOTS*pitch+STREET
			if not inside:
				top = SAND if mini(mini(x,z),mini(W-1-x,D-1-z))<EDGE-1 else PAVING
			else:
				var rx := sx%pitch
				var rz := sz%pitch
				if rx<STREET and rz<STREET: top = ROAD
				elif rx<STREET:
					top = ZEBRA_Z if rz in [STREET,pitch-1] and rx>0 and rx<STREET-1 else LINE_Z if rx==STREET/2-1 else ROAD
				elif rz<STREET:
					top = ZEBRA_X if rx in [STREET,pitch-1] and rz>0 and rz<STREET-1 else LINE_X if rz==STREET/2-1 else ROAD
				elif rx<STREET+2 or rz<STREET+2 or rx>=pitch-2 or rz>=pitch-2: top = PAVING
			put(x,0,z,ROCK)
			put(x,1,z,EARTH)
			put(x,2,z,top)
	for i in LOTS+1:
		for j in LOTS+1: crossings.append(Vector3(EDGE+i*pitch+4,GROUND,EDGE+j*pitch+4))
	# Every kind of lot at least once, the rest by chance.
	var lots := ["tower","tower","tower","office","office","house","house","house","shop","shop","park","park","parking","site","station","hall"]
	for i in range(lots.size()-1,0,-1):
		var j := dice.randi_range(0,i)
		var keep: String = lots[i]
		lots[i] = lots[j]
		lots[j] = keep
	for i in lots.size():
		_lot(lots[i],EDGE+STREET+(i%LOTS)*pitch+2,EDGE+STREET+(i/LOTS)*pitch+2,LOT-4)
	_street_things(pitch)
	for c in crossings: spawns.append(c)

func _box(x0: int, y0: int, z0: int, w: int, h: int, d: int, what: int) -> void:
	for y in range(y0,y0+h):
		for z in range(z0,z0+d):
			for x in range(x0,x0+w): put(x,y,z,what)

func _lot(what: String, x: int, z: int, n: int) -> void:
	match what:
		"tower":
			var w := dice.randi_range(12,15)
			var d := dice.randi_range(12,15)
			_house(x+(n-w)/2,z+(n-d)/2,w,d,dice.randi_range(6,8),[CONCRETE,PLASTER_BLUE,CONCRETE][dice.randi_range(0,2)],2)
		"office": _house(x+1,z+2,n-2,n-5,dice.randi_range(4,5),[BRICK_GREY,PLASTER,CONCRETE][dice.randi_range(0,2)],3)
		"house":
			_house(x,z,9,11,dice.randi_range(3,4),BRICK,3)
			_house(x+10,z+4,9,12,dice.randi_range(2,3),[PLASTER,BRICK_GREY,PLASTER_BLUE][dice.randi_range(0,2)],3)
			_tree(x+14,z+1)
		"shop":
			_house(x+1,z+3,n-2,n-6,1,PLASTER,2)
			_box(x+2,GROUND+3,z+1,n-4,1,2,SHEET)
			_box(x+5,GROUND+4,z+2,n-10,2,1,NEON)
			for i in 4: _box(x+4+i*3,GROUND,z+8,1,2,4,[CRATE,WOOD][i%2])
		"hall":
			_shell(x+1,z+1,n-2,n-2,7,SHEET)
			for i in 7:
				var cx := x+3+dice.randi_range(0,n-8)
				var cz := z+4+dice.randi_range(0,n-9)
				_box(cx,GROUND,cz,2,dice.randi_range(1,3),2,CRATE)
			chests.append(Vector3(x+n/2+0.5,GROUND,z+n/2+0.5))
			_box(x+n/2,GROUND,z+n/2,1,4,1,AIR)
		"park":
			for i in [0,1,2,3,5,6,7,8]:
				_tree(x+2+(i%3)*7+dice.randi_range(0,1),z+2+(i/3)*7+dice.randi_range(0,1))
			for i in n:
				put(x+i,2,z+n/2+1,PAVING)
				put(x+n/2+1,2,z+i,PAVING)
			chests.append(Vector3(x+n/2+1.5,GROUND,z+n/2+1.5))
		"parking":
			_box(x,2,z,n,1,n,ROAD)
			for i in 5:
				if i in [0,2,4]: parking.append([Vector3(x+3+i*3.4,GROUND,z+4),0.0])
				if i in [1,3]: parking.append([Vector3(x+3+i*3.4,GROUND,z+n-4),PI])
		"site":
			# A steel frame with a few floors and planks.
			_box(x,2,z,n,1,n,EARTH)
			for level in 5:
				var y := GROUND+level*4
				for i in 3:
					for j in 3: _box(x+2+i*7,y,z+2+j*7,1,4,1,STEEL)
				for i in 3:
					_box(x+2,y+3,z+2+i*7,15,1,1,STEEL)
					_box(x+2+i*7,y+3,z+2,1,1,15,STEEL)
				if level<4: _box(x+3,y+3,z+3,13 if level%2==0 else 6,1,13 if level%2==1 else 6,WOOD)
				_steps(x+9,y,z+3 if level%2==0 else z+11,level%2==0)
			chests.append(Vector3(x+5.5,GROUND+16,z+5.5))
			_box(x+13,GROUND,z,3,2,2,CRATE)
		"station":
			_box(x,2,z,n,1,n,ROAD)
			_house(x+4,z+12,12,7,1,PLASTER_BLUE,2)
			for i in 2:
				for j in 2: _box(x+4+i*10,GROUND,z+2+j*6,1,4,1,STEEL)
			_box(x+2,GROUND+4,z,15,1,10,SHEET)
			for i in 3:
				_box(x+6+i*3,GROUND,z+4,1,2,1,BARREL)
			_box(x+1,GROUND,z+16,2,2,2,BARREL)
			parking.append([Vector3(x+16,GROUND,z+5),0.0])

func _tree(x: int, z: int) -> void:
	var tall := dice.randi_range(5,7)
	for y in range(GROUND+tall-2,GROUND+tall+3):
		var r := 1 if y>=GROUND+tall+1 else 2
		for dx in range(-r,r+1):
			for dz in range(-r,r+1):
				var out := absi(dx)+absi(dz)
				if out<=r or (out==3 and dice.randf()<0.8):
					if kind(x+dx,y,z+dz)==AIR: put(x+dx,y,z+dz,LEAVES)
	_box(x,GROUND,z,1,tall,1,TRUNK)
	put(x,2,z,EARTH)

# Stairs of four steps with room above them, along x.
func _steps(x: int, y: int, z: int, up: bool) -> void:
	for i in 4:
		var at_x := x+i if up else x+3-i
		_box(at_x,y,z,1,i+1,2,WOOD)
		_box(at_x,y+i+1,z,1,3,2,AIR)

func _shell(x: int, z: int, w: int, d: int, tall: int, wall: int) -> void:
	_box(x,2,z,w,1,d,CONCRETE)
	for y in range(GROUND,GROUND+tall):
		for i in w:
			put(x+i,y,z,wall)
			put(x+i,y,z+d-1,wall)
		for i in d:
			put(x,y,z+i,wall)
			put(x+w-1,y,z+i,wall)
	_box(x,GROUND+tall,z,w,1,d,STEEL)
	for i in range(3,w-3,4): _box(x+i,GROUND+tall,z+2,2,1,d-4,WINDOW)
	_box(x+w/2-2,GROUND,z,4,4,1,AIR)
	_box(x+w/2-1,GROUND,z+d-1,2,3,1,AIR)
	_box(x+w/2-1,GROUND+tall-1,z+d/2,1,1,1,STEEL)

func _house(x: int, z: int, w: int, d: int, floors: int, wall: int, window_step: int) -> void:
	var ground_floor := TILES if floors!=2 else WOOD
	_box(x,2,z,w,1,d,ground_floor)
	for level in floors:
		var y := GROUND+level*4
		for i in w:
			for side_z in [z,z+d-1]: _wall(x+i,y,side_z,i,w,wall,window_step,level)
		for i in d:
			for side_x in [x,x+w-1]: _wall(side_x,y,z+i,i,d,wall,window_step,level)
		_box(x+1,y+3,z+1,w-2,1,d-2,GRAVEL if level==floors-1 else WOOD)
		# A wall through the middle with an opening, and things in the rooms.
		if d>=10:
			for i in range(1,w-1):
				if i!=w/2 and i!=w/2-1: _box(x+i,y,z+d/2+1,1,3,1,PLASTER)
		for i in 2+int(w>11):
			var cx := x+1+dice.randi_range(0,w-3)
			var cz := z+d-2-dice.randi_range(0,1)
			if dice.randf()<0.8: _box(cx,y,cz,1,dice.randi_range(1,2),1,CRATE if dice.randf()<0.6 else WOOD)
	for level in floors:
		_steps(x+1 if level%2==0 else x+w-5,GROUND+level*4,z+1,level%2==0)
	# Doors at the front and at the back.
	_box(x+w/2-1,GROUND,z,2,3,1,AIR)
	_box(x+w/2-1,GROUND,z+d-1,2,3,2,AIR)
	_box(x+w/2-1,GROUND,z+d-3,2,2,2,AIR)
	var roof := GROUND+floors*4
	for i in w:
		put(x+i,roof,z,wall)
		put(x+i,roof,z+d-1,wall)
	for i in d:
		put(x,roof,z+i,wall)
		put(x+w-1,roof,z+i,wall)
	if floors>=3:
		_box(x+w-4,roof,z+d-4,2,1,2,VENT)
		if w>10: _box(x+w-7,roof,z+d-4,2,1,2,VENT)
		# A sign down the front, one block out of the wall.
		_box(x+w-2,GROUND+4,z-1,1,floors*4-7,1,NEON)
		_box(x+2,roof,z+d-4,1,2,1,STEEL)
	chests.append(Vector3(x+w/2+0.5,roof,z+d/2+0.5))
	var inside := GROUND+4*(floors/2)
	if floors>1:
		_box(x+w-3,inside,z+d/2+2,1,2,1,AIR)
		chests.append(Vector3(x+w-2.5,inside,z+d/2+2.5))

func _wall(x: int, y: int, z: int, i: int, length: int, wall: int, window_step: int, level: int) -> void:
	for h in 4:
		var what := wall
		if h in [1,2] and i>0 and i<length-1 and i%window_step!=0 and (level>0 or h==1 or window_step==2):
			what = WINDOW_LIT if (x*7+y*13+z*5)%9==0 else WINDOW
		if h==3 and level>0 and wall!=CONCRETE: what = CONCRETE
		put(x,y+h,z,what)

func _street_things(pitch: int) -> void:
	for i in LOTS:
		for j in LOTS+1:
			# Parked cars at the kerb, barriers, barrels, lamps made of steel.
			var along := EDGE+STREET+i*pitch
			var across := EDGE+j*pitch
			if dice.randf()<0.42: parking.append([Vector3(along+dice.randi_range(5,17),GROUND,across+1.6),PI*0.5])
			if dice.randf()<0.42: parking.append([Vector3(across+1.6,GROUND,along+dice.randi_range(5,17)),0.0])
			for k in 2:
				if j<LOTS:
					_lamp(along+4+k*14,across+STREET,0,-1)
					_lamp(across+STREET,along+4+k*14,-1,0)
			if dice.randf()<0.35:
				var bx := along+dice.randi_range(4,18)
				_box(bx,GROUND,across+5,2,1,1,CONCRETE)
				if dice.randf()<0.5: put(bx+3,GROUND,across+6,BARREL)

func _lamp(x: int, z: int, dx: int, dz: int) -> void:
	if kind(x,GROUND,z)!=AIR or kind(x,GROUND+5,z)!=AIR: return
	_box(x,GROUND,z,1,5,1,POLE)
	put(x+dx,GROUND+4,z+dz,LAMP)
