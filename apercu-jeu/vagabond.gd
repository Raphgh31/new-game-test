extends CharacterBody2D
## Le héros, pour tester ses animations : marche, course, saut, plané,
## attaque et parade. Les images viennent de personnage/sprites.png, découpées
## selon personnage/sprites.json (durée propre à chaque image).

const MARCHE := 44.0     # le pied d'appui recule de 10 px par pas en 0,225 s
const ACCEL := 300.0
const FREIN := 420.0
const DEMI_TOUR := 900.0
const ACCEL_AIR := 380.0
const COURSE := 90.0     # 14 px par appui en 0,155 s
const IMPULSION := -255.0
const GRAVITE := 760.0
const CHUTE_PLANEE := 26.0
const ATTENTE_SOUPIR := 6.0

var anim: AnimatedSprite2D
var visuel: Node2D
var etat := "libre"        # libre, attaque, parade, atterrissage, vitrine
var plane := false
var en_l_air := false
var attente := 0.0
var noms: Array[String] = []


func _ready() -> void:
	visuel = Node2D.new()
	add_child(visuel)
	anim = AnimatedSprite2D.new()
	anim.centered = false
	visuel.add_child(anim)
	_charger_images()
	var forme := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = Vector2(12, 30)
	forme.shape = rect
	forme.position = Vector2(0, -15)
	add_child(forme)
	anim.animation_finished.connect(_fin_animation)
	jouer("repos")


func _charger_images() -> void:
	var meta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://personnage/sprites.json"))
	var chemin := "res://personnage/sprites.png"
	var tex: Texture2D
	if ResourceLoader.exists(chemin):
		tex = load(chemin)
	else:
		tex = ImageTexture.create_from_image(Image.load_from_file(ProjectSettings.globalize_path(chemin)))
	var taille: Array = meta["taille_image"]
	var frames := SpriteFrames.new()
	for a in meta["animations"]:
		var nom: String = a["nom"]
		noms.append(nom)
		frames.add_animation(nom)
		frames.set_animation_speed(nom, 100)     # durée relative = millisecondes / 10
		frames.set_animation_loop(nom, a["boucle"])
		var durees: Array = a["durees_ms"]
		for i in int(a["images"]):
			var morceau := AtlasTexture.new()
			morceau.atlas = tex
			morceau.region = Rect2(i * taille[0], int(a["ligne"]) * taille[1], taille[0], taille[1])
			frames.add_frame(nom, morceau, durees[i] / 10.0)
	if frames.has_animation("default"):
		frames.remove_animation("default")
	anim.sprite_frames = frames
	# les pieds du personnage tombent sur l'origine du nœud
	anim.offset = Vector2(-float(meta["axe_x"]), -float(meta["sol_y"]))


func jouer(nom: String, depuis_le_debut := false) -> void:
	if nom != "marche" and nom != "course":
		anim.speed_scale = 1.0
	if depuis_le_debut or anim.animation != nom or not anim.is_playing():
		anim.play(nom)
		if depuis_le_debut:
			anim.frame = 0


func vitrine(nom: String) -> void:
	## Joue une animation telle quelle, en boucle, pour la regarder.
	etat = "vitrine"
	plane = false
	anim.play(nom)
	anim.frame = 0


