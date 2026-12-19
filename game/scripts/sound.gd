extends Node
## Tiny offline synthesiser: every sound is generated at start, no files needed.

const RATE := 22050
var _streams = {}
var _players: Array = []
var _amb: AudioStreamPlayer

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for i in 6:
		var p = AudioStreamPlayer.new()
		add_child(p)
		_players.append(p)
	_streams.tap = _tone([880.0], 0.05, 0.25, "sine")
	_streams.pick = _tone([660.0, 990.0], 0.18, 0.3, "sine")
	_streams.chime = _tone([523.0, 659.0, 784.0, 1046.0], 0.6, 0.3, "bell")
	_streams.bell = _tone([1320.0, 1980.0], 0.7, 0.25, "bell")
	_streams.drum = _tone([90.0], 0.25, 0.6, "drum")
	_streams.drum_hi = _tone([180.0], 0.18, 0.5, "drum")
	_streams.water = _noise(0.5, 0.15, true)
	_streams.step = _noise(0.06, 0.12, false)
	_streams.wrong = _tone([220.0, 196.0], 0.25, 0.3, "square")
	_streams.page = _noise(0.15, 0.1, true)
	_streams.door = _tone([140.0, 110.0], 0.2, 0.35, "drum")
	_streams.echo = _tone([440.0], 0.9, 0.3, "echo")
	_streams.coin = _tone([1568.0, 2093.0], 0.15, 0.25, "bell")
	_amb = AudioStreamPlayer.new()
	_amb.stream = _ambience()
	_amb.volume_db = -22.0
	add_child(_amb)

func play(nm: String, pitch := 1.0) -> void:
	if not G.settings.sound or not _streams.has(nm):
		return
	for p in _players:
		if not p.playing:
			p.stream = _streams[nm]
			p.pitch_scale = pitch
			p.play()
			return

func ambience(on: bool) -> void:
	if on and G.settings.sound:
		if not _amb.playing:
			_amb.play()
	else:
		_amb.stop()

func _wav(data: PackedByteArray, loop := false) -> AudioStreamWAV:
	var w = AudioStreamWAV.new()
	w.format = AudioStreamWAV.FORMAT_16_BITS
	w.mix_rate = RATE
	w.data = data
	if loop:
		w.loop_mode = AudioStreamWAV.LOOP_FORWARD
		w.loop_end = data.size() / 2
	return w

func _put(buf: PackedByteArray, i: int, v: float) -> void:
	var x = int(clamp(v, -1.0, 1.0) * 32000.0)
	buf.encode_s16(i * 2, x)

func _tone(freqs: Array, dur: float, vol: float, kind: String) -> AudioStreamWAV:
	var n = int(dur * RATE)
	var buf = PackedByteArray()
	buf.resize(n * 2)
	for i in n:
		var t = float(i) / RATE
		var seg = int(float(i) / n * freqs.size())
		var f: float = freqs[min(seg, freqs.size() - 1)]
		var env = 1.0 - float(i) / n
		var v = 0.0
		match kind:
			"sine":
				v = sin(TAU * f * t) * env
			"bell":
				env = exp(-t * 5.0)
				v = (sin(TAU * f * t) + 0.4 * sin(TAU * f * 2.76 * t)) * env * 0.7
			"drum":
				env = exp(-t * 14.0)
				v = sin(TAU * f * t * (1.0 - t)) * env + (randf() - 0.5) * 0.2 * env
			"square":
				v = (1.0 if sin(TAU * f * t) > 0 else -1.0) * env * 0.4
			"echo":
				env = exp(-t * 3.0)
				v = sin(TAU * f * t) * env * (0.6 + 0.4 * sin(TAU * 6.0 * t))
		_put(buf, i, v * vol)
	return _wav(buf)

func _noise(dur: float, vol: float, soft: bool) -> AudioStreamWAV:
	var n = int(dur * RATE)
	var buf = PackedByteArray()
	buf.resize(n * 2)
	var last = 0.0
	for i in n:
		var env = sin(PI * float(i) / n)
		var r = randf() * 2.0 - 1.0
		if soft:
			last = last * 0.92 + r * 0.08
			r = last * 4.0
		_put(buf, i, r * env * vol)
	return _wav(buf)

func _ambience() -> AudioStreamWAV:
	# soft wind: filtered noise, 4 s seamless-ish loop
	var n = RATE * 4
	var buf = PackedByteArray()
	buf.resize(n * 2)
	var last = 0.0
	for i in n:
		var t = float(i) / n
		last = last * 0.985 + (randf() * 2.0 - 1.0) * 0.015
		var env = 0.6 + 0.4 * sin(TAU * t)
		_put(buf, i, last * 6.0 * env)
	return _wav(buf, true)
