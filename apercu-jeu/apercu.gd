extends Node2D
## Aperçu : une salle grise de 960×540 quadrillée en tuiles de 16 px, le héros,
## et de quoi regarder ses déplacements de près.
##
## Clavier                          Manette
##   ← → / Q D     marcher            stick / croix
##   Maj           courir             gâchette droite
##   Espace / Z    sauter (relâcher tôt : saut plus court)   A
##   E             ruée (dash)                        L1
##   ↓ en l'air     chute rapide ; contre un mur : glissade, saut mural
##   J / X         estoc (deux coups enchaînés)  X
##   K / C (tenir) Sépale : parade au sol, planage en l'air   B ou gâchette gauche
##   H             aller sur le promontoire (pour planer)
##   L             lance-graines en marche / à l'arrêt
##   V             montrer la zone de dégâts des coups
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
## Pour le Sépale (docs/sepale-mecanique.md, section 8) : un promontoire haut d'où partir en planage, une
## colonne d'air, un mannequin à frapper, un lance-graines pour la parade.
const PROMONTOIRE := Rect2(16, 128, 96, 16)
const COLONNE := Rect2(576, 176, 56, 320)
const MANNEQUIN := Vector2(456, SOL)
const LANCEUR := Vector2(944, SOL - 26)
const CADENCE_GRAINES := 2.4
const VITESSE_GRAINE := 110.0

var heros: Heros
var animateur: Node2D
var texte: Label
var quadrillage := true
var lent := false
var journal := "--journal" in OS.get_cmdline_user_args()
var vitrine_touches := ["repos", "marche", "course", "regard", "montee", "sommet", "descente", "chute",
		"reception", "arret"]
var sepale: Sepale
var camera: Camera2D
var graines := []              # [position, vitesse, renvoyée]
var lanceur_actif := true
var prochaine_graine := 1.5
var choc_mannequin := 0.0      # le mannequin tremble et s'éclaire
var choc_lanceur := 0.0
var touche_heros := 0.0        # le héros a été touché (pas de points de vie : un éclair)
var eclats := []               # [position, vitesse, âge] : étincelles de parade, éclats de parade parfaite
## Le coup qui touche (recherche du 3 décembre, docs/sepale-mecanique.md, section 11) : une gerbe de traits
## blancs vers l'avant, une étoile puis un anneau au point d'impact, la cible blanche un instant, l'écran qui
## tremble ; plus fort pour la fente, la riposte et le plongeant.
var gerbe := []                # [position, vitesse, âge, vie]
var impacts := []              # [position, âge, fort, sens]
var eclair_mannequin := 0.0    # la cible toute blanche (environ deux images), puis elle revient
var secousse := 0.0
var secousse_amp := 0.0
var montrer_zones := "--zones" in OS.get_cmdline_user_args()
var devant: Node2D
var lent_echelle := 1.0
var hasard := RandomNumberGenerator.new()
var dernier := ""              # dernier événement de l'arme, pour l'affichage et le journal
var demo_sepale := "--demo-sepale" in OS.get_cmdline_user_args()
## Poussière de la locomotion (7 décembre, docs/locomotion.md) : grains de 1 à 2 px, couleur de la pierre de la
## salle, au saut, à la réception (plus à la réception lourde), au dérapage, au saut mural, contre le mur en
## glissade, au départ d'une ruée. Discrets : ils ne doivent jamais cacher les pieds.
var poussiere := []            # [position, vitesse, âge, vie, taille]
var t_glisse := 0.0
var ondes := []                # réception lourde, plongeante : [centre, âge (négatif : pas encore partie), vie, rayon]
## Nuages de poussière (7 décembre, soir : « on ne voit encore quasiment rien des halos de poussière ») : des
## bouffées rondes, pleines, couleur de la pierre (le haut plus clair), qui gonflent en s'écartant, montent un peu
## et s'effacent en tramé. Réception lourde et impact de la plongeante. Dessinées devant le héros.
var nuages := []               # [position, vitesse, âge, vie, rayon de départ, rayon final, sol]
## L'impact de la plongeante (même soir : « pas d'effet lumineux, mais quand l'aiguillon percute le sol, des effets
## beaux, travaillés et visibles ») : nuages, cailloux qui retombent et rebondissent une fois, fissures dans le sol
## autour de la pointe, deux ondes, la salle qui tremble. Aucune lueur.
var cailloux := []             # [position, vitesse, âge, vie, taille, couleur, sol, rebonds]
var fissures := []             # [points (pixels du sol), âge, vie]


func _ready() -> void:
	_touches()
	_murs()
	hasard.seed = 3
	heros = preload("res://heros.gd").new()
	heros.position = DEPART
	add_child(heros)
	sepale = preload("res://sepale.gd").new()
	heros.add_child(sepale)
	sepale.arret_sur_image.connect(_arret_sur_image)
	sepale.son.connect(func(n: String) -> void: dernier = n)
	sepale.effet.connect(_effet_arme)
	heros.evenement.connect(_evenement)
	animateur = preload("res://animateur_heros.gd").new()
	heros.add_child(animateur)
	# l'image fait 640 × 360 (11 décembre) : la salle grise (960 × 540) défile, la caméra suit le héros ; elle n'est
	# pas l'enfant du héros ni de la salle, pour que la secousse de l'écran (position de la salle) reste visible
	camera = Camera2D.new()
	camera.top_level = true
	camera.limit_left = 0
	camera.limit_top = 0
	camera.limit_right = LARGEUR
	camera.limit_bottom = HAUTEUR
	add_child(camera)
	camera.make_current()
	camera.global_position = (heros.position + Vector2(0, -28)).round()
	devant = Node2D.new()                 # les effets du coup qui touche, dessinés devant le héros
	add_child(devant)
	devant.draw.connect(func() -> void: _dessiner_coups(devant))
	var couche := CanvasLayer.new()
	add_child(couche)
	texte = Label.new()
	texte.position = Vector2(8, 6)
	texte.add_theme_font_size_override("font_size", 8)
	texte.add_theme_color_override("font_color", Color8(214, 206, 186))
	texte.add_theme_constant_override("line_spacing", -2)
	couche.add_child(texte)
	if demo_sepale:
		lanceur_actif = false
		_demo_sepale()
	elif "--demo" in OS.get_cmdline_user_args():
		lanceur_actif = false          # la démonstration des déplacements reste celle d'avant
		_demo()


