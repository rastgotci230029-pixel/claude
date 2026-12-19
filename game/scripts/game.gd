extends Node
## Save state, clock, needs, inventory ledger, story facts. UI never mutates `s` directly
## except through these functions.

signal changed            # any HUD-visible change
signal toast(text: String)
signal note_added(text: String)

const SCHEMA := 1
const MIN_PER_SEC := 0.8   # 75 real seconds per game hour
const MAX_SLOTS := 16
const MAX_KG := 12000

var s: Dictionary = {}
var slot = 0
var paused_count = 0
var _accum = 0.0
var _autosave_t = 0.0
var playing = false
var rescues=0
var settings = {"music":true,"guide":true,"difficulty": "journey", "text_scale": 1.0, "sound": true, "vibrate": true, "reduced_motion": false}

func _ready() -> void:
	_load_settings()
	process_mode = Node.PROCESS_MODE_ALWAYS

# ---------------------------------------------------------------- lifecycle
func new_game(name: String, gender: String) -> void:
	if has_save():
		archive_save()
	playing=true
	paused_count=0
	_accum=0.0
	_autosave_t=0.0
	s = {
		"store":{}, "memories":[], "garden":{}, "echoes":{}, "crafted":{}, "tracking":"",
		"schema": SCHEMA, "name": name, "gender": gender,
		"zone": {"kind": "interior", "id": "V01", "sub": "home"},
		"pos": [3, 4], "last_safe": {"v": "V01", "sub": "home", "pos": [3, 4]},
		"minutes": 7 * 60, "needs": {"food": 80.0, "water": 85.0, "rest": 90.0, "warmth": 85.0},
		"coins": 0, "bag": [], "water": 0, "next_uid": 1,
		"facts": {}, "cases": {}, "case_order": [], "stories": {}, "journeys": {},
		"trust": {}, "trust_reasons": {}, "walked": {}, "discovered": {"V01": true},
		"picked": {}, "notes": [], "journal": [], "shifts": {}, "ending": "",
		"piece": "satchel", "seen_villages": {}, "cat_suppers": 0, "suppers": {},
		"upgrades": {}, "equipped": {}, "letters": [], "seed": randi() % 100000,
	}
	save_game()

func archive_save()->void:
	for suffix in ["",".bak"]:
		var raw=FileAccess.get_file_as_string(_path(0)+suffix) if FileAccess.file_exists(_path(0)+suffix) else ""
		var value=JSON.parse_string(raw) if raw!="" else null
		if typeof(value)==TYPE_DICTIONARY and value.has("name"):
			var file=FileAccess.open(_path(1),FileAccess.WRITE)
			if file:
				file.store_string(raw)
				file.close()
			return

func switch_slot()->bool:
	if not FileAccess.file_exists(_path(1)):return false
	var val=JSON.parse_string(FileAccess.get_file_as_string(_path(1)))
	if typeof(val)!=TYPE_DICTIONARY or not val.has("name"):return false
	save_game()
	archive_save()
	s=_migrate(val)
	save_game()
	return true

func has_save(sl: int = -1) -> bool:
	if sl < 0:
		sl = slot
	return FileAccess.file_exists(_path(sl)) or FileAccess.file_exists(_path(sl) + ".bak")

func _path(sl: int) -> String:
	return "user://rechelek_save_%d.json" % sl

func save_game() -> void:
	if s.is_empty():
		return
	var txt = JSON.stringify(s)
	var p = _path(slot)
	var tmp = p + ".tmp"
	var f = FileAccess.open(tmp, FileAccess.WRITE)
	if f == null:
		return
	f.store_string(txt)
	f.close()
	var check = JSON.parse_string(FileAccess.get_file_as_string(tmp))
	if typeof(check) != TYPE_DICTIONARY or check.get("schema", 0) != SCHEMA:
		return
	var da = DirAccess.open("user://")
	if FileAccess.file_exists(p):
		da.rename(p.get_file(), (p + ".bak").get_file())
	da.rename(tmp.get_file(), p.get_file())

