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
## - Quand l'arme (sepale.gd) est dans un de ses états, ses animations prennent la main (seconde feuille,
##   heros_sepale.png, cases de 208 × 152). Les coups et la parade suivent le minutage du jeu (phases
##   étirées) ; le planage choisit sa case dans une table (inclinaison du corps et du Sépale, deux ressorts
##   amortis dans sepale.gd), garde la phase de sa boucle d'une case à l'autre, et bat plus vite quand on va vite.

const FEUILLE := "res://personnage/heros_deplacements.png"
const DESCRIPTION := "res://personnage/heros_deplacements.json"
const FEUILLE_ARME := "res://personnage/heros_sepale.png"
const DESCRIPTION_ARME := "res://personnage/heros_sepale.json"
const SEUIL_COURSE := 160.0 * Heros.VIF    # au-delà de la marche (144 px/s) : on court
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
var feuilles := []             # {texture, taille, offset} : 0 déplacements, 1 arme
var feuille := -1
var sepale: Node = null
var arme := false              # l'arme a la main à cette image
var vent := []                 # pixels de vent le long de la corolle (planage) : [x, y, âge]
var hasard := RandomNumberGenerator.new()
## Locomotion (7 décembre, docs/locomotion.md) : glissade murale et ruée n'ont pas encore leurs poses dessinées.
## En attendant, chacune tient UNE image existante (provisoire, à remplacer par les planches à venir) :
## images de secours si la feuille n'a pas les rangées « ruee », « glissade_mur », « glissade_cede »
const PROVISOIRE := {"mur": ["descente", 1], "ruee": ["course", 2]}
var special := ""               # « mur » ou « ruee » : l'image provisoire est tenue
var trainee: Node2D             # la traînée de la ruée (silhouettes qui s'effacent), dessinée dans le monde
var fantomes := []              # [position, région, sens, âge]
var t_fantome := 0.0


func _ready() -> void:
	corps = get_parent()
	hasard.seed = 7
	var meta := _charger(DESCRIPTION, FEUILLE, 0)
	attente_regard = float(meta.get("attente_regard", attente_regard))
	entre_regards = float(meta.get("entre_regards", entre_regards))
	if FileAccess.file_exists(DESCRIPTION_ARME):
		_charger(DESCRIPTION_ARME, FEUILLE_ARME, 1)
	sepale = corps.sepale
	sprite = Sprite2D.new()
	sprite.centered = false
	sprite.region_enabled = true
	add_child(sprite)
	trainee = Node2D.new()
	# silhouettes unies, crème de la palette : une trace de vitesse, pas des copies du héros (yeux, détails)
	var sh := Shader.new()
	sh.code = "shader_type canvas_item;\nvoid fragment() { COLOR = vec4(0.949, 0.902, 0.8, texture(TEXTURE, UV).a * COLOR.a); }"
	var mat := ShaderMaterial.new()
	mat.shader = sh
	trainee.material = mat
	trainee.draw.connect(_dessiner_trainee)
	_poser_trainee.call_deferred()
	corps.a_saute.connect(_saute)
	corps.a_atterri.connect(_atterrit)
	jouer("repos")


func _poser_trainee() -> void:
	## Dans la salle, juste avant le héros : devant le fond, derrière le héros (dessin dans l'ordre de l'arbre).
	var salle := corps.get_parent()
	if salle == null:
		add_child(trainee)
		return
	salle.add_child(trainee)
	salle.move_child(trainee, corps.get_index())


func _charger(description: String, chemin: String, f: int) -> Dictionary:
	var meta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(description))
	var actif: Dictionary = meta.get("actif", {})
	var tenue: Dictionary = meta.get("tenue", {})
	for a in meta["animations"]:
		var durees: Array[float] = []
		for d in a["durees_ms"]:
			durees.append(float(d) / 1000.0)
		anims[a["nom"]] = {"ligne": int(a["ligne"]), "images": int(a["images"]), "boucle": bool(a["boucle"]),
				"durees": durees, "px": float(a.get("px_par_image", 0)), "f": f, "actif": actif.get(a["nom"], []),
				"tenue": int(tenue.get(a["nom"], int(actif.get(a["nom"], [0])[0]) + 1))}
	feuilles.append({"texture": _texture(chemin),
			"taille": Vector2i(int(meta["taille_image"][0]), int(meta["taille_image"][1])),
			"offset": Vector2(-float(meta["axe_x"]), -float(meta["sol_y"]))})
	if f == 0:
		taille = feuilles[0]["taille"]
	return meta


