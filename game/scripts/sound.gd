extends Node
## Two independent ambience channels. One-shots never prevent a dialogue sound.
var _streams = {}
var _players:Array=[]
var bed:AudioStreamPlayer
var melody:AudioStreamPlayer
var last=""
var mode="title"
var fade:Tween
var elapsed=0.0
var step_at=0
var fx={"tap":"tap","pick":"chime","chime":"chime","bell":"shimshalTune","drum":"dafHit","drum_hi":"dafHit","water":"water","step":"footsteps","wrong":"thud","page":"rustle","door":"creak","echo":"shimshalTune","coin":"blip","pour":"pour","weave":"weave","fire":"whoosh_fire_lighting","sheep":"baa","row":"row"}
func _ready()->void:
	if DisplayServer.get_name()=="headless" or (OS.has_feature("editor") and "--shots" in OS.get_cmdline_user_args()):
		set_process(false)
		return
	for i in 8:
		var p=AudioStreamPlayer.new()
		add_child(p)
		_players.append(p)
	for key in fx:
		_streams[key]=load("res://assets/music/sfx_%s.mp3"%fx[key])
	bed=AudioStreamPlayer.new()
	melody=AudioStreamPlayer.new()
	add_child(bed)
	add_child(melody)

func play(nm:String,pitch:=1.0)->void:
	if not G.settings.sound or not _streams.has(nm):return
	if nm=="step":
		if Time.get_ticks_msec()-step_at<415:return
		step_at=Time.get_ticks_msec()
	for p in _players:
		if p.playing:continue
		p.stream=_streams[nm]
		p.volume_db={"tap":-9,"step":-19,"page":-13,"door":-10,"water":-8}.get(nm,-4)
		p.pitch_scale=pitch*(1.3 if nm=="drum_hi" else 1.0)
		p.play()
		return

func ambience(on:bool)->void:
	scene("game" if on else "title")

func scene(m:String)->void:
	mode=m
	sync()

func _loop(p:AudioStreamPlayer,key:String,vol:float)->void:
	if key=="":
		p.stop()
		return
	var a=load("res://assets/music/"+key+".mp3") as AudioStreamMP3
	if a!=p.stream or not p.playing:
		a.loop=true
		p.stream=a
		p.volume_db=-36
		p.play()
	fade.tween_property(p,"volume_db",vol,1.4)

func sync()->void:
	if not is_instance_valid(bed):return
	var snd="ambience_day_wind_birds"
	var music="music_calm_village_day"
	var vol=-14
	if mode=="festival":
		music="music_newroz_dance_halparke"
		vol=-8
	elif mode=="game" and not G.s.is_empty():
		var w=get_tree().get_first_node_in_group("world")
		if w and w.zone.get("kind","")=="village" and w.fire_at!=Vector2.INF:
			# Newroz evening: the bonfire crackles and the halparke plays
			snd="ambience_night_fire_crickets"
			music="music_newroz_dance_halparke"
			vol=-11
		elif G.is_night():
			snd="ambience_night_fire_crickets"
			music=""
		elif G.s.zone.kind=="trail":
			snd="ambience_spring_water"
		if music!="music_newroz_dance_halparke":vol=-20
	if not G.settings.sound:snd=""
	if not G.settings.sound or not G.settings.music:music=""
	var key=snd+music+mode
	if last==key:return
	last=key
	if fade:fade.kill()
	fade=create_tween().set_parallel()
	fade.tween_interval(1.42)
	_loop(bed,snd,-12 if mode=="game" else -20)
	_loop(melody,music,vol)
func _process(delta:float)->void:
	elapsed+=delta
	if elapsed>1.0:
		elapsed=0
		sync()

func stop_all()->void:
	set_process(false)
	if fade:fade.kill()
	for p in get_children():
		p.stop()
		p.stream=null