func load_game(sl: int = -1) -> bool:
	if sl >= 0:
		slot = sl
	for p in [_path(slot), _path(slot) + ".bak"]:
		if FileAccess.file_exists(p):
			var d = JSON.parse_string(FileAccess.get_file_as_string(p))
			if typeof(d) == TYPE_DICTIONARY and int(d.get("schema", 0)) <= SCHEMA and d.has("name"):
				s = _migrate(d)
				playing=true
				paused_count=0
				return true
	return false

func _migrate(d: Dictionary) -> Dictionary:
	# schema 1 is current; ensure newer keys exist for older partial saves
	for k in ["letters", "upgrades", "equipped", "suppers", "seen_villages"]:
		if not d.has(k):
			d[k] = {} if k != "letters" else []
	for k in ["store","garden","echoes","crafted"]:
		if not d.has(k):d[k]={}
	if not d.has("memories"):d.memories=[]
	if not d.has("tracking"):d.tracking=""
	return d

func _load_settings() -> void:
	if FileAccess.file_exists("user://settings.json"):
		var d = JSON.parse_string(FileAccess.get_file_as_string("user://settings.json"))
		if typeof(d) == TYPE_DICTIONARY:
			settings.merge(d, true)

func save_settings() -> void:
	var f = FileAccess.open("user://settings.json", FileAccess.WRITE)
	f.store_string(JSON.stringify(settings))

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_PAUSED or what == NOTIFICATION_WM_CLOSE_REQUEST or what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		save_game()

# ---------------------------------------------------------------- clock
func pause() -> void:
	paused_count += 1

func unpause() -> void:
	paused_count = max(0, paused_count - 1)

func _process(delta: float) -> void:
	if not playing or s.is_empty() or paused_count > 0:
		return
	_autosave_t += delta
	if _autosave_t > 35.0:
		_autosave_t=0.0
		save_game()
	if s.zone.kind == "trail":
		return
	_accum += delta * MIN_PER_SEC
	if _accum >= 1.0:
		var m = int(_accum)
		_accum -= m
		advance(m, false)

func day() -> int:
	return int(s.minutes / 1440) + 1

func hour() -> float:
	return fmod(s.minutes, 1440) / 60.0

func clock_text() -> String:
	var m: int = int(s.minutes) % 1440
	return "%s:%s" % [D.kn("%02d" % (m / 60)), D.kn("%02d" % (m % 60))]

func season() -> String:
	return ["بەهار", "هاوین", "پاییز", "زستان"][int((day() - 1) / 7) % 4]

func weather() -> String:
	var r = (day() * 7919 + int(s.seed)) % 10
	var se = season()
	if se == "زستان" and r < 4:
		return "snow"
	if se in ["بەهار", "پاییز"] and r < 3:
		return "rain"
	return "clear"

func weather_text() -> String:
	return {"snow": "بەفر", "rain": "باران", "clear": "ئاسمانی ساو"}[weather()]

func is_night() -> bool:
	var h = hour()
	return h < 5.5 or h >= 20.0

func daylight() -> float:
	var h = hour()
	if h < 5.0 or h > 21.0:
		return 0.0
	if h < 7.0:
		return (h - 5.0) / 2.0
	if h > 19.0:
		return (21.0 - h) / 2.0
	return 1.0

func drain_mult() -> float:
	return {"story": 0.5, "journey": 1.0, "hard": 1.35}[settings.difficulty]

