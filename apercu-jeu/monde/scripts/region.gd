extends Node2D
## Le Hameau des Ronces : la région jouable (docs/hameau-des-ronces.md).
##
## La région garde le héros, la caméra et l'interface ; les salles (monde/hameau/salles/salle_XX.tscn, fabriquées
## par outils/construire_region.gd) se succèdent sous elle. Chaque salle est posée à l'origine : les coordonnées du
## héros sont celles de la salle courante. Les salles extérieures partagent un repère commun (region.json) : passer
## une jonction convertit la position (local_B = local_A + origine_A − origine_B) sans toucher à la vitesse.
##
## Commandes en plus de celles du héros :  ↑ / croix haut  entrer, observer, ramasser   M / triangle  carte
## Mise au point :  F1 / F2  salle précédente / suivante   F3  lumière douce / en paliers   F4  infos
## Ligne de commande (après --) :  --salle 17   --captures=/chemin (une image par salle, puis quitte)

const REGION := "res://monde/hameau/region.json"
const ECRAN := Vector2(960, 540)

var donnees := {}
var etat := {}                  # lianes ouvertes, souvenirs ramassés… (relu par les salles à leur entrée)
var visitees := {}
var salle: Salle = null
var salle_id := ""
var heros: Heros
var sepale: Sepale
var animateur: Node2D
var camera: Camera2D
var monde: Node2D
var _voile: ColorRect
var _titre: Label
var _panneau: Label
var _compteur: Label
var _infos: Label
var _carte: Node2D
var _repit := 0.0               # juste après un passage : pas de retour immédiat vers la salle quittée
var _venu_de := ""
var _passage := false           # une porte ou une chute est en cours (fondu)
var _sur := Vector2.ZERO        # dernier appui sûr (pour revenir après une chute sans issue)
var _paliers := true
var _touches_haut := []         # ↑ et W retirés du saut quand on se tient devant quelque chose
var _haut_retire := false
var _interaction: Node = null
var _t_panneau := 0.0
var _souvenirs_total := 0


func _ready() -> void:
	add_to_group("region")
	Commandes.installer()
	for e in InputMap.action_get_events("saut"):
		if e is InputEventKey and e.physical_keycode in [KEY_UP, KEY_W]:
			_touches_haut.append(e)
	for t in [["salle_prec", KEY_F1], ["salle_suiv", KEY_F2], ["lumiere", KEY_F3], ["infos", KEY_F4]]:
		if not InputMap.has_action(t[0]):
			InputMap.add_action(t[0])
			var k := InputEventKey.new()
			k.physical_keycode = t[1]
			InputMap.action_add_event(t[0], k)
	donnees = JSON.parse_string(FileAccess.get_file_as_string(REGION))
	_souvenirs_total = int(donnees.get("souvenirs", 0))
	monde = Node2D.new()
	monde.name = "Monde"
	add_child(monde)
	heros = preload("res://heros.gd").new()
	heros.name = "Heros"
	heros.z_index = 5
	heros.floor_snap_length = 6.0         # les pentes douces : il reste collé au sol en descendant
	monde.add_child(heros)
	sepale = preload("res://sepale.gd").new()
	heros.add_child(sepale)
	animateur = preload("res://animateur_heros.gd").new()
	heros.add_child(animateur)
	heros.evenement.connect(_evenement)
	sepale.effet.connect(_effet_arme)
	camera = preload("res://monde/scripts/camera_salle.gd").new()
	camera.cible = heros
	monde.add_child(camera)
	camera.make_current()
	_interface()
	var args := OS.get_cmdline_user_args()
	_paliers = not "--lumiere-douce" in args
	var depart: Array = donnees["depart"]
	var sid: String = depart[0]
	var arr: String = depart[1]
	for a in args:
		if a.begins_with("--captures="):
			_captures(a.trim_prefix("--captures="))
			return
	var i := args.find("--salle")
	if i >= 0 and i + 1 < args.size():
		sid = args[i + 1]
		arr = ""
	entrer(sid, arr)


# --- Salles -------------------------------------------------------------------------------------------------
func _charger(sid: String) -> void:
	if salle != null:
		monde.remove_child(salle)
		salle.queue_free()
	var scene: PackedScene = load("res://monde/hameau/salles/salle_%s.tscn" % sid)
	salle = scene.instantiate()
	salle.region = self
	monde.add_child(salle)
	monde.move_child(salle, 0)
	salle_id = sid
	visitees[sid] = true
	_appliquer_lumiere()
	_interaction = null
	_rendre_haut()