func _physics_process(delta: float) -> void:
	var dir := Input.get_axis("gauche", "droite")
	var court := Input.is_action_pressed("courir")

	if not is_on_floor():
		velocity.y += GRAVITE * delta
		if plane:
			velocity.y = minf(velocity.y, CHUTE_PLANEE)

	match etat:
		"vitrine":
			velocity.x = 0.0
			if dir != 0.0 or Input.is_action_just_pressed("saut") or Input.is_action_just_pressed("attaque") \
					or Input.is_action_just_pressed("parade"):
				etat = "libre"
		"attaque":
			velocity.x = move_toward(velocity.x, 0.0, 500.0 * delta)
		"parade":
			velocity.x = move_toward(velocity.x, 0.0, 600.0 * delta)
			if anim.animation in ["parade_entree", "parade_tenue"] and not Input.is_action_pressed("parade"):
				jouer("parade_sortie")
			elif anim.animation == "parade_tenue" and Input.is_action_just_pressed("choc"):
				velocity.x = -45.0 * visuel.scale.x
				jouer("parade_choc", true)
		"atterrissage":
			velocity.x = dir * MARCHE * 0.5
			if dir != 0.0 or Input.is_action_just_pressed("saut"):
				etat = "libre"
		_:
			pass

	if etat in ["libre", "atterrissage"]:
		_deplacements(dir, court)

	var avant := en_l_air
	move_and_slide()
	en_l_air = not is_on_floor()
	if avant and not en_l_air and etat in ["libre", "attaque"]:
		plane = false
		if etat == "libre":
			etat = "atterrissage"
			jouer("atterrissage", true)


func _deplacements(dir: float, court: bool) -> void:
	var cible := dir * (COURSE if court else MARCHE)
	var a := ACCEL_AIR if not is_on_floor() else (FREIN if dir == 0.0 else (DEMI_TOUR if velocity.x * dir < 0.0 else ACCEL))
	velocity.x = move_toward(velocity.x, cible, a * get_physics_process_delta_time())
	# les pieds ne patinent pas : la marche et la course suivent la vitesse réelle
	if anim.animation == "marche":
		anim.speed_scale = clampf(absf(velocity.x) / MARCHE, 0.35, 1.25)
	elif anim.animation == "course":
		anim.speed_scale = clampf(absf(velocity.x) / COURSE, 0.35, 1.25)
	else:
		anim.speed_scale = 1.0
	if dir != 0.0:
		visuel.scale.x = signf(dir)

	if Input.is_action_just_pressed("attaque"):
		etat = "attaque"
		plane = false
		jouer("attaque", true)
		return
	if Input.is_action_just_pressed("parade") and is_on_floor():
		etat = "parade"
		jouer("parade_entree", true)
		return
	if Input.is_action_just_pressed("saut") and is_on_floor():
		velocity.y = IMPULSION
		etat = "libre"
		jouer("montee", true)
		return

	if not is_on_floor():
		attente = 0.0
		var tient := Input.is_action_pressed("saut")
		if velocity.y > 0.0 and tient and not plane:
			plane = true
			jouer("ouverture", true)
		elif plane and not tient:
			plane = false
			jouer("fermeture", true)
		elif not plane and anim.animation not in ["montee", "fermeture"] and velocity.y > 0.0:
			jouer("chute")
		return

	if etat == "atterrissage":
		return
	if dir == 0.0 and absf(velocity.x) > 6.0:
		attente = 0.0
		jouer("course" if absf(velocity.x) > MARCHE * 1.2 else "marche")
		return
	if dir == 0.0:
		attente += get_physics_process_delta_time()
		if attente > ATTENTE_SOUPIR and anim.animation != "soupir":
			attente = -4.0
			jouer("soupir", true)
		elif anim.animation != "soupir" or not anim.is_playing():
			jouer("repos")
	else:
		attente = 0.0
		jouer("course" if court and absf(velocity.x) > MARCHE * 1.2 else "marche")


func _fin_animation() -> void:
	match anim.animation:
		"attaque":
			etat = "libre"
		"parade_entree":
			jouer("parade_tenue")
		"parade_choc":
			jouer("parade_tenue" if Input.is_action_pressed("parade") else "parade_sortie")
		"parade_sortie":
			etat = "libre"
		"atterrissage":
			etat = "libre"
		"ouverture":
			if plane:
				jouer("planer")
		"fermeture":
			jouer("chute")
		"soupir":
			jouer("repos")
		_:
			if etat == "vitrine":
				anim.play(anim.animation)
