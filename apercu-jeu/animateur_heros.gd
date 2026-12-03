extends Node2D
## Les images du héros, choisies d'après l'état PHYSIQUE réel du corps (le parent).
## L'animateur ne touche jamais à la vitesse ni aux commandes : il regarde et montre.
##
## - Marche et course avancent d'après la DISTANCE parcourue (px_par_image) : le pied
##   d'appui recule exactement d'autant que le corps avance, sans glissade, quelle que
##   soit la vitesse (démarrage, freinage).
## - Passer de la marche à la course (et retour) garde la phase du pas : les deux cycles
##   ont leurs contacts aux mêmes images.
## - Les animations non bouclées (réception, arrêt, demi-tour) s'interrompent dès qu'une
##   commande les contredit : elles habillent le mouvement, elles ne le retiennent pas.
## - À l'arrêt, il prend la pose à 45° (celle de toutes les animations) et respire. Au bout de quelques
##   secondes, il lève la tête, regarde le sol et autour de lui (« regard ») ; toute
##   commande l'interrompt.

const FEUILLE := "res://personnage/heros_deplacements.png"
const DESCRIPTION := "res://personnage/heros_deplacements.json"
const SEUIL_COURSE := 160.0    # au-delà de la marche (125 px/s) : on court
const SEUIL_DEMI_TOUR := 100.0  # en dessous, on se retourne sans freiner
const SEUIL_SOMMET := 100.0    # |vitesse verticale| sous laquelle on est « au sommet »
const SEUIL_CHUTE := 380.0     # vitesse de chute au-delà de laquelle on tombe pour de bon
const SEUIL_ELAN := 40.0       # au-delà, on saute « en mouvement » : la cape reste couchée par la vitesse
const SEUIL_IMPACT := 300.0    # réception complète au-delà (saut entier, chute) ; en dessous, juste un tassement

var corps: Heros
var sprite: Sprite2D
var anims := {}
var taille := Vector2i(96, 96)
var nom := ""
var image := 0
var chrono := 0.0
var distance := 0.0
var fini := false
var sens := 1
var en_saut := false           # en l'air après un saut (et non après être tombé d'un rebord)
var vitrine := ""
var attente := 0.0             # temps passé immobile au repos
var attente_regard := 2.5      # lus dans la description (secondes)
var entre_regards := 4.5


func _ready() -> void:
	corps = get_parent()
	var meta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DESCRIPTION))
	taille = Vector2i(int(meta["taille_image"][0]), int(meta["taille_image"][1]))
	for a in meta["animations"]:
		var durees: Array[float] = []
		for d in a["durees_ms"]:
			durees.append(float(d) / 1000.0)
		anims[a["nom"]] = {"ligne": int(a["ligne"]), "images": int(a["images"]), "boucle": bool(a["boucle"]),
				"durees": durees, "px": float(a.get("px_par_image", 0))}
	attente_regard = float(meta.get("attente_regard", attente_regard))
	entre_regards = float(meta.get("entre_regards", entre_regards))
	sprite = Sprite2D.new()
	sprite.texture = _texture()
	sprite.centered = false
	sprite.region_enabled = true
	sprite.offset = Vector2(-float(meta["axe_x"]), -float(meta["sol_y"]))
	add_child(sprite)
	corps.a_saute.connect(_saute)
	corps.a_atterri.connect(_atterrit)
	jouer("repos")


func _texture() -> Texture2D:
	if ResourceLoader.exists(FEUILLE):
		return load(FEUILLE)
	return ImageTexture.create_from_image(Image.load_from_file(ProjectSettings.globalize_path(FEUILLE)))


func jouer(n: String, garder_phase := false, depart := 0) -> void:
	if n == nom:
		return
	var a: Dictionary = anims[n]
	image = (image % a["images"]) if garder_phase else depart
	if not garder_phase:
		distance = 0.0
	nom = n
	chrono = 0.0
	fini = false


func montrer(n: String) -> void:
	## Vitrine : joue une animation telle quelle, en boucle ; bouger reprend la main.
	vitrine = n
	nom = ""
	jouer(n)


func _process(delta: float) -> void:
	var vx := corps.velocity.x
	var dir := corps.direction
	if vitrine != "":
		if dir != 0.0 or Input.is_action_just_pressed("saut"):
			vitrine = ""
		else:
			_avancer_vitrine(delta)
			_afficher()
			return
	_orienter(dir, vx)
	if corps.is_on_floor():
		_au_sol(dir, absf(vx))
	else:
		_en_l_air(corps.velocity.y)
	if nom in ["repos", "regard"]:
		attente += delta
	else:
		attente = 0.0
	_avancer(delta, absf(vx))
	_afficher()


func _orienter(dir: float, vx: float) -> void:
	if dir == 0.0 or signf(dir) == sens:
		return
	if nom == "demi_tour":
		return
	# demi-tour lancé au sol : on freine encore une image dans l'ancien sens, puis on se retourne
	if corps.is_on_floor() and absf(vx) > SEUIL_DEMI_TOUR and nom in ["marche", "course", "arret", "arret_marche"]:
		jouer("demi_tour")
	else:
		sens = int(signf(dir))


