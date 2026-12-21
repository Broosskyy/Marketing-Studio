extends CharacterBody3D
const U=Vector3.UP
@onready var cam=$Camera
@onready var rig=$Rig
var yaw=0.0
var pitch=-.126
var zoom=4.35
var sensitivity=1.0
var shoulder=false
var side=1
var offset=.0
var shooting=0.0
var aiming=false
var stamina=100.0
var health=100.0
var dodge=0.0
var slide=0.0
var boost=Vector3.ZERO
var carrying=null
var target=null
var enabled=false
var grace=0.0
var exhausted=false
var zoom_gesture=false
var jump_buffer=0.0
var crouch=0.0
var lens=SphereShape3D.new()
var distance=4.35
var mantling=0.0
var origin=Vector3.ZERO
var landing=Vector3.ZERO
var bindings={
	"fire":[0,-1],"map":[KEY_M,-1],"left":[KEY_A,-1],"right":[KEY_D,-1],"up":[KEY_W,-1],"down":[KEY_S,-1],
	"jump":[KEY_SPACE,JOY_BUTTON_A],"sprint":[KEY_SHIFT,JOY_BUTTON_LEFT_STICK],
	"dodge":[KEY_ALT,JOY_BUTTON_B],"slide":[KEY_CTRL,JOY_BUTTON_RIGHT_SHOULDER],
	"shoulder":[KEY_V,JOY_BUTTON_DPAD_UP],"swap":[KEY_C,JOY_BUTTON_DPAD_DOWN],
	"focus":[KEY_F,-1],"stick_press":[0,JOY_BUTTON_RIGHT_STICK],"use":[KEY_E,JOY_BUTTON_X],
	"weapon":[KEY_Q,JOY_BUTTON_Y],"pulse":[KEY_1,JOY_BUTTON_LEFT_SHOULDER],
	"repair":[KEY_2,JOY_BUTTON_DPAD_LEFT],"bag":[KEY_TAB,JOY_BUTTON_BACK],
	"pause":[KEY_ESCAPE,JOY_BUTTON_START],"throw":[KEY_G,JOY_BUTTON_DPAD_RIGHT]
}

func _ready():
	lens.radius=.18
	for key in bindings:
		InputMap.add_action(key)
		var event=InputEventKey.new()
		event.physical_keycode=bindings[key][0]
		if bindings[key][0]!=0: InputMap.action_add_event(key,event)
		if bindings[key][1]>=0:
			var pad=InputEventJoypadButton.new()
			pad.button_index=bindings[key][1]
			InputMap.action_add_event(key,pad)
	for i in 4:
		var motion=InputEventJoypadMotion.new()
		motion.axis=i/2
		motion.axis_value=i%2*2-1
		InputMap.action_add_event(["left","right","up","down"][i],motion)
	cam.position=Vector3(0,2.25,4)
	cam.rotation.x=pitch

func _input(e):
	if not enabled: return
	if OS.has_feature("web") and e is InputEventMouseButton and e.pressed and e.button_index==MOUSE_BUTTON_LEFT and not DisplayServer.is_touchscreen_available():
		if Input.mouse_mode!=Input.MOUSE_MODE_CAPTURED: Input.mouse_mode=Input.MOUSE_MODE_CAPTURED
	if e is InputEventMouseMotion:
		yaw-=e.relative.x*.0024*sensitivity
		pitch=clampf(pitch-e.relative.y*.0024*sensitivity,-1.23,.99)
	if e is InputEventMouseButton and e.pressed:
		if e.button_index==MOUSE_BUTTON_WHEEL_UP: zoom=maxf(1.05,zoom*.875)
		if e.button_index==MOUSE_BUTTON_WHEEL_DOWN: zoom=minf(11,zoom/.875)

func ray(a,b,mask=1):
	return get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,mask,[get_rid()]))

func vault(dir):
	if dir==Vector3.ZERO or carrying: return false
	var foot=global_position
	var test=foot+dir*1.12
	if not ray(foot+U*.54,test+U*.54): return false
	var top=ray(test+U*1.64,test+U*.45)
	if top.is_empty() or top.normal.y<.8: return false
	if ray(foot+U*1.8,foot+U*3) or ray(top.position+U*.12,top.position+U*1.96): return false
	origin=foot
	landing=top.position+U*.04
	mantling=.36
	return true

