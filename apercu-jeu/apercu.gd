extends Node2D
## Aperçu du jeu : une salle grise de 640×360 quadrillée en tuiles de 16 px,
## le Vagabond en bas, et de quoi regarder ses animations de près.
##
## Clavier                       Manette
##   ← → / Q D     marcher         stick / croix
##   Maj           courir          gâchette droite
##   Espace / Z    sauter          A   (tenir en l'air : planer)
##   X / J         attaque         X
##   C / K         parade (tenir)  B   (V ou Y : recevoir un coup)
##   1 à 9, 0      jouer une animation telle quelle
##   Tab           ralenti ×0,25 (pour juger la fluidité)
##   G             quadrillage      R  revenir au départ      F11  plein écran

const LARGEUR := 640
const HAUTEUR := 360
const TUILE := 16
const SOL := 328
const DEPART := Vector2(160, SOL)
const REBORDS := [Rect2(32, 280, 80, 16), Rect2(448, 232, 112, 16)]

var vagabond: CharacterBody2D
var texte: Label
var quadrillage := true
var lent := false
var vitrine_touches := ["repos", "marche", "course", "saut", "planer", "atterrissage", "attaque",
		"parade", "soupir", "chute"]


func _ready() -> void:
	_touches()
	_murs()
	vagabond = preload("res://vagabond.gd").new()
	vagabond.position = DEPART
	add_child(vagabond)
	var couche := CanvasLayer.new()
	add_child(couche)
	texte = Label.new()
	texte.position = Vector2(6, 4)
	texte.add_theme_font_size_override("font_size", 8)
	texte.add_theme_color_override("font_color", Color8(214, 206, 186))
	texte.add_theme_constant_override("line_spacing", -2)
	couche.add_child(texte)
	if "--demo" in OS.get_cmdline_user_args():
		_demo()


func _process(_delta: float) -> void:
	if Input.is_action_just_pressed("ralenti"):
		lent = not lent
		Engine.time_scale = 0.25 if lent else 1.0
	if Input.is_action_just_pressed("quadrillage"):
		quadrillage = not quadrillage
		queue_redraw()
	if Input.is_action_just_pressed("retour"):
		vagabond.position = DEPART
		vagabond.velocity = Vector2.ZERO
	if Input.is_action_just_pressed("plein_ecran"):
		var plein := DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if plein else DisplayServer.WINDOW_MODE_FULLSCREEN)
	for i in vitrine_touches.size():
		if Input.is_action_just_pressed("vitrine_%d" % i):
			vagabond.vitrine(vitrine_touches[i])
	var a: AnimatedSprite2D = vagabond.anim
	texte.text = "%s  %d/%d%s\nflèches marcher · Maj courir · Espace sauter (tenir : planer)\nX attaque · C parade (V : coup reçu) · 1-0 animations · Tab ralenti · G grille" % [
		a.animation, a.frame + 1, a.sprite_frames.get_frame_count(a.animation), "   RALENTI ×0,25" if lent else ""]


func _draw() -> void:
	# mur du fond, sol, rebords
	draw_rect(Rect2(0, 0, LARGEUR, HAUTEUR), Color8(40, 40, 44))
	for r in REBORDS:
		draw_rect(r, Color8(72, 72, 78))
		draw_line(r.position, r.position + Vector2(r.size.x, 0), Color8(104, 104, 110))
	draw_rect(Rect2(0, SOL, LARGEUR, HAUTEUR - SOL), Color8(72, 72, 78))
	draw_line(Vector2(0, SOL), Vector2(LARGEUR, SOL), Color8(104, 104, 110))
	if quadrillage:
		var c := Color8(255, 255, 255, 22)
		for x in range(0, LARGEUR + 1, TUILE):
			draw_line(Vector2(x + 0.5, 0), Vector2(x + 0.5, HAUTEUR), c)
		for y in range(0, HAUTEUR + 1, TUILE):
			draw_line(Vector2(0, y + 0.5), Vector2(LARGEUR, y + 0.5), c)
		# repère de hauteur du personnage (46 px) au point de départ
		var x0 := DEPART.x - 40
		draw_line(Vector2(x0, SOL - 46), Vector2(x0, SOL), Color8(214, 206, 186, 120))
		draw_line(Vector2(x0 - 2, SOL - 46), Vector2(x0 + 2, SOL - 46), Color8(214, 206, 186, 120))


func _murs() -> void:
	var corps := StaticBody2D.new()
	add_child(corps)
	var formes := [Rect2(0, SOL, LARGEUR, HAUTEUR - SOL), Rect2(-16, 0, 16, HAUTEUR), Rect2(LARGEUR, 0, 16, HAUTEUR)]
	formes.append_array(REBORDS)
	for r in formes:
		var f := CollisionShape2D.new()
		var rect := RectangleShape2D.new()
		rect.size = r.size
		f.shape = rect
		f.position = r.position + r.size / 2
		corps.add_child(f)


func _touches() -> void:
	var t := {
		"gauche": [KEY_LEFT, KEY_Q, KEY_A], "droite": [KEY_RIGHT, KEY_D],
		"courir": [KEY_SHIFT], "saut": [KEY_SPACE, KEY_Z, KEY_W, KEY_UP],
		"attaque": [KEY_X, KEY_J], "parade": [KEY_C, KEY_K], "choc": [KEY_V],
		"ralenti": [KEY_TAB], "quadrillage": [KEY_G], "retour": [KEY_R], "plein_ecran": [KEY_F11],
	}
	for i in 10:
		t["vitrine_%d" % i] = [KEY_1 + i if i < 9 else KEY_0]
	for action in t:
		if not InputMap.has_action(action):
			InputMap.add_action(action)
		for k in t[action]:
			var e := InputEventKey.new()
			e.physical_keycode = k
			InputMap.action_add_event(action, e)
	var manette := {"saut": JOY_BUTTON_A, "attaque": JOY_BUTTON_X, "parade": JOY_BUTTON_B,
		"choc": JOY_BUTTON_Y, "gauche": JOY_BUTTON_DPAD_LEFT, "droite": JOY_BUTTON_DPAD_RIGHT}
	for action in manette:
		var b := InputEventJoypadButton.new()
		b.button_index = manette[action]
		InputMap.action_add_event(action, b)
	for axe in [[-1.0, "gauche"], [1.0, "droite"]]:
		var m := InputEventJoypadMotion.new()
		m.axis = JOY_AXIS_LEFT_X
		m.axis_value = axe[0]
		InputMap.action_add_event(axe[1], m)
	var g := InputEventJoypadMotion.new()
	g.axis = JOY_AXIS_TRIGGER_RIGHT
	g.axis_value = 1.0
	InputMap.action_add_event("courir", g)


func _demo() -> void:
	## Démonstration automatique (lancer avec « -- --demo ») : sert aux captures.
	var pas := [[0.8, "droite", true], [2.2, "droite", false], [2.4, "courir", true], [2.4, "droite", true],
		[3.4, "droite", false], [3.4, "courir", false], [3.8, "saut", true], [5.2, "saut", false],
		[6.0, "attaque", true], [6.1, "attaque", false], [7.4, "parade", true], [8.4, "choc", true],
		[8.5, "choc", false], [9.4, "parade", false]]
	var t0 := 0.0
	for p in pas:
		await get_tree().create_timer(p[0] - t0).timeout
		t0 = p[0]
		if p[2]:
			Input.action_press(p[1])
		else:
			Input.action_release(p[1])