func _au_sol(dir: float, v: float) -> void:
	match nom:
		"demi_tour":
			if image >= 1 and dir != 0.0:
				sens = int(signf(dir))       # deuxième image : déjà retourné
			if not fini:
				return
		"reception":
			# l'impact (première image) se voit toujours ; ensuite marcher l'interrompt
			if not fini and (dir == 0.0 or image == 0):
				return
		"reception_course":
			if not fini:
				return
		"arret", "arret_marche":
			if not fini and dir == 0.0:
				return
		"elan", "elan_c":
			return
	if v < 4.0:
		if nom == "course":
			jouer("arret")
		elif nom == "marche":
			jouer("arret_marche")
		else:
			_reposer()
	elif dir == 0.0 and nom == "course":
		jouer("arret")                   # on lâche en pleine allure : le pied se plante, la cape continue
	elif dir == 0.0 and nom == "marche":
		jouer("arret_marche")            # le même arrêt, plus doux
	elif dir == 0.0 and nom == "reception_course":
		jouer("arret")                   # on lâche en retombant d'un saut en pleine course
	elif dir == 0.0 and nom == "reception":
		jouer("arret_marche")
	elif dir == 0.0 and nom in ["arret", "arret_marche", "repos", "regard"]:
		pass
	elif v > SEUIL_COURSE:
		jouer("course", nom == "marche")
	else:
		jouer("marche", nom == "course")


func _reposer() -> void:
	## Immobile : la pose à 45° qui respire, puis de temps en temps le regard.
	match nom:
		"repos":
			if attente >= attente_regard:
				jouer("regard")
		"regard":
			if fini:
				attente = attente_regard - entre_regards
				jouer("repos")
		_:
			attente = 0.0
			jouer("repos")


func _vol(n: String) -> String:
	## En l'air, la variante « en mouvement » (suffixe _c) quand le corps file à l'horizontale.
	return n + "_c" if absf(corps.velocity.x) > SEUIL_ELAN and anims.has(n + "_c") else n


func _base(n: String) -> String:
	return n.trim_suffix("_c")


func _jouer_vol(n: String) -> void:
	# passer d'une variante à l'autre en plein vol (on lâche ou on reprend la direction)
	# garde l'image en cours : pas de saut d'image
	var v := _vol(n)
	if _base(nom) == n and v != nom:
		var i := image
		var c := chrono
		nom = ""
		jouer(v)
		image = mini(i, anims[v]["images"] - 1)
		chrono = c
	else:
		jouer(v)


func _en_l_air(vy: float) -> void:
	var b := _base(nom)
	if b == "elan" and not fini:
		return
	if b == "elan":
		_jouer_vol("decollage")
		return
	if b == "decollage" and not fini and vy < 0.0:
		_jouer_vol("decollage")
		return
	if en_saut and vy < -SEUIL_SOMMET:
		_jouer_vol("montee")
	elif en_saut and vy < SEUIL_SOMMET:
		_jouer_vol("sommet")
	elif vy > SEUIL_CHUTE:
		jouer("chute")
	elif vy > 0.0 or not en_saut:
		if nom != "chute":
			_jouer_vol("descente")


func _saute() -> void:
	en_saut = true
	vitrine = ""
	nom = ""
	jouer(_vol("elan"))


func _atterrit(vy: float) -> void:
	en_saut = false
	if absf(corps.velocity.x) > SEUIL_COURSE and corps.direction != 0.0:
		jouer("reception_course")
	elif vy > SEUIL_IMPACT:
		jouer("reception")
	else:
		jouer("reception", false, 2)       # petit saut : le tassement seul, sans l'impact


func _avancer(delta: float, v: float) -> void:
	var a: Dictionary = anims[nom]
	if a["px"] > 0.0:
		distance += v * delta
		while distance >= a["px"]:
			distance -= a["px"]
			image = (image + 1) % a["images"]
		return
	_avancer_temps(delta, a)


func _avancer_temps(delta: float, a: Dictionary) -> void:
	if fini:
		return
	chrono += delta
	var durees: Array = a["durees"]
	while chrono >= durees[image]:
		chrono -= durees[image]
		if image < a["images"] - 1:
			image += 1
		elif a["boucle"]:
			image = 0
		else:
			fini = true
			return


func _avancer_vitrine(delta: float) -> void:
	var a: Dictionary = anims[nom]
	if a["px"] > 0.0:
		# en vitrine, marche et course avancent à leur vitesse nominale
		var vitesse := Heros.MARCHE if nom == "marche" else Heros.COURSE
		_avancer(delta, vitesse)
	else:
		_avancer_temps(delta, a)
		if fini:
			image = 0
			fini = false


func _afficher() -> void:
	var a: Dictionary = anims[nom]
	sprite.region_rect = Rect2(image * taille.x, a["ligne"] * taille.y, taille.x, taille.y)
	# retourné vers la gauche autour de la colonne des pieds (même pixel d'appui dans les deux sens)
	scale.x = sens
	position.x = 0.0 if sens > 0 else 1.0