func _physics_process(dt):
	if not enabled:
		rig.update(dt,0,true,0,false,0,false)
		return
	var stick=Vector2(Input.get_joy_axis(0,JOY_AXIS_RIGHT_X),Input.get_joy_axis(0,JOY_AXIS_RIGHT_Y))
	if stick.length()>.16 and not Input.is_joy_button_pressed(0,JOY_BUTTON_RIGHT_STICK):
		yaw-=stick.x*dt*3.35*sensitivity
		pitch=clampf(pitch-stick.y*dt*2.7*sensitivity,-1.23,.99)
	if Input.is_action_just_pressed("stick_press"): zoom_gesture=false
	if Input.is_action_pressed("stick_press") and abs(stick.y)>.18:
		zoom_gesture=true
		zoom=clampf(zoom+stick.y*dt*6,1.05,11)
	if Input.is_action_just_pressed("shoulder"): shoulder=not shoulder
	if Input.is_action_just_pressed("swap"): side*=-1
	if is_instance_valid(target):
		var diff=target.global_position+U*.79-(global_position+U*1.5)
		if diff.length()>32: target=null
		else:
			yaw=lerp_angle(yaw,atan2(-diff.x,-diff.z),1-exp(-16*dt))
			pitch=lerpf(pitch,asin(diff.normalized().y),1-exp(-16*dt))
	shooting=maxf(0,shooting-dt)
	aiming=shooting>0 or Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT) or Input.get_joy_axis(0,JOY_AXIS_TRIGGER_LEFT)>.4 or is_instance_valid(target)
	var axis=Input.get_vector("left","right","up","down",.16)
	var dir=Vector3(axis.x,0,axis.y).rotated(U,yaw)
	advance(dt,dir)
	camera_step(dt)

func advance(dt,dir):
	var grounded=is_on_floor()
	grace=.11 if grounded else maxf(0,grace-dt)
	jump_buffer=.14 if Input.is_action_just_pressed("jump") else maxf(0,jump_buffer-dt)
	if stamina<=0: exhausted=true
	if stamina>=22: exhausted=false
	var run=Input.is_action_pressed("sprint") and not exhausted and not carrying and not aiming and dir.length()>.1
	var speed=9.0 if run else (3.4 if aiming or carrying else 5.5)
	dodge=maxf(0,dodge-dt)
	slide=maxf(0,slide-dt)
	if mantling>0:
		mantling=maxf(0,mantling-dt)
		var t=1-mantling/.36
		var goal=origin.lerp(landing,t)+U*sin(t*PI)*.64
		move_and_collide(goal-global_position)
		velocity=Vector3.ZERO
	elif jump_buffer>0 and grace>0 and stamina>=10 and not carrying:
		grace=0
		jump_buffer=0
		stamina-=10
		slide=0
		if not vault(dir): velocity.y=7.65
	elif grounded and not carrying and stamina>=20 and dodge+slide<=0:
		if Input.is_action_just_pressed("dodge"):
			boost=dir.normalized() if dir.length()>.1 else -rig.basis.z
			dodge=.29
			stamina-=20
		elif Input.is_action_just_pressed("slide") and dir.length()>.1:
			boost=dir.normalized()
			slide=.62
			stamina-=20
	if mantling<=0:
		var horizontal=Vector3(velocity.x,0,velocity.z).move_toward(dir*speed,dt*(44 if grounded else 16))
		if slide>0: horizontal=boost*(3+slide*14)
		if dodge>0: horizontal=boost*13
		velocity=horizontal+U*(velocity.y-22*dt)
		move_and_slide()
	stamina=clampf(stamina+dt*(-13 if run else (0 if slide+dodge>0 else 17)),0,100)
	var turn=yaw if aiming else atan2(-dir.x,-dir.z)
	if aiming or dir.length()>.05: rig.rotation.y=lerp_angle(rig.rotation.y,turn,1-exp(-18*dt))
	crouch=lerpf(crouch,1 if slide+dodge>0 else 0,1-exp(-21*dt))
	$Hull.shape.height=1.8-crouch*.68
	$Hull.position.y=$Hull.shape.height*.5
	rig.update(dt,Vector2(velocity.x,velocity.z).length(),is_on_floor() and mantling<=0,crouch,aiming,pitch,carrying!=null)

func camera_step(dt):
	var blend=1-exp(-13*dt)
	offset=lerpf(offset,(.63 if aiming or shoulder else .49)*side,blend)
	distance=lerpf(distance,2.04 if aiming else zoom,blend)
	cam.fov=lerpf(cam.fov,48 if aiming else 62,blend)
	cam.rotation=Vector3(pitch,yaw,0)
	var pivot=global_position+U*(1.46-crouch*.36)
	var query=PhysicsShapeQueryParameters3D.new()
	query.shape=lens
	query.transform=Transform3D(Basis.IDENTITY,pivot)
	query.motion=cam.basis.z*distance+cam.basis.x*offset
	query.collision_mask=1
	var fraction=get_world_3d().direct_space_state.cast_motion(query)[0]
	cam.global_position=pivot+query.motion*fraction
	if is_instance_valid(target):
		var focus_point=target.global_position+Vector3.UP*(1.04 if target.ranged else .74)
		if cam.global_position.distance_squared_to(focus_point)>.01: cam.look_at(focus_point)
	rig.visible=fraction*distance>.48