## Entrer dans une salle par un point d'arrivée nommé (porte, départ), ou au meilleur endroit si le nom manque.
func entrer(sid: String, arrivee := "") -> void:
	_charger(sid)
	var p := Vector2(salle.taille.x * 0.5, salle.taille.y * 0.5)
	if salle.arrivees.has(arrivee):
		p = salle.arrivees[arrivee]
	elif salle.arrivees.has("depart"):
		p = salle.arrivees["depart"]
	elif not salle.arrivees.is_empty():
		p = salle.arrivees.values()[0]
	heros.position = p
	heros.velocity = Vector2.ZERO
	_sur = p
	camera.placer(salle.limites(ECRAN))
	_annoncer_salle()
	_venu_de = ""


## Passer par une jonction : même repère, même vitesse.
func _traverser(vers: String) -> void:
	var o_a: Vector2 = _origine(salle_id)
	var o_b: Vector2 = _origine(vers)
	var p := heros.position + o_a - o_b
	var v := heros.velocity
	var decalage := o_a - o_b
	_venu_de = salle_id
	_charger(vers)
	heros.position = p
	heros.velocity = v
	# la caméra garde son cadrage (même repère), puis la nouvelle salle la borne
	camera._pos += decalage
	camera._y_sol += decalage.y
	camera.limites_salle = salle.limites(ECRAN)
	camera.global_position = camera._pos.round()
	for n in get_tree().get_nodes_in_group("trainee"):
		n.position += decalage
	_annoncer_salle()
	_repit = 0.25
	_fondu(0.35, 0.0, 0.18)


func _origine(sid: String) -> Vector2:
	var o = donnees["salles"][sid]["origine"]
	return Vector2(o[0], o[1]) if o != null else Vector2.ZERO


func _physics_process(delta: float) -> void:
	if salle == null or _passage:
		return
	_repit = maxf(0.0, _repit - delta)
	var pieds := heros.position
	if heros.is_on_floor():
		if pieds.x > 24.0 and pieds.x < salle.taille.x - 24.0:
			_sur = pieds
	var s: Dictionary = salle.sortie_franchie(pieds, heros.velocity.y)
	if not s.is_empty() and (_repit <= 0.0 or s["vers"] != _venu_de):
		_traverser(s["vers"])
		return
	if pieds.y > salle.taille.y + 64.0:
		_chute_sans_issue()
		return
	# l'arme : les plantes touchées réagissent
	var z: Rect2 = sepale.zone_active()
	if z.has_area():
		salle.coup(z)


func _chute_sans_issue() -> void:
	_passage = true
	await _fondu(0.0, 1.0, 0.2)
	heros.position = _sur
	heros.velocity = Vector2.ZERO
	camera.placer(salle.limites(ECRAN))
	_passage = false
	_fondu(1.0, 0.0, 0.25)


func _evenement(nom: String, ou: Vector2, force: float) -> void:
	if nom == "reception_lourde" and salle != null:
		salle.vibration(ou, force)


func _effet_arme(nom: String, ou: Vector2) -> void:
	if nom == "onde" and salle != null:
		salle.vibration(ou, 1.0)


# --- Interactions : portes, choses à observer, souvenirs ---------------------------------------------------
func _process(delta: float) -> void:
	if salle == null:
		return
	if Input.is_action_just_pressed("carte"):
		_carte.visible = not _carte.visible
		_carte.queue_redraw()
	if Input.is_action_just_pressed("salle_suiv") or Input.is_action_just_pressed("salle_prec"):
		var ids: Array = donnees["salles"].keys()
		ids.sort()
		var k := ids.find(salle_id) + (1 if Input.is_action_just_pressed("salle_suiv") else -1)
		entrer(ids[posmod(k, ids.size())])
	if Input.is_action_just_pressed("lumiere"):
		_paliers = not _paliers
		_appliquer_lumiere()
		annoncer("lumière " + ("en paliers tramés" if _paliers else "douce"), 1.5)
	if Input.is_action_just_pressed("infos"):
		_infos.visible = not _infos.visible
	if Input.is_action_just_pressed("plein_ecran"):
		var plein := DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if plein else DisplayServer.WINDOW_MODE_FULLSCREEN)
	# devant quoi se tient-il ?
	var devant: Node = null
	for n in get_tree().get_nodes_in_group("interactions"):
		if n.dedans and salle.is_ancestor_of(n) and n.visible:
			devant = n
			break
	# devant une porte ou une chose à voir, ↑ (et W) ne fait plus sauter : seulement au sol et saut lâché, car
	# retirer une touche d'une action tenue la relâche (le saut serait coupé net)
	_interaction = devant
	if devant == null:
		_rendre_haut()
	elif heros.is_on_floor() and not Input.is_action_pressed("saut"):
		_retirer_haut()
	if devant != null and heros.is_on_floor() and Input.is_action_just_pressed("haut") and not _passage:
		_agir(devant)
	_t_panneau = maxf(0.0, _t_panneau - delta)
	_panneau.modulate.a = clampf(_t_panneau / 0.5, 0.0, 1.0)
	_titre.modulate.a = maxf(0.0, _titre.modulate.a - delta * 0.4) if _titre.modulate.a <= 1.0 else _titre.modulate.a - delta
	if _infos.visible:
		_infos.text = "salle %s  x %d  y %d  vx %d  vy %d  %d i/s  %s" % [salle_id, heros.position.x, heros.position.y,
				heros.velocity.x, heros.velocity.y, Engine.get_frames_per_second(), heros.etat]


