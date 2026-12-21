extends Node
var random=RandomNumberGenerator.new()
var clips={}
var channels=[]
var index=0
var step=0.0

func _ready():
	if DisplayServer.get_name()=="headless" or AudioServer.get_driver_name()=="Dummy": return
	random.seed=458
	for pair in [["shore",5.0],["step",.13],["shot",.235],["arc",.49],["chime",.38],["hit",.16]]:
		clips[pair[0]]=make(pair[0],pair[1])
	for i in 8:
		var player=AudioStreamPlayer.new()
		add_child(player)
		channels.append(player)
	var ambient=AudioStreamPlayer.new()
	add_child(ambient)
	ambient.stream=clips.shore
	ambient.play()

func make(kind,seconds):
	var stream=AudioStreamWAV.new()
	var rate=16000
	var pcm=PackedByteArray()
	var size=int(rate*seconds)
	pcm.resize(size*2)
	var low=0.0
	for i in size:
		var t=float(i)/rate
		var u=t/seconds
		var noise=random.randf_range(-1,1)
		low=lerpf(low,noise,.13)
		var sample=0.0
		match kind:
			"shore":
				sample=low*(.102+.05*sin(TAU*u*2))+.008*sin(TAU*74*t)
				for start in [1.32,1.56,3.8]:
					var q=t-start
					if q>0 and q<.14: sample+=.014*sin(TAU*(1650*q+1700*q*q))*sin(q/.14*PI)
			"step": sample=(low*.37+.08*noise)*exp(-t*29)
			"shot": sample=(.37*noise+.45*sin(TAU*(151*t-333*t*t)))*exp(-t*21)
			"arc": sample=(.24*sin(TAU*(780*t-739*t*t))+.24*low)*exp(-t*8)
			"chime": sample=.16*sin(TAU*t*(688 if t<.138 else 1032))*exp(-t*9)
			"hit": sample=(.33*sin(TAU*t*81)+.66*low)*exp(-t*21)
		pcm.encode_s16(i*2,int(sample*32700*minf(1,t*900)*minf(1,(seconds-t)*200)))
	stream.format=AudioStreamWAV.FORMAT_16_BITS
	stream.mix_rate=rate
	stream.data=pcm
	if kind=="shore":
		stream.loop_mode=AudioStreamWAV.LOOP_FORWARD
		stream.loop_end=size
	return stream

func play_fx(key):
	if channels.is_empty(): return
	var channel=channels[index]
	index=(index+1)%channels.size()
	channel.stream=clips[key]
	channel.pitch_scale=random.randf_range(.92,1.08)
	channel.play()

func walk(dt,hero):
	step-=dt
	if hero.is_on_floor() and hero.velocity.length()>1 and step<=0:
		play_fx("step")
		step=.315 if hero.velocity.length()<6 else .225

func _exit_tree():
	for player in get_children():
		player.stop()
		player.stream=null