func _texture(chemin: String) -> Texture2D:
	if ResourceLoader.exists(chemin):
		return load(chemin)
	return ImageTexture.create_from_image(Image.load_from_file(ProjectSettings.globalize_path(chemin)))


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
	var n_arme: String = sepale.anim() if sepale != null else ""
	if n_arme != "":
		vitrine = ""
		arme = true
		_arme(n_arme, delta, dir)
		_afficher()
		return
	if arme:
		# l'arme rend la main : on repart de l'état réel du corps (repos, marche, chute…)
		arme = false
		nom = ""
		if not corps.is_on_floor():
			en_saut = false
	if vitrine != "":
		if dir != 0.0 or Input.is_action_just_pressed("saut"):
			vitrine = ""
		else:
			_avancer_vitrine(delta)
			_afficher()
			return
	_fantomes(delta)
	if corps.etat in PROVISOIRE:
		_tenir(corps.etat, delta)
		_afficher()
		return
	if special != "":
		special = ""
		nom = ""                           # on repart de l'état réel du corps
		if not corps.is_on_floor():
			en_saut = corps.velocity.y < 0.0
	if corps.saut_mural and corps.blocage > 0.0 and vx != 0.0:
		sens = int(signf(vx))              # juste après un saut mural, il regarde où il part (pas vers le mur)
	else:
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
		_derapage(absf(vx))
	else:
		sens = int(signf(dir))


const ACCROUPI := ["accroupi_entree", "accroupi", "accroupi_marche", "accroupi_pli1", "accroupi_pli2",
		"accroupi_marche_pli1", "accroupi_marche_pli2"]
const PAS_PLI := 0.07           # s entre deux états de la pointe pliée (levée, à moitié, écrasée)
var pli := 0                    # 0 : pointe levée ; 1, 2 : pliée sous un plafond bas
var t_pli := 0.0


## Accroupi (8 décembre) : l'entrée se joue entière, puis le repos (il respire) ou la marche accroupie (au pas,
## d'après la distance) ; quand il se relève, la sortie, puis la locomotion debout reprend. Rend vrai s'il a
## décidé de l'image.
func _accroupi(v: float) -> bool:
	if corps.accroupi:
		if nom == "reception_lourde" and image <= 1 and not fini:
			return true                    # l'impact d'une chute se voit, puis il s'accroupit
		if nom == "accroupi_entree":
			if fini:
				_jouer_accroupi("accroupi_marche" if v > 4.0 else "accroupi")
			return true
		if not nom in ACCROUPI:
			pli = 0
			jouer("accroupi_entree")
		else:
			_jouer_accroupi("accroupi_marche" if v > 4.0 else "accroupi")
		return true
	pli = 0
	if nom in ACCROUPI:
		jouer("accroupi_sortie")
		return true
	if nom == "accroupi_sortie" and not fini:
		return true
	return false


## Sous un plafond bas, la pointe de la capuche se plie contre lui en deux temps (et se relève de même dehors) ;
## on passe d'une rangée à l'autre à la même image : le pas et la respiration continuent.
func _jouer_accroupi(base: String) -> void:
	var cible := 2 if corps.plafond_bas() else 0
	t_pli += get_process_delta_time()
	if pli == cible:
		t_pli = 0.0
	elif t_pli >= PAS_PLI:
		t_pli = 0.0
		pli += signi(cible - pli)
	var n := base if pli == 0 else "%s_pli%d" % [base, pli]
	if not anims.has(n):
		n = base
	var meme := nom.split("_pli")[0] == base
	var c := chrono
	jouer(n, meme)
	if meme:
		chrono = c                     # la même image continue : seule la pointe a changé


func _au_sol(dir: float, v: float) -> void:
	if anims.has("accroupi") and _accroupi(v):
		return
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
		"reception_lourde":
			# l'impact et le fond (deux premières images) se voient toujours
			if not fini and (dir == 0.0 or image <= 1):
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
			_derapage(v)
		elif nom == "marche":
			jouer("arret_marche")
		else:
			_reposer()
	elif dir == 0.0 and nom == "course":
		jouer("arret")                   # on lâche en pleine allure : le pied se plante, la cape continue
		_derapage(v)
	elif dir == 0.0 and nom == "marche":
		jouer("arret_marche")            # le même arrêt, plus doux
	elif dir == 0.0 and nom == "reception_course":
		jouer("arret")                   # on lâche en retombant d'un saut en pleine course
	elif dir == 0.0 and nom in ["reception", "reception_lourde"]:
		jouer("arret_marche")
	elif dir == 0.0 and nom in ["arret", "arret_marche", "repos", "regard"]:
		pass
	elif v > SEUIL_COURSE:
		jouer("course", nom == "marche")
	else:
		jouer("marche", nom == "course")