## Advance simulated minutes. `exposed`/`cold` describe the terrain for this segment.
func advance(m: int, exposed := false, cold := false, sleeping := false) -> void:
	if m <= 0:
		return
	var h = m / 60.0
	var mult = drain_mult()
	var n: Dictionary = s.needs
	if sleeping:
		n.food -= 1.0 * h * mult
		n.water -= 1.0 * h * mult
	else:
		n.food -= 3.0 * h * mult
		n.water -= 4.0 * h * mult
		var rest_loss = 3.0
		if exposed:
			rest_loss += 1.0 if has("walking_staff") else 2.0
			if fact("rose")=="bridge":rest_loss-=0.75
			if has("klash"):
				rest_loss -= 0.5
		n.rest -= rest_loss * h * mult
		if season() == "هاوین" and exposed:
			n.water -= 2.0 * h * mult
	if cold or weather() == "snow":
		n.warmth -= (2.0 if has("cloak") else (4.0 if has("wool_socks") or has("blanket") else 8.0)) * h * mult
	elif s.zone.kind == "interior":
		n.warmth += 20.0 * h
	else:
		n.warmth += 4.0 * h
	for k in n:
		n[k] = clamp(n[k], 0.0, 100.0)
	s.minutes += m
	changed.emit()
	_check_collapse()

func _check_collapse() -> void:
	for k in s.needs:
		if s.needs[k] <= 0.0:
			_rescue(k)
			return

var _rescuing = false
func _rescue(_k: String) -> void:
	if _rescuing:
		return
	_rescuing = true
	rescues+=1
	for k in s.needs:
		s.needs[k] = max(s.needs[k], 35.0)
	var lost = 0
	if settings.difficulty != "story":
		lost = min(2, s.coins)
		s.coins -= lost
	var safe: Dictionary = s.last_safe
	s.zone = {"kind": "interior" if safe.sub != "" else "village", "id": safe.v, "sub": safe.sub}
	s.pos = safe.pos
	var hh = hour()
	var to_morning = (30.0 - hh) if hh > 6 else (6.0 - hh)
	s.minutes += int(min(to_morning, 2.0) * 60)
	var msg = "ماندوویی زاڵ بوو. خەڵکی دڵسۆز تۆیان گەیاندە شوێنێکی سەلامەت."
	if lost > 0:
		msg += " %s پارەی ورد لە گیرفانت کەوت." % D.kn(lost)
	add_note(msg)
	save_game()
	_rescuing = false
	get_tree().call_group("world", "reload_zone")

# ---------------------------------------------------------------- inventory
func count(k: String) -> int:
	var c = 0
	for it in s.bag:
		if it.key == k:
			c += int(it.n)
	return c

func has(k: String) -> bool:
	return count(k) > 0

func carry_g() -> int:
	var g = 0
	for it in s.bag:
		g += int(D.item(it.key).g) * int(it.n)
	return g + int(s.water) * 250

func slots_used() -> int:
	var c = 0
	for it in s.bag:
		if not D.is_protected(it.key):
			c += 1
	return c

func max_slots() -> int:
	return 24 if s.upgrades.has("pocket") else MAX_SLOTS

func can_take(k: String, n := 1) -> bool:
	if n<1 or not D.items.has(k):return false
	if D.is_protected(k):
		return true
	var stack = false
	for it in s.bag:
		if it.key == k:
			stack = true
	if not stack and slots_used() >= max_slots():
		return false
	var cap = 18000 if s.upgrades.has("pocket") else MAX_KG
	return carry_g() + int(D.item(k).g) * n <= cap

## One checked transaction: returns false and changes nothing if it can't complete.
func give(k: String, n := 1, uid := "") -> bool:
	if uid != "" and s.picked.has(uid):
		return false
	if not can_take(k, n):
		toast.emit("جانتاکەت پڕە. شتێک دابنێ یان لە ماڵی خانەخوێ هەڵیبگرە.")
		return false
	if uid != "":
		s.picked[uid] = true
	for it in s.bag:
		if it.key == k:
			it.n += n
			changed.emit()
			return true
	s.bag.append({"key": k, "n": n, "uid": s.next_uid, "day": day()})
	s.next_uid += 1
	changed.emit()
	return true