func _process(_delta: float) -> void:
	camera.global_position = (heros.position + Vector2(0, -28)).round()
	if Input.is_action_just_pressed("ralenti"):
		lent = not lent
		lent_echelle = 0.25 if lent else 1.0
		Engine.time_scale = lent_echelle
	if Input.is_action_just_pressed("promontoire"):
		heros.position = Vector2(PROMONTOIRE.position.x + 48, PROMONTOIRE.position.y)
		heros.velocity = Vector2.ZERO
	if Input.is_action_just_pressed("lanceur"):
		lanceur_actif = not lanceur_actif
	_salle(_delta)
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
		print("J %d %s %d %d %.2f %.2f %.1f %.1f %d %s %s" % [Engine.get_process_frames(), animateur.nom,
				animateur.image, animateur.sens, heros.position.x, heros.position.y, heros.velocity.x,
				heros.velocity.y, 1 if heros.is_on_floor() else 0, sepale.etat, dernier])
	texte.text = "%s  %d/%d%s   vx %d  vy %d   arme : %s %s\nflèches marcher · ↓ au sol s'accroupir · Maj courir · Espace sauter · E ruée · J estoc · en l'air ↓ + Espace ou J : plongeante · K tenir : parade / planage\nmanette : croix sauter · L1 ruée · carré estoc · rond tenir le Sépale · joystick gauche · R2 courir · en l'air bas + croix ou carré · Options retour\nH promontoire · L lance-graines%s · V zones · 1-0 animations · Tab ralenti · G grille · R retour" % [
		animateur.nom, animateur.image + 1, a["images"], "   RALENTI ×0,25" if lent else "",
		roundi(heros.velocity.x), roundi(heros.velocity.y), sepale.etat, dernier,
		"" if lanceur_actif else " (arrêté)"]


func _draw() -> void:
	draw_rect(Rect2(0, 0, LARGEUR, HAUTEUR), Color8(40, 40, 44))
	for r in REBORDS:
		draw_rect(r, Color8(72, 72, 78))
		draw_line(r.position, r.position + Vector2(r.size.x, 0), Color8(104, 104, 110))
	_dessiner_salle()
	draw_rect(Rect2(0, SOL, LARGEUR, HAUTEUR - SOL), Color8(72, 72, 78))
	draw_line(Vector2(0, SOL), Vector2(LARGEUR, SOL), Color8(104, 104, 110))
	# les fissures de la plongeante : dans la pierre (par-dessus le sol), sombres, qui s'effacent à la fin
	for f in fissures:
		var al := int(230 * clampf((f[2] - f[1]) / 0.4, 0.0, 1.0))
		for p in f[0]:
			draw_rect(Rect2(p.x, p.y, 1, 1), Color8(40, 38, 44, al))
	if quadrillage:
		var c := Color8(255, 255, 255, 18)
		for x in range(0, LARGEUR + 1, TUILE):
			draw_line(Vector2(x + 0.5, 0), Vector2(x + 0.5, HAUTEUR), c)
		for y in range(0, HAUTEUR + 1, TUILE):
			draw_line(Vector2(0, y + 0.5), Vector2(LARGEUR, y + 0.5), c)
		# repère de hauteur du héros (55 px, cornes comprises ; 64 avant le 6 décembre) au point de départ
		var x0 := DEPART.x - 48
		draw_line(Vector2(x0, SOL - 55), Vector2(x0, SOL), Color8(214, 206, 186, 120))
		draw_line(Vector2(x0 - 2, SOL - 55), Vector2(x0 + 2, SOL - 55), Color8(214, 206, 186, 120))


func _murs() -> void:
	var corps := StaticBody2D.new()
	add_child(corps)
	var formes := [Rect2(0, SOL, LARGEUR, HAUTEUR - SOL), Rect2(-16, 0, 16, HAUTEUR), Rect2(LARGEUR, 0, 16, HAUTEUR)]
	formes.append_array(REBORDS)
	formes.append(PROMONTOIRE)
	for r in formes:
		var f := CollisionShape2D.new()
		var rect := RectangleShape2D.new()
		rect.size = r.size
		f.shape = rect
		f.position = r.position + r.size / 2
		corps.add_child(f)