func _derapage(v: float) -> void:
	## Le pied avant se plante : un peu de poussière devant lui (la salle la dessine).
	corps.evenement.emit("derapage", corps.position + Vector2(sens * 8.0, 0.0), clampf(v / Heros.COURSE, 0.0, 1.0))


func _tenir(e: String, delta: float) -> void:
	## Glissade murale ou ruée (7 décembre, retour de Raph : leurs poses dessinées, anim_heros.py) : la ruée se joue une fois (la
	## dernière image tenue), la glissade boucle, puis tremble quand les mains cèdent (corps.fatigue). Il regarde à
	## l'opposé du mur, ou dans le sens de la ruée. Sans ces rangées dans la feuille : l'image provisoire, tenue.
	special = e
	vitrine = ""
	sens = corps.sens_ruee if e == "ruee" else corps.sens
	var n := e
	if e == "mur":
		n = "glissade_cede" if corps.fatigue > 0.0 else "glissade_mur"
	if anims.has(n):
		jouer(n)
		_avancer_temps(delta, anims[n])
		return
	var p: Array = PROVISOIRE[e]
	if nom != p[0] or image != p[1]:
		nom = p[0]
		image = p[1]
		chrono = 0.0
	fini = true


func _fantomes(delta: float) -> void:
	## La traînée de la ruée : une silhouette unie tous les 40 ms, qui s'efface en 0,14 s (trois au plus).
	for f in fantomes:
		f[3] += delta
	fantomes = fantomes.filter(func(f): return f[3] < 0.14)
	t_fantome -= delta
	if corps.etat == "ruee" and t_fantome <= 0.0 and feuille >= 0:
		t_fantome = 0.04
		fantomes.append([corps.global_position, sprite.region_rect, sens, 0.0, feuille])
	trainee.queue_redraw()


func _dessiner_trainee() -> void:
	for f in fantomes:
		var fe: Dictionary = feuilles[f[4]]
		trainee.draw_set_transform(f[0] + Vector2(0.0 if f[2] > 0 else 1.0, 0.0), 0.0, Vector2(f[2], 1.0))
		var r: Rect2 = f[1]
		var a: float = 0.35 * (1.0 - f[3] / 0.14)
		trainee.draw_texture_rect_region(fe["texture"], Rect2(fe["offset"], r.size), r, Color(1.0, 0.9, 0.75, a))
	trainee.draw_set_transform(Vector2.ZERO)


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
	if arme:
		return                             # l'arme a la main (saut depuis la garde) : elle enchaîne
	vitrine = ""
	nom = ""
	jouer(_vol("elan"))


func _atterrit(vy: float) -> void:
	en_saut = false
	if arme:
		return                             # atterrissage plané : c'est l'arme qui le montre
	if vy > corps.R.seuil_lourde and anims.has("reception_lourde"):
		jouer("reception_lourde")          # chute rapide ou longue : la réception, pliée plus bas (8 décembre)
	elif absf(corps.velocity.x) > SEUIL_COURSE and corps.direction != 0.0:
		jouer("reception_course")
	elif vy > SEUIL_IMPACT:
		jouer("reception")
	else:
		jouer("reception", false, 2)       # petit saut : le tassement seul, sans l'impact


# --- L'arme ---------------------------------------------------------------------------------------------
func _arme(n: String, delta: float, dir: float) -> void:
	if n == "planage":
		n = _case_planage(dir)
	elif n in ["fermeture_vol", "atterrissage_plane"] and dir != 0.0:
		sens = int(signf(dir))
	if n != nom:
		var garder := n.begins_with("plane_") and nom.begins_with("plane_")
		var i := image
		var c := chrono
		nom = n
		image = sepale.depart_anim if n == "deploiement" else 0
		chrono = 0.0
		fini = false
		if garder:
			# d'une case à l'autre de la table, la boucle garde sa phase : pas de saut d'image
			image = i % anims[n]["images"]
			chrono = c
	if nom == "plongee":
		sens = sepale.sens_plonge                  # le piqué en diagonale part du côté choisi (joystick ou devant)
	var a: Dictionary = anims[nom]
	var p: Vector2 = sepale.progression()
	if p.x < 0.0 or nom == "deploiement" or nom.begins_with("plane_") or nom == "demi_tour_vol":
		var vite := 1.0
		if nom.begins_with("plane_"):
			vite = 1.0 + 0.35 * absf(corps.velocity.x) / (150.0 * Heros.VIF)     # plus vite quand on va vite (cadence inchangée)
		_avancer_temps(delta * vite, a)
	else:
		image = _image_de(a, int(p.x), p.y)
		if int(p.x) == 1 and sepale.a_touche and a["actif"].size() == 2 and int(a["actif"][1]) >= 2:
			# le coup a touché : l'arrêt sur image tient l'extension et son éclat, pas l'image de traînée
			image = maxi(image, int(a["tenue"]))
	_vent(delta)