func _agir(n: Node) -> void:
	match n.sorte:
		"porte":
			_passage = true
			await _fondu(0.0, 1.0, 0.22)
			entrer(n.vers, n.arrivee)
			_passage = false
			await _fondu(1.0, 0.0, 0.3)
		"observer":
			annoncer(n.texte, 5.0)
		"souvenir":
			etat["souvenir_" + n.cle] = true
			n.queue_free()
			var nb := 0
			for k in etat:
				if String(k).begins_with("souvenir_"):
					nb += 1
			_compteur.text = "souvenirs %d / %d" % [nb, _souvenirs_total]
			annoncer(n.texte, 6.0)


func _retirer_haut() -> void:
	if _haut_retire:
		return
	for e in _touches_haut:
		InputMap.action_erase_event("saut", e)
	_haut_retire = true


func _rendre_haut() -> void:
	if not _haut_retire:
		return
	for e in _touches_haut:
		InputMap.action_add_event("saut", e)
	_haut_retire = false


## Un texte en bas de l'écran (choses observées, souvenirs, lianes qui s'ouvrent).
func annoncer(texte: String, duree := 4.0) -> void:
	_panneau.text = texte
	_t_panneau = duree


func _annoncer_salle() -> void:
	_titre.text = salle.nom
	_titre.modulate.a = 2.2


func _appliquer_lumiere() -> void:
	if salle == null:
		return
	var tex: Texture2D = load("res://monde/images/decor/%s.png" % ("lumiere_paliers" if _paliers else "lumiere_douce"))
	for l in salle.find_children("*", "PointLight2D", true, false):
		l.texture = tex


# --- Interface ----------------------------------------------------------------------------------------------
func _etiquette(couche: Node, pos: Vector2, taille_police: int, couleur: Color) -> Label:
	var l := Label.new()
	l.position = pos
	l.add_theme_font_size_override("font_size", taille_police)
	l.add_theme_color_override("font_color", couleur)
	l.add_theme_color_override("font_shadow_color", Color(0.08, 0.1, 0.09, 0.8))
	l.add_theme_constant_override("shadow_offset_x", 1)
	l.add_theme_constant_override("shadow_offset_y", 1)
	couche.add_child(l)
	return l


func _interface() -> void:
	var couche := CanvasLayer.new()
	couche.layer = 10
	add_child(couche)
	_titre = _etiquette(couche, Vector2(0, 42), 16, Color8(236, 226, 196))
	_titre.size = Vector2(ECRAN.x, 24)
	_titre.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_titre.modulate.a = 0.0
	_panneau = _etiquette(couche, Vector2(150, 452), 8, Color8(232, 224, 200))
	_panneau.size = Vector2(660, 60)
	_panneau.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_panneau.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_panneau.modulate.a = 0.0
	_compteur = _etiquette(couche, Vector2(8, 6), 8, Color8(214, 206, 186))
	_compteur.text = ""
	_infos = _etiquette(couche, Vector2(8, 522), 8, Color8(214, 206, 186))
	_infos.visible = "--infos" in OS.get_cmdline_user_args()
	_carte = Node2D.new()
	_carte.visible = false
	couche.add_child(_carte)
	_carte.draw.connect(_dessiner_carte)
	_voile = ColorRect.new()
	_voile.color = Color(0.05, 0.06, 0.06, 0.0)
	_voile.size = ECRAN
	_voile.mouse_filter = Control.MOUSE_FILTER_IGNORE
	couche.add_child(_voile)


