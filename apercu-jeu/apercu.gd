extends Node2D
## Aperçu : une salle grise de 960×540 quadrillée en tuiles de 16 px, le héros,
## et de quoi regarder ses déplacements de près.
##
## Clavier                          Manette
##   ← → / Q D     marcher            stick / croix
##   Maj           courir             gâchette droite
##   Espace / Z    sauter (relâcher tôt : saut plus court)   A
##   1 à 9, 0      jouer une animation telle quelle
##   Tab           ralenti ×0,25 (pour juger la fluidité)
##   G             quadrillage      R  revenir au départ      F11  plein écran

const LARGEUR := 960
const HAUTEUR := 540
const TUILE := 16
const SOL := 496
const DEPART := Vector2(320, SOL)
## deux marches à gauche (la haute sert aux longues chutes), une à droite
const REBORDS := [Rect2(64, 448, 96, 16), Rect2(176, 400, 80, 16), Rect2(752, 448, 160, 16)]

var heros: Heros
var animateur: Node2D
var texte: Label
var quadrillage := true
var lent := false
var journal := "--journal" in OS.get_cmdline_user_args()
var vitrine_touches := ["repos", "marche", "course", "regard", "montee", "sommet", "descente", "chute",
		"reception", "arret"]


func _ready() -> void:
	_touches()
	_murs()
	heros = preload("res://heros.gd").new()
	heros.position = DEPART
	add_child(heros)
	animateur = preload("res://animateur_heros.gd").new()
	heros.add_child(animateur)
	var couche := CanvasLayer.new()
	add_child(couche)
	texte = Label.new()
	texte.position = Vector2(8, 6)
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
		heros.position = DEPART
		heros.velocity = Vector2.ZERO
	if Input.is_action_just_pressed("plein_ecran"):
		var plein := DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if plein else DisplayServer.WINDOW_MODE_FULLSCREEN)
	for i in vitrine_touches.size():
		if Input.is_action_just_pressed("vitrine_%d" % i):
			animateur.montrer(vitrine_touches[i])
	var a: Dictionary = animateur.anims[animateur.nom]
	if journal:
		print("J %d %s %d %d %.2f %.2f %.1f %.1f %d" % [Engine.get_process_frames(), animateur.nom, animateur.image,
				animateur.sens, heros.position.x, heros.position.y, heros.velocity.x, heros.velocity.y,
				1 if heros.is_on_floor() else 0])
	texte.text = "%s  %d/%d%s   vx %d  vy %d\nflèches marcher · Maj courir · Espace sauter (relâcher tôt : plus court)\n1-0 animations · Tab ralenti · G grille · R retour" % [
		animateur.nom, animateur.image + 1, a["images"], "   RALENTI ×0,25" if lent else "",
		roundi(heros.velocity.x), roundi(heros.velocity.y)]


func _draw() -> void:
	draw_rect(Rect2(0, 0, LARGEUR, HAUTEUR), Color8(40, 40, 44))
	for r in REBORDS:
		draw_rect(r, Color8(72, 72, 78))
		draw_line(r.position, r.position + Vector2(r.size.x, 0), Color8(104, 104, 110))
	draw_rect(Rect2(0, SOL, LARGEUR, HAUTEUR - SOL), Color8(72, 72, 78))
	draw_line(Vector2(0, SOL), Vector2(LARGEUR, SOL), Color8(104, 104, 110))
	if quadrillage:
		var c := Color8(255, 255, 255, 18)
		for x in range(0, LARGEUR + 1, TUILE):
			draw_line(Vector2(x + 0.5, 0), Vector2(x + 0.5, HAUTEUR), c)
		for y in range(0, HAUTEUR + 1, TUILE):
			draw_line(Vector2(0, y + 0.5), Vector2(LARGEUR, y + 0.5), c)
		# repère de hauteur du héros (64 px, pétales compris) au point de départ
		var x0 := DEPART.x - 48
		draw_line(Vector2(x0, SOL - 64), Vector2(x0, SOL), Color8(214, 206, 186, 120))
		draw_line(Vector2(x0 - 2, SOL - 64), Vector2(x0 + 2, SOL - 64), Color8(214, 206, 186, 120))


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
	var manette := {"saut": JOY_BUTTON_A, "gauche": JOY_BUTTON_DPAD_LEFT, "droite": JOY_BUTTON_DPAD_RIGHT}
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
	## Démonstration automatique (« -- --demo ») : sert aux captures et aux vérifications.
	## Repos, marche, course, arrêt, demi-tour, saut sur place, saut court, saut en courant,
	## longue chute depuis la marche haute.
	var pas := [
		[1.0, "droite", true], [2.4, "courir", true], [3.8, "courir", false], [3.8, "droite", false],
		[4.6, "gauche", true], [5.4, "courir", true], [5.8, "droite", true], [5.8, "gauche", false],
		[6.6, "droite", false], [6.6, "courir", false],
		[7.4, "saut", true], [8.2, "saut", false],
		[8.8, "saut", true], [8.9, "saut", false],
		[9.6, "gauche", true], [9.6, "courir", true], [10.0, "saut", true], [10.5, "saut", false],
		[11.4, "courir", false], [11.4, "gauche", false],
		[12.0, "marche_haute", true], [12.3, "droite", true], [13.6, "droite", false],
	]
	var t0 := 0.0
	for p in pas:
		if p[0] > t0:
			await get_tree().create_timer(p[0] - t0).timeout
			t0 = p[0]
		if p[1] == "marche_haute":
			heros.position = Vector2(200, 400)
			heros.velocity = Vector2.ZERO
		elif p[2]:
			Input.action_press(p[1])
		else:
			Input.action_release(p[1])