func _touches() -> void:
	var t := {
		"gauche": [KEY_LEFT, KEY_Q, KEY_A], "droite": [KEY_RIGHT, KEY_D], "bas": [KEY_DOWN, KEY_S],
		"courir": [KEY_SHIFT], "saut": [KEY_SPACE, KEY_Z, KEY_W, KEY_UP],
		"ralenti": [KEY_TAB], "quadrillage": [KEY_G], "retour": [KEY_R], "plein_ecran": [KEY_F11],
		"estoc": [KEY_J, KEY_X], "sepale": [KEY_K, KEY_C], "promontoire": [KEY_H], "lanceur": [KEY_L],
		"zones": [KEY_V], "ruee": [KEY_E],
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
	# Manette (7 décembre ; DualSense de PS5 ou toute manette reconnue par Godot : les boutons sont nommés par
	# leur place, A en bas, B à droite, X à gauche, Y en haut). Croix sauter, carré estoc, rond (ou L2) tenir le
	# Sépale (parade au sol, planage en l'air), joystick gauche ou croix directionnelle se déplacer, R2 ou R1
	# courir ; en l'air, bas + croix : attaque plongeante. Options : retour au départ ; Créer : ralenti.
	var manette := {"saut": [JOY_BUTTON_A], "estoc": [JOY_BUTTON_X], "sepale": [JOY_BUTTON_B],
			"gauche": [JOY_BUTTON_DPAD_LEFT], "droite": [JOY_BUTTON_DPAD_RIGHT], "bas": [JOY_BUTTON_DPAD_DOWN],
			"courir": [JOY_BUTTON_RIGHT_SHOULDER], "ruee": [JOY_BUTTON_LEFT_SHOULDER], "retour": [JOY_BUTTON_START], "ralenti": [JOY_BUTTON_BACK]}
	for action in manette:
		for bouton in manette[action]:
			var b := InputEventJoypadButton.new()
			b.button_index = bouton
			InputMap.action_add_event(action, b)
	for axe in [[JOY_AXIS_LEFT_X, -1.0, "gauche"], [JOY_AXIS_LEFT_X, 1.0, "droite"], [JOY_AXIS_LEFT_Y, 1.0, "bas"],
			[JOY_AXIS_TRIGGER_RIGHT, 1.0, "courir"], [JOY_AXIS_TRIGGER_LEFT, 1.0, "sepale"]]:
		var m := InputEventJoypadMotion.new()
		m.axis = axe[0]
		m.axis_value = axe[1]
		InputMap.action_add_event(axe[2], m)
	# zones mortes : le joystick doit être franchement poussé (pas de marche « fantôme » ni de plongeante en
	# poussant en biais) ; les gâchettes au tiers de leur course
	InputMap.action_set_deadzone("gauche", 0.3)
	InputMap.action_set_deadzone("droite", 0.3)
	InputMap.action_set_deadzone("bas", 0.55)
	InputMap.action_set_deadzone("courir", 0.3)
	InputMap.action_set_deadzone("sepale", 0.3)
	# la barre lumineuse de la DualSense, couleur de la cape (si la manette en a une)
	for j in Input.get_connected_joypads():
		_manette_branchee(j, true)
	Input.joy_connection_changed.connect(_manette_branchee)


func _manette_branchee(j: int, branchee: bool) -> void:
	if branchee and Input.has_joy_light(j):
		Input.set_joy_light(j, Color8(150, 110, 70))


func _demo() -> void:
	## Démonstration automatique (« -- --demo ») : sert aux captures et aux vérifications.
	## Repos, marche, course, arrêt, demi-tour, saut sur place, saut court, saut en courant,
	## longue chute depuis la marche haute, chute rapide (bas tenu) jusqu'à la réception lourde ; puis il bute
	## contre la marche basse de droite, s'accroupit, passe dessous et se relève de l'autre côté.
	var pas := [
		[1.0, "droite", true], [2.4, "courir", true], [3.3, "courir", false], [3.3, "droite", false],
		[4.6, "gauche", true], [5.4, "courir", true], [5.8, "droite", true], [5.8, "gauche", false],
		[6.6, "droite", false], [6.6, "courir", false],
		[7.4, "saut", true], [8.2, "saut", false],
		[8.8, "saut", true], [8.9, "saut", false],
		[9.6, "gauche", true], [9.6, "courir", true], [10.0, "saut", true], [10.5, "saut", false],
		[11.4, "courir", false], [11.4, "gauche", false],
		[12.0, "marche_haute", true], [12.3, "droite", true], [13.6, "droite", false],
		[14.4, "tout_en_haut", true], [14.4, "bas", true], [15.2, "bas", false],
		[16.0, "devant_marche_basse", true], [16.3, "droite", true], [17.0, "bas", true], [18.2, "bas", false],
		[20.4, "droite", false],
	]
	var t0 := 0.0
	for p in pas:
		if p[0] > t0:
			await get_tree().create_timer(p[0] - t0).timeout
			t0 = p[0]
		if p[1] == "marche_haute":
			heros.position = Vector2(200, 400)
			heros.velocity = Vector2.ZERO
		elif p[1] == "devant_marche_basse":
			heros.position = Vector2(680, SOL)
			heros.velocity = Vector2.ZERO
		elif p[1] == "tout_en_haut":
			heros.position = Vector2(480, 120)
			heros.velocity = Vector2.ZERO
		elif p[2]:
			Input.action_press(p[1])
		else:
			Input.action_release(p[1])


# --- La salle du Sépale ----------------------------------------------------------------------------------
func _salle(delta: float) -> void:
	var c := heros.position + Vector2(0, -18)          # milieu du corps (-22 avant le corps tassé)
	# colonne d'air : elle ne porte que le Sépale ouvert
	sepale.courant = sepale.R.courant_montee if COLONNE.has_point(c) else 0.0
	# le coup porté touche le mannequin
	var zone := sepale.zone_active()
	if zone.has_area() and zone.intersects(Rect2(MANNEQUIN.x - 7, MANNEQUIN.y - 40, 14, 40)):
		if not sepale.a_touche:
			_coup_porte(Vector2(MANNEQUIN.x - 7 * heros.sens, zone.get_center().y), sepale.fort())
		sepale.touche(true)
	# le lance-graines
	if lanceur_actif:
		prochaine_graine -= delta
		if prochaine_graine <= 0.0:
			prochaine_graine = CADENCE_GRAINES
			tirer()
	var h_corps: float = heros.R.hauteur_accroupi if heros.accroupi else 37.0     # accroupi, les graines passent dessus
	var corps := Rect2(heros.position.x - 9, heros.position.y - h_corps, 18, h_corps)
	for g in graines:
		g[0] += g[1] * delta
		if not g[2] and corps.has_point(g[0]):
			var r := sepale.recevoir(g[0].x - g[1].x * 0.05)
			if r == "parfaite":
				g[1] = Vector2(-g[1].x * 1.6, 0)           # renvoyée, plus vite
				g[2] = true
				_eclater(g[0], 8, signf(g[1].x))
			elif r == "paree":
				g[3] = true
				_eclater(g[0], 3, -signf(g[1].x))
			else:
				g[3] = true
				touche_heros = 0.3
				dernier = "touché"
		if g[2] and g[0].x >= LANCEUR.x - 8:
			g[3] = true
			choc_lanceur = 0.3
	graines = graines.filter(func(g): return not g[3] and g[0].x > -8 and g[0].x < LARGEUR + 8)
	for e in eclats:
		e[0] += e[1] * delta
		e[1].y += 300 * delta
		e[2] += delta
	eclats = eclats.filter(func(e): return e[2] < 0.35)
	for e in gerbe:
		e[0] += e[1] * delta
		e[1] *= maxf(0.0, 1.0 - 7.0 * delta)        # freinés par l'air : ils filent puis s'arrêtent
		e[1].y += 120 * delta
		e[2] += delta
	gerbe = gerbe.filter(func(e): return e[2] < e[3])
	for i in impacts:
		i[1] += delta
	impacts = impacts.filter(func(i): return i[1] < 0.2)
	# l'éclair blanc compte en temps réel : deux images, même pendant l'arrêt sur image
	eclair_mannequin = maxf(0.0, eclair_mannequin - delta / maxf(Engine.time_scale, 0.001) * lent_echelle)
	secousse = maxf(0.0, secousse - delta)
	if secousse > 0.0:
		var a := secousse_amp * secousse / 0.14
		position = Vector2(roundf(hasard.randf_range(-a, a)), roundf(hasard.randf_range(-a, a) * 0.5))
	else:
		position = Vector2.ZERO
	if Input.is_action_just_pressed("zones"):
		montrer_zones = not montrer_zones
	_poussiere(delta)
	choc_mannequin = maxf(0.0, choc_mannequin - delta)
	choc_lanceur = maxf(0.0, choc_lanceur - delta)
	touche_heros = maxf(0.0, touche_heros - delta)
	heros.modulate = Color(1.0, 0.55, 0.5) if touche_heros > 0.0 and int(touche_heros * 20) % 2 == 0 else Color.WHITE
	queue_redraw()


func _evenement(nom: String, ou: Vector2, force: float) -> void:
	match nom:
		"saut":
			_soulever(ou, 2 + roundi(2.0 * force), 60.0, 0.0, 0.0)
		"reception":
			pass                                       # réception normale : sans effet, comme avant le 7 décembre
		"reception_lourde":
			# 7 décembre, retour de Raph (« augmente un peu les effets d'atterrissage ») : plus de poussière, plus haute,
			# et une onde au sol qui s'élargit
			_soulever(ou, 16 + roundi(6.0 * force), 210.0 + 50.0 * force, 0.0, 0.0)
			_soulever(ou, 6, 90.0, 0.0, 0.0)
			ondes.append([ou, 0.0, 0.3, 30.0 + 14.0 * force])
			# les nuages (7 décembre, soir) : trois ou quatre bouffées de chaque côté, qui roulent au ras du sol
			_bouffer(ou, 6 + roundi(2.0 * force), 0.0, 80.0 + 50.0 * force, 2.0, 6.0 + 2.0 * force, 0.5 + 0.1 * force)
			_bouffer(ou, 2, 0.0, 25.0, 3.0, 7.0, 0.6)          # et deux, lentes, près des pieds
			secousse = 0.12
			secousse_amp = heros.R.secousse_lourde * (0.6 + 0.4 * force)
			sepale.vibrer(0.4, 0.3 + 0.4 * force, 0.12)
			if heros.R.arret_sur_image_lourde > 0.0:
				_arret_sur_image(heros.R.arret_sur_image_lourde)
		"derapage":
			if force > 0.5:
				_soulever(ou, 3 + roundi(2.0 * force), 60.0, float(heros.sens), 0.0)
		"saut_mural":
			_soulever(ou, 5, 70.0, float(heros.sens), 1.0)
			sepale.vibrer(0.2, 0.0, 0.05)
		"mur":
			if force > 0.4:
				_soulever(ou, 3, 40.0, -float(heros.mur), 1.0)
		"lache":
			_soulever(ou, 4, 40.0, -float(heros.sens), 1.0)
			sepale.vibrer(0.15, 0.0, 0.05)
		"ruee":
			_soulever(ou + Vector2(-heros.sens_ruee * 6.0, -2.0), 4, 60.0, -float(heros.sens_ruee), 0.0)
			sepale.vibrer(0.25, 0.0, 0.06)


## L'arme agit sur la salle : l'impact de la plongeante (la pointe plantée en « ou »).
func _effet_arme(nom: String, ou: Vector2) -> void:
	if nom != "onde":
		return
	var s := float(sepale.sens_plonge)
	ondes.append([ou, 0.0, 0.34, 52.0])
	ondes.append([ou, -0.1, 0.3, 30.0])                     # une deuxième, plus courte, juste derrière
	_bouffer(ou, 8, 0.0, 120.0, 2.0, 8.0, 0.55)             # les nuages, des deux côtés…
	_bouffer(ou, 3, s, 150.0, 3.0, 9.0, 0.6)                # …plus loin du côté où il piquait
	_bouffer(ou + Vector2(0, -2), 2, 0.0, 15.0, 4.0, 9.0, 0.65)   # et une colonne qui monte de la pointe
	_soulever(ou, 14, 220.0, 0.0, 0.0)
	for k in 10:                                             # les cailloux : en cloche, plus vers l'avant
		var c := s if k < 6 else -s
		var v := Vector2(c * hasard.randf_range(40.0, 150.0), -hasard.randf_range(110.0, 230.0))
		var col: Color = [Color8(111, 108, 106), Color8(150, 146, 140), Color8(88, 84, 84)][k % 3]
		cailloux.append([ou + Vector2(c * hasard.randf_range(0.0, 3.0), -1.0), v, 0.0, hasard.randf_range(0.6, 0.85),
				2 if k % 3 == 0 else 1, col, ou.y, 0])
	_fissurer(ou)
	secousse = 0.18
	secousse_amp = sepale.R.secousse_fort


## Des nuages de poussière : de part et d'autre (cote 0) ou d'un côté, au ras du sol ; ils gonflent de r0 à r1.
func _bouffer(ou: Vector2, n: int, cote: float, v: float, r0: float, r1: float, vie: float) -> void:
	for k in n:
		var c := cote if cote != 0.0 else (1.0 if k % 2 == 0 else -1.0)
		var depart := ou + Vector2(c * hasard.randf_range(2.0, 8.0), -hasard.randf_range(1.0, 3.0))
		var vel := Vector2(c * hasard.randf_range(0.45, 1.0) * v, -hasard.randf_range(6.0, 24.0))
		nuages.append([depart, vel, 0.0, vie * hasard.randf_range(0.8, 1.15), r0, r1 * hasard.randf_range(0.75, 1.1), ou.y])


## Des fissures dans le sol, autour de la pointe plantée : trois ou quatre traits brisés qui partent en biais
## dans la pierre, et un petit cratère sombre.
func _fissurer(ou: Vector2) -> void:
	var pts := PackedVector2Array()
	var o := Vector2(roundf(ou.x), roundf(ou.y))
	for x in range(-3, 4):
		pts.append(o + Vector2(x, 0))
		if absi(x) <= 1:
			pts.append(o + Vector2(x, 1))
	for k in 4:
		var c := 1.0 if k % 2 == 0 else -1.0
		var p := o + Vector2(c * 3.0, 0.0)
		var lon := hasard.randi_range(9, 20) if k < 2 else hasard.randi_range(5, 10)
		var pente := hasard.randf_range(0.15, 0.5) if k < 2 else hasard.randf_range(0.5, 1.0)
		for i in lon:
			p += Vector2(c, pente + hasard.randf_range(-0.35, 0.35))
			p.y = clampf(p.y, o.y, o.y + 6.0)
			pts.append(Vector2(roundf(p.x), roundf(p.y)))
	fissures.append([pts, 0.0, 1.3])


## Des grains de poussière : au sol, ils partent de part et d'autre (cote 0) ou d'un côté (−1, 1), en cloche
## basse ; contre un mur (vertical 1), ils tombent en s'écartant de la paroi.
func _soulever(ou: Vector2, n: int, v: float, cote: float, vertical: float) -> void:
	for k in n:
		var c := cote if cote != 0.0 else (1.0 if k % 2 == 0 else -1.0)
		var vel := Vector2(c * hasard.randf_range(0.5, 1.0) * v, -hasard.randf_range(20.0, 55.0))
		var depart := ou + Vector2(c * hasard.randf_range(3.0, 7.0), -1.0)    # depuis le bord des pieds
		if vertical > 0.0:
			vel = Vector2(c * hasard.randf_range(15.0, 45.0), hasard.randf_range(-20.0, 30.0))
			depart = ou + Vector2(0.0, hasard.randf_range(-3.0, 3.0))
		poussiere.append([depart, vel, 0.0, hasard.randf_range(0.22, 0.4), 2 if hasard.randf() < 0.35 else 1])


func _poussiere(delta: float) -> void:
	for g in poussiere:
		g[0] += g[1] * delta
		g[1] *= maxf(0.0, 1.0 - 5.0 * delta)
		g[1].y += 140.0 * delta
		g[2] += delta
	poussiere = poussiere.filter(func(g): return g[2] < g[3])
	for o in ondes:
		o[1] += delta
	ondes = ondes.filter(func(o): return o[1] < o[2])
	for n in nuages:
		n[0] += n[1] * delta
		n[1] *= maxf(0.0, 1.0 - 4.5 * delta)                # freinés : ils roulent puis s'arrêtent
		n[2] += delta
	nuages = nuages.filter(func(n): return n[2] < n[3])
	for c in cailloux:
		c[0] += c[1] * delta
		c[1].y += 560.0 * delta
		c[2] += delta
		if c[0].y >= c[6] - 1.0 and c[1].y > 0.0:
			c[0].y = c[6] - 1.0
			if c[7] == 0:
				c[1] = Vector2(c[1].x * 0.5, -c[1].y * 0.3)      # un rebond, puis il glisse et s'arrête
				c[7] = 1
			else:
				c[1] = Vector2(c[1].x * 0.6, 0.0)
	cailloux = cailloux.filter(func(c): return c[2] < c[3])
	for f in fissures:
		f[1] += delta
	fissures = fissures.filter(func(f): return f[1] < f[2])
	# en glissade murale, un grain de temps en temps contre la paroi
	t_glisse -= delta
	if heros.etat == "mur" and heros.velocity.y > 30.0 and t_glisse <= 0.0:
		t_glisse = 0.09
		_soulever(heros.position + Vector2(heros.mur * 9.0, -hasard.randf_range(4.0, 30.0)), 1, 20.0, -float(heros.mur), 1.0)


func tirer() -> void:
	graines.append([LANCEUR + Vector2(-10, 0), Vector2(-VITESSE_GRAINE, 0), false, false])


func _coup_porte(ou: Vector2, fort: bool) -> void:
	choc_mannequin = 0.3 if fort else 0.22
	eclair_mannequin = 0.05                       # deux à trois images de blanc (temps réel)
	impacts.append([ou, 0.0, fort, float(heros.sens)])
	secousse = 0.14
	secousse_amp = sepale.R.secousse_fort if fort else sepale.R.secousse
	# la gerbe part vers l'avant, en éventail autour de la ligne du coup (sens opposé au coup reçu : il traverse)
	for k in (12 if fort else 7):
		var ang := hasard.randf_range(-0.95, 0.95) * (0.8 if fort else 1.0)
		var v := Vector2(cos(ang) * heros.sens, sin(ang)) * hasard.randf_range(140.0, 280.0 if fort else 220.0)
		gerbe.append([ou, v, 0.0, hasard.randf_range(0.14, 0.26 if fort else 0.2)])
	# et quelques éclats en arrière, vers le héros (le sac se déchire un peu)
	_eclater(ou, 2 if fort else 1, -heros.sens)


func _eclater(ou: Vector2, n: int, cote: float) -> void:
	for i in n:
		eclats.append([ou, Vector2(cote * hasard.randf_range(30, 110), hasard.randf_range(-120, -20)), 0.0])


func _arret_sur_image(duree: float) -> void:
	## Arrêt sur image : le monde presque figé un instant (en temps réel), puis la vitesse d'avant.
	Engine.time_scale = 0.02 * lent_echelle
	await get_tree().create_timer(duree, true, false, true).timeout
	Engine.time_scale = lent_echelle


func _dessiner_salle() -> void:
	var bord := Color8(104, 104, 110)
	draw_rect(PROMONTOIRE, Color8(72, 72, 78))
	draw_line(PROMONTOIRE.position, PROMONTOIRE.position + Vector2(PROMONTOIRE.size.x, 0), bord)
	# colonne d'air : quelques traits qui montent
	var t := Time.get_ticks_msec() / 1000.0
	for i in 9:
		var x := COLONNE.position.x + 4 + i * 6
		var y := COLONNE.end.y - fmod(t * 90.0 + i * 47.0, COLONNE.size.y)
		draw_rect(Rect2(x, roundf(y), 1, 6), Color8(214, 206, 186, 40))
	draw_rect(Rect2(COLONNE.position.x, COLONNE.end.y - 2, COLONNE.size.x, 2), Color8(214, 206, 186, 50))
	# mannequin : un poteau, un sac de paille
	var dx := roundf(sin(choc_mannequin * 80.0) * choc_mannequin * 8.0)
	var sac := Color8(150, 128, 92) if choc_mannequin <= 0.0 else Color8(232, 214, 170)
	if eclair_mannequin > 0.0:
		sac = Color8(249, 241, 223)                     # blanc crème de la palette
	draw_rect(Rect2(MANNEQUIN.x - 1, MANNEQUIN.y - 16, 3, 16), Color8(90, 74, 60))
	draw_rect(Rect2(MANNEQUIN.x - 7 + dx, MANNEQUIN.y - 40, 14, 26), sac)
	draw_rect(Rect2(MANNEQUIN.x - 4 + dx, MANNEQUIN.y - 46, 8, 7), sac)
	# lance-graines : une gousse fixée au mur
	var gousse := Color8(110, 120, 84) if choc_lanceur <= 0.0 else Color8(232, 214, 170)
	draw_rect(Rect2(LANCEUR.x - 8, LANCEUR.y - 7, 16, 14), gousse)
	draw_rect(Rect2(LANCEUR.x - 12, LANCEUR.y - 2, 4, 4), Color8(60, 52, 48))
	for g in graines:
		draw_rect(Rect2(roundf(g[0].x) - 2, roundf(g[0].y) - 2, 4, 4), Color8(196, 168, 96) if not g[2] else Color8(242, 230, 204))
	for e in eclats:
		draw_rect(Rect2(roundf(e[0].x), roundf(e[0].y), 1, 1), Color8(242, 230, 204, int(255 * (1.0 - e[2] / 0.35))))
	# poussière de la locomotion : la pierre claire de la salle, qui s'efface
	for g in poussiere:
		var al := int(170 * (1.0 - g[2] / g[3]))
		draw_rect(Rect2(roundf(g[0].x), roundf(g[0].y), g[4], 1), Color8(150, 146, 140, al))
	# l'onde de la réception lourde : la moitié haute d'une ellipse aplatie, crème, qui s'élargit vite, s'efface,
	# et passe en pointillé
	for c in cailloux:
		var al := int(255 * clampf((c[3] - c[2]) / 0.2, 0.0, 1.0))
		draw_rect(Rect2(roundf(c[0].x), roundf(c[0].y) - c[4] + 1, c[4], c[4]), Color(c[5], al / 255.0))
	for o in ondes:
		if o[1] < 0.0:
			continue
		var k: float = o[1] / o[2]
		var rx: float = o[3] * (1.0 - pow(1.0 - k, 3.0))
		var ry := rx * 0.2
		var al := int(200 * (1.0 - k))
		for x in range(-int(rx), int(rx) + 1):
			if k > 0.5 and x % 2 != 0:
				continue
			var y := -ry * sqrt(maxf(0.0, 1.0 - pow(x / maxf(rx, 1.0), 2.0)))
			draw_rect(Rect2(roundf(o[0].x) + x, roundf(o[0].y + y) - 1, 1, 1), Color8(242, 230, 204, al))
	# chute rapide : deux traits de vitesse très discrets au-dessus de lui
	if heros.velocity.y > heros.R.chute_max + 20.0 and heros.etat == "air":
		var k := clampf((heros.velocity.y - heros.R.chute_max) / (heros.R.chute_rapide - heros.R.chute_max), 0.0, 1.0)
		for i in 2:
			var x := roundf(heros.position.x - 5.0 + i * 10.0)
			var y := roundf(heros.position.y - 62.0 - fmod(t * 300.0 + i * 13.0, 10.0))
			draw_rect(Rect2(x, y, 1, 5 + roundi(5.0 * k)), Color8(214, 206, 186, int(40 + 50 * k)))
	devant.queue_redraw()


func _dessiner_coups(c: CanvasItem) -> void:
	var creme := Color8(249, 241, 223)
	var reflet := Color8(227, 230, 227)
	# la gerbe : des traits de 1 px dans le sens de la course, qui raccourcissent
	for e in gerbe:
		var f: float = 1.0 - e[2] / e[3]
		var d: Vector2 = e[1].normalized()
		var lon := roundi(1.0 + 4.0 * f * minf(1.0, e[1].length() / 120.0))
		for k in lon:
			var p: Vector2 = e[0] - d * k
			c.draw_rect(Rect2(roundf(p.x), roundf(p.y), 1, 1), creme if k == 0 else reflet)
	# les nuages de poussière : des disques pleins, le haut éclairé, le bas plus sombre ; ils s'effacent en tramé
	for n in nuages:
		var k: float = n[2] / n[3]
		var r: float = n[4] + (n[5] - n[4]) * (1.0 - pow(1.0 - k, 2.0))
		var cx := roundf(n[0].x)
		var cy := roundf(minf(n[0].y, n[6] - r * 0.6))     # posé sur le sol, jamais dedans
		var al := 0.62 * (1.0 - k * k)
		var ri := int(ceilf(r))
		for y in range(-ri, ri + 1):
			if cy + y >= n[6]:
				break
			var dx := int(floorf(sqrt(maxf(0.0, r * r - y * y)) + 0.3))
			var col := Color8(196, 190, 178) if y < -r * 0.3 else Color8(150, 146, 140) if y < r * 0.45 else Color8(118, 114, 112)
			for x in range(-dx, dx + 1):
				if k > 0.55 and (int(cx) + x + int(cy) + y) % 2 == 0:
					continue                                  # tramé : la poussière se dissipe
				c.draw_rect(Rect2(cx + x, cy + y, 1, 1), Color(col, al))
	# l'impact : une étoile à quatre branches (pendant l'arrêt sur image), puis un anneau en pointillé
	for i in impacts:
		var o: Vector2 = Vector2(roundf(i[0].x), roundf(i[0].y))
		var t: float = i[1]
		var br := 8 if i[2] else 5
		if t < 0.06:
			# cernée de sombre (comme les sprites) : elle se lit sur la cible blanche comme sur le fond
			var cerne := Color8(38, 32, 39)              # « contour » de la palette
			var kv := floori(br * 2.0 / 3.0)
			c.draw_rect(Rect2(o.x - 2, o.y - 2, 5, 5), cerne)
			c.draw_rect(Rect2(o.x - br - 1, o.y - 1, 2 * br + 3, 3), cerne)
			c.draw_rect(Rect2(o.x - 1, o.y - kv - 1, 3, 2 * kv + 3), cerne)
			c.draw_rect(Rect2(o.x - 1, o.y - 1, 3, 3), creme)
			for k in range(2, br + 1):
				var col := creme if k * 2 <= br else reflet
				c.draw_rect(Rect2(o.x + k, o.y, 1, 1), col)
				c.draw_rect(Rect2(o.x - k, o.y, 1, 1), col)
				if k <= kv:
					c.draw_rect(Rect2(o.x, o.y + k, 1, 1), col)
					c.draw_rect(Rect2(o.x, o.y - k, 1, 1), col)
		else:
			var rayon := 3.0 + (t - 0.06) * (110.0 if i[2] else 80.0)
			var a := int(255 * (1.0 - (t - 0.06) / 0.14))
			for k in 12:
				var ang := k * TAU / 12.0
				c.draw_rect(Rect2(roundf(o.x + cos(ang) * rayon), roundf(o.y + sin(ang) * rayon * 0.8), 1, 1), Color(reflet, a / 255.0))
	if montrer_zones:
		var z := sepale.zone_active()
		if z.has_area():
			c.draw_rect(z, Color8(249, 241, 223, 50))
			c.draw_rect(z, Color8(249, 241, 223, 160), false)


func _demo_sepale() -> void:
	## Démonstration du Sépale (« -- --demo-sepale ») : les tests visuels demandés, dans l'ordre.
	## 1 l'enchaînement (jab, balayage) contre le mannequin, le souffle qui suit, l'attaque plongeante ; 2 parade normale, puis parfaite et riposte ;
	## 3 depuis le promontoire : ouvrir en plein saut, planer, accélérer, freiner, longue descente sans
	##   commande, changer de sens plusieurs fois, atterrir en planant ;
	## 4 la colonne d'air ; fermer en l'air, chute, rouvrir ; 5 l'estoc plongeant depuis le planage.
	var w := func(s: float) -> void: await get_tree().create_timer(s).timeout
	heros.position = Vector2(412, SOL)
	await w.call(0.6)
	# 1. l'enchaînement : jab, balayage (la fente du milieu retirée le 7 décembre)
	for i in 2:
		_appui("estoc")
		await w.call(0.2)
	await w.call(0.8)
	# 1 bis. juste après le balayage, un estoc ne part pas tout de suite (le souffle) ; puis un nouveau jab
	_appui("estoc")
	await w.call(0.5)
	_appui("estoc")
	await w.call(0.6)
	# 1 ter. l'estoc aérien (en montée), puis l'attaque plongeante : en l'air, bas + saut (7 décembre)
	Input.action_press("saut")
	await w.call(0.1)
	_appui("estoc")
	await w.call(0.15)
	Input.action_release("saut")
	await w.call(1.0)
	Input.action_press("saut")
	await w.call(0.25)
	Input.action_release("saut")
	await w.call(0.2)
	Input.action_press("bas")
	_appui("saut")
	await w.call(0.1)
	Input.action_release("bas")
	await w.call(1.2)
	# 2. parade : on tient avant l'arrivée (normale), puis on appuie au dernier moment (parfaite) et riposte
	heros.position = Vector2(700, SOL)
	Input.action_press("sepale")
	await w.call(0.3)
	tirer()
	await _graine_proche(-1.0)
	await w.call(0.5)
	Input.action_release("sepale")
	await w.call(0.6)
	tirer()
	await _graine_proche(10.0)
	Input.action_press("sepale")
	await w.call(0.1)
	_appui("estoc")
	await w.call(0.6)
	Input.action_release("sepale")
	await w.call(0.8)
	# 3. le promontoire : saut, ouverture en plein saut (après le sommet), planage vers la droite
	heros.position = Vector2(PROMONTOIRE.position.x + 48, PROMONTOIRE.position.y)
	heros.velocity = Vector2.ZERO
	await w.call(0.5)
	Input.action_press("droite")
	Input.action_press("saut")
	await w.call(0.12)
	Input.action_release("saut")       # saut coupé : la tête reste dans l'image
	await w.call(0.33)
	Input.action_press("sepale")       # ouvert en plein saut, en redescendant
	await w.call(1.0)
	# on lâche : il se redresse et freine, puis la longue descente
	Input.action_release("droite")
	await w.call(1.8)
	# il repart, puis changements de sens répétés, jusqu'au sol
	Input.action_press("droite")
	await w.call(0.8)
	for i in 2:
		Input.action_release("droite")
		Input.action_press("gauche")
		await w.call(0.55)
		Input.action_release("gauche")
		Input.action_press("droite")
		await w.call(0.55)
	await _au_sol()
	Input.action_release("droite")
	await w.call(0.4)
	Input.action_release("sepale")
	await w.call(0.5)
	# 4. la colonne d'air : on y entre en planant depuis le promontoire
	heros.position = Vector2(PROMONTOIRE.position.x + 48, PROMONTOIRE.position.y)
	heros.velocity = Vector2.ZERO
	await w.call(0.3)
	Input.action_press("droite")
	Input.action_press("courir")
	Input.action_press("saut")
	await w.call(0.4)
	Input.action_release("saut")
	Input.action_release("courir")
	Input.action_press("sepale")
	await _x_atteint(COLONNE.position.x + 4)
	Input.action_release("droite")
	await w.call(2.5)
	# fermer en l'air, chute, rouvrir (sans nouvelle prise d'air) ; 5. puis l'estoc plongeant, vers la gauche
	Input.action_press("gauche")
	await w.call(0.7)
	Input.action_release("sepale")
	await w.call(0.3)
	Input.action_press("sepale")
	await w.call(0.55)
	_appui("estoc")
	Input.action_release("sepale")
	await _au_sol()
	Input.action_release("gauche")
	await w.call(1.0)


func _appui(action: String) -> void:
	Input.action_press(action)
	await get_tree().create_timer(0.05).timeout
	Input.action_release(action)


func _graine_proche(distance: float) -> void:
	## Attend qu'une graine soit à « distance » px du bord du héros (-1 : qu'elle n'existe plus).
	while true:
		if distance < 0.0 and graines.is_empty():
			return
		for g in graines:
			if distance >= 0.0 and absf(g[0].x - heros.position.x) - 9.0 <= distance:
				return
		await get_tree().physics_frame


func _au_sol() -> void:
	await get_tree().physics_frame
	while not heros.is_on_floor():
		await get_tree().physics_frame


func _x_atteint(x: float) -> void:
	while heros.position.x < x and not heros.is_on_floor():
		await get_tree().physics_frame