func _case_planage(dir: float) -> String:
	if nom == "deploiement" and not fini:
		return "deploiement"                       # le déploiement va jusqu'au bout (prise d'air, rebond)
	if nom == "demi_tour_vol":
		if image >= 1 and dir != 0.0:
			sens = int(signf(dir))                 # deuxième image : déjà retourné
		if not fini:
			return "demi_tour_vol"
	elif dir != 0.0 and int(signf(dir)) != sens:
		return "demi_tour_vol"
	if sepale.descente():
		return "plane_descente"
	var b := clampi(roundi(2.0 * sepale.incl * sens), -2, 2)
	var c := clampi(clampi(roundi(2.0 * sepale.incl_s * sens), -2, 2), b - 1, b + 1)
	return "plane_%s%d_%s%d" % ["+" if b >= 0 else "-", absi(b), "+" if c >= 0 else "-", absi(c)]


func _image_de(a: Dictionary, phase: int, avance: float) -> int:
	## L'image d'une animation de l'arme, d'après la phase du jeu : anticipation, coup, récupération
	## (repères « actif » de la description) ; chaque phase étire ses images à sa durée de jeu.
	var n: int = a["images"]
	var debut := 0
	var fin := n
	var act: Array = a["actif"]
	if act.size() == 2:
		var bornes := [0, int(act[0]), int(act[0]) + int(act[1]), n]
		debut = bornes[clampi(phase, 0, 2)]
		fin = bornes[clampi(phase, 0, 2) + 1]
	var total := 0.0
	for i in range(debut, fin):
		total += a["durees"][i]
	var cumul := 0.0
	for i in range(debut, fin):
		cumul += a["durees"][i]
		if cumul / total > avance:
			return i
	return fin - 1


func _vent(delta: float) -> void:
	## Quelques pixels de vent qui filent le long de la corolle quand il plane (discrets, à l'horloge du jeu).
	for v in vent:
		v[2] += delta
		v[0] -= 70.0 * delta
		v[1] -= 40.0 * delta
	vent = vent.filter(func(v): return v[2] < 0.3)
	if nom.begins_with("plane_") and hasard.randf() < delta * 5.0:
		vent.append([hasard.randf_range(-6.0, 18.0), hasard.randf_range(-74.0, -66.0), 0.0])
	queue_redraw()


func _draw() -> void:
	for v in vent:
		var x := roundf(v[0])
		var y := roundf(v[1])
		var c := Color8(242, 230, 204, int(150 * (1.0 - v[2] / 0.3)))
		draw_rect(Rect2(x, y, 2, 1), c)


func _avancer(delta: float, v: float) -> void:
	var a: Dictionary = anims[nom]
	if a["px"] > 0.0:
		# le pas dessiné, étiré à la vitesse du jeu : la cadence des images reste celle du dessin
		var px: float = a["px"] * Heros.RYTHME_DESSIN
		distance += v * delta
		while distance >= px:
			distance -= px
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
	if a["f"] != feuille:
		feuille = a["f"]
		sprite.texture = feuilles[feuille]["texture"]
		sprite.offset = feuilles[feuille]["offset"]
	var tl: Vector2i = feuilles[feuille]["taille"]
	var h := float(tl.y)
	if feuille == 1 and sepale != null and sepale.etat == "estoc":
		# l'aiguille ne traverse jamais le sol : pendant les coups, rien ne se dessine sous le sol qui est sous
		# les pieds (2 px de marge : la semelle)
		var sol_y := -float(feuilles[feuille]["offset"].y)
		h = minf(h, sol_y + sepale.sol_sous(h - sol_y) + 2.0)
	sprite.region_rect = Rect2(image * tl.x, a["ligne"] * tl.y, tl.x, h)
	corps.sens = sens
	# retourné vers la gauche autour de la colonne des pieds (même pixel d'appui dans les deux sens)
	scale.x = sens
	position.x = 0.0 if sens > 0 else 1.0