func _fondu(de: float, a: float, duree: float) -> Signal:
	_voile.color.a = de
	var t := create_tween()
	t.tween_property(_voile, "color:a", a, duree)
	return t.finished


## La carte : les salles visitées, la salle courante plus claire ; les intérieurs en petit carré sous leur salle.
func _dessiner_carte() -> void:
	var c := _carte
	c.draw_rect(Rect2(Vector2.ZERO, ECRAN), Color(0.07, 0.09, 0.08, 0.86))
	var mini := Vector2(INF, INF)
	var maxi := Vector2(-INF, -INF)
	for sid in donnees["salles"]:
		var s: Dictionary = donnees["salles"][sid]
		if s["origine"] == null:
			continue
		var o := Vector2(s["origine"][0], s["origine"][1])
		mini = mini.min(o)
		maxi = maxi.max(o + Vector2(s["largeur"], s["hauteur"]))
	var k := minf((ECRAN.x - 80.0) / (maxi.x - mini.x), (ECRAN.y - 120.0) / (maxi.y - mini.y))
	var base := Vector2(40, 70) - mini * k
	var f := ThemeDB.fallback_font
	c.draw_string(f, Vector2(40, 40), "Le Hameau des Ronces", HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color8(236, 226, 196))
	for sid in donnees["salles"]:
		var s: Dictionary = donnees["salles"][sid]
		var r: Rect2
		if s["origine"] == null:
			var p: Dictionary = donnees["salles"][s["parent"]]
			var cp := base + (Vector2(p["origine"][0], p["origine"][1]) + Vector2(p["largeur"], p["hauteur"]) * 0.5) * k
			r = Rect2(cp + Vector2(-5, 6), Vector2(10, 8))
		else:
			r = Rect2(base + Vector2(s["origine"][0], s["origine"][1]) * k, Vector2(s["largeur"], s["hauteur"]) * k)
		if not visitees.has(sid) and sid != salle_id:
			c.draw_rect(r.grow(-1), Color(0.6, 0.62, 0.55, 0.12), false, 1.0)
			continue
		var fond := Color8(155, 190, 155, 150) if sid != salle_id else Color8(212, 189, 130, 230)
		c.draw_rect(r.grow(-1), fond)
		c.draw_rect(r.grow(-1), Color8(38, 63, 55), false, 1.0)
		if s["origine"] != null:
			c.draw_string(f, r.position + Vector2(3, 10), sid, HORIZONTAL_ALIGNMENT_LEFT, -1, 8, Color8(38, 63, 55))
	if salle != null and not salle.interieur:
		var o := _origine(salle_id)
		c.draw_circle(base + (o + heros.position) * k, 2.5, Color8(242, 230, 204))
	c.draw_string(f, Vector2(40, ECRAN.y - 20), "%s — %s" % [salle_id, salle.nom if salle else ""],
			HORIZONTAL_ALIGNMENT_LEFT, -1, 8, Color8(214, 206, 186))


# --- Captures (vérification : une image par salle) ----------------------------------------------------------
func _captures(dossier: String) -> void:
	DirAccess.make_dir_recursive_absolute(dossier)
	heros.set_physics_process(false)          # le héros reste où on le pose
	var ids: Array = donnees["salles"].keys()
	ids.sort()
	var choix := []
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--seulement="):
			choix = a.trim_prefix("--seulement=").split(",")
	for sid in ids:
		if not choix.is_empty() and not sid in choix:
			continue
		entrer(sid)
		_titre.modulate.a = 0.0
		var vues := [heros.position]
		if salle.taille.x > ECRAN.x + 100:
			vues = [Vector2(0, heros.position.y), Vector2(salle.taille.x, heros.position.y)]
			if salle.taille.x > ECRAN.x * 1.8:
				vues.insert(1, Vector2(salle.taille.x * 0.5, heros.position.y))
		var n := 0
		for v in vues:
			heros.position = v if n > 0 or vues.size() > 1 else heros.position
			camera.placer(salle.limites(ECRAN))
			for i in 8:
				await get_tree().process_frame
			var img := get_viewport().get_texture().get_image()
			img.save_png("%s/salle_%s_%d.png" % [dossier, sid, n])
			print("PERF salle %s vue %d : %d appels de dessin, %d objets dessinés, %d nœuds" % [sid, n,
					Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
					Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME),
					Performance.get_monitor(Performance.OBJECT_NODE_COUNT)])
			n += 1
		heros.position = salle.arrivees.get("depart", heros.position)
	get_tree().quit()