func take(k: String, n := 1) -> bool:
	if n<1:return false
	if count(k) < n:
		return false
	for it in s.bag:
		if it.key == k:
			var t: int = min(n, it.n)
			it.n -= t
			n -= t
	s.bag = s.bag.filter(func(it): return it.n > 0)
	if k in ["clay_jug","waterskin"]:s.water=mini(s.water,water_cap())
	changed.emit()
	return true

func eat(k: String) -> String:
	var it = D.item(k)
	if it.eff == null or not take(k):
		return ""
	for e in it.eff:
		s.needs[e] = clamp(s.needs[e] + it.eff[e], 0.0, 100.0)
	changed.emit()
	return "%s خورا." % it.name

func drink() -> bool:
	if s.water <= 0:
		return false
	s.water -= 1
	s.needs.water = min(100.0, s.needs.water + 25.0)
	changed.emit()
	return true

func water_cap() -> int:
	return (4 if has("waterskin") else 0) + (3 if has("clay_jug") else 0)

func refill() -> void:
	s.water = min(water_cap(),max(0,(capacity()-carry_g()+s.water*250)/250))
	s.needs.water = min(100.0, s.needs.water + 25.0)
	changed.emit()

func pay(n: int) -> bool:
	if s.coins < n:
		return false
	s.coins -= n
	changed.emit()
	return true

func earn(n: int) -> void:
	s.coins += n
	changed.emit()

# ---------------------------------------------------------------- facts & story
func fact(k: String, def = null):
	return s.facts.get(k, def)

func set_fact(k: String, v = true) -> void:
	s.facts[k] = v

func case_state(id: String) -> String:
	return s.cases.get(id, "unseen")

func set_case(id: String, st: String) -> void:
	var order = ["unseen", "heard", "investigating", "solved"]
	if order.find(st) > order.find(case_state(id)):
		s.cases[id] = st
		if st == "solved" and not s.case_order.has(id):
			s.case_order.append(id)
			_milestones()

func solved_count() -> int:
	return s.case_order.size()

func _milestones() -> void:
	var n = solved_count()
	for pair in [[1, "first"], [4, "four"], [8, "eight"], [12, "twelve"]]:
		if n >= pair[0] and not fact("note_" + pair[1]):
			set_fact("note_" + pair[1])
			add_note(D.family_notes[pair[1]])

func add_note(t: String) -> void:
	s.notes.push_front({"t": t, "d": day()})
	note_added.emit(t)

func add_journal(kind: String, text: String, vid := "") -> void:
	for j in s.journal:
		if j.t == text:
			return
	s.journal.push_front({"k": kind, "t": text, "v": vid, "d": day()})

func story_state(id: String) -> String:
	return s.stories.get(id, {}).get("st", "unseen")

func set_story(id: String, st: String, choice := -1) -> void:
	var cur: Dictionary = s.stories.get(id, {})
	cur.st = st
	if choice >= 0:
		cur.c = choice
	s.stories[id] = cur

func trust(rid: String) -> int:
	return int(s.trust.get(rid, 0))

## Raise trust once per distinct reason.
func add_trust(rid: String, reason: String) -> bool:
	var rs: Array = s.trust_reasons.get(rid, [])
	if rs.has(reason):
		return false
	rs.append(reason)
	s.trust_reasons[rid] = rs
	s.trust[rid] = min(5, trust(rid) + 1)
	return true

func say_name(txt: String) -> String:
	return txt.replace("{player_name}", s.get("name", ""))

func player_portrait() -> String:
	return "traveller_woman" if s.gender == "girl" else "traveller_man"

func can_open_satchel() -> bool:
	return solved_count() >= 12


func capacity()->int:
	return 18000 if s.upgrades.has("pocket") else MAX_KG

func guarded(k:String)->bool:
	if D.is_protected(k) or k=="waterskin":return true
	for c in D.cases:
		if k==c.key and case_state(c.id)!="solved" and s.picked.has("key_"+c.id):return true
	return false
