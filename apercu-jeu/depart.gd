extends Node2D
## Le lieu de départ (10 décembre 2026) : la cabane du héros au bord de la gorge, à l'aube.
##
## Un seul écran (960 × 540) : la référence de Raph restituée puis allégée (art/decors/depart/), en trois plans nets
## (decors/depart/plans.json) : le fond (ciel, montagne, château) se décale de ±10 px selon la place du héros, le
## milieu (sapins, forêt, gorge) de ±5 px, le premier plan (cabane, sol, pont, rebord, grands arbres) est fixe, comme
## ce qui passe devant le héros. Chaque plan est posé au pixel entier (aucun flou). Le héros ne marche que sur le
## tracé (decors/depart/lieu.json) : le perron, ses marches, le chemin, le pont, le rebord de droite. Il n'a pas
## encore le Sépale (docs/premier-monde.md : il le reçoit plus loin).
##
## Ce qui vit : les deux cascades, la fumée de la cheminée, la lueur des lanternes et des fenêtres, des lucioles,
## de la poussière sous les pas.
##
## Clavier : ← → marcher · Maj courir · Espace sauter · E ruée · ↓ s'accroupir · R retour · F11 plein écran.
## Manette : croix sauter, joystick, R2 courir, L1 ruée, Options retour.
## `--demo`, `--demo-sepale` ou `--salle-grise` (après `--`) : la salle grise (apercu.tscn), pour les outils.

@export var dossier := "res://decors/depart/"   ## le lieu : ses plans, son tracé, ses lumières
const HAUTEUR := 540            ## (repli) hauteur d'un lieu sans « monde » dans plans.json
const SUIVI := 3.0               ## raideur du glissement des plans (par seconde) : ils suivent le héros en douceur

var heros: Heros
var animateur: Node2D
var monde: Node2D
var effets: Node2D
var lueurs: Node2D               # lueurs des lanternes et des fenêtres, en lumière additive
var devant: Node2D
var plans := []                  # [Sprite2D, amplitude, marge]
var cascades := []               # [Sprite2D, images, par seconde]
var lieu: Dictionary
var largeur_monde := 960.0
var hauteur_monde := 540.0
var camera: Camera2D
var v := 0.0                     # place du héros, de -1 (tout à gauche) à 1 (tout à droite), lissée
var t := 0.0
var fumee := []                  # [position, vitesse, âge, vie, rayon]
var lucioles := []               # [position, phase, vitesse]
var poussiere := []              # [position, vitesse, âge, vie]
var prochaine_bouffee := 0.0
var hasard := RandomNumberGenerator.new()


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	if "--demo" in args or "--demo-sepale" in args or "--salle-grise" in args:
		get_tree().change_scene_to_file.call_deferred("res://apercu.tscn")
		return
	hasard.seed = 10
	preload("res://apercu.gd").new()._touches()
	lieu = JSON.parse_string(FileAccess.get_file_as_string(dossier + "lieu.json"))
	var description: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(dossier + "plans.json"))
	largeur_monde = float(description["monde"][0])
	hauteur_monde = float(description["monde"][1])
	monde = Node2D.new()
	effets = Node2D.new()
	effets.draw.connect(_dessiner_effets)
	devant = Node2D.new()
	devant.draw.connect(_dessiner_devant)
	for p in description["plans"]:
		var s := Sprite2D.new()
		s.texture = load(dossier + p["nom"] + ".png")
		s.centered = false
		plans.append([s, float(p["amplitude"]), float(p["marge"])])
		if p["devant"]:
			continue
		add_child(s)
		for c in lieu["cascades"]:
			if c["plan"] == p["nom"]:
				var e := Sprite2D.new()
				e.texture = load(dossier + c["image"])
				e.centered = false
				e.hframes = int(c["images"])
				e.position = Vector2(c["x"], c["y"])
				s.add_child(e)
				cascades.append([e, int(c["images"]), float(c["par_seconde"])])
	add_child(monde)
	monde.add_child(effets)
	lueurs = Node2D.new()
	var additif := CanvasItemMaterial.new()
	additif.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	lueurs.material = additif
	lueurs.draw.connect(_dessiner_lueurs)
	monde.add_child(lueurs)
	_sol()
	heros = preload("res://heros.gd").new()
	heros.position = Vector2(lieu["depart"][0], lieu["depart"][1])
	monde.add_child(heros)
	heros.evenement.connect(_evenement)
	animateur = preload("res://animateur_heros.gd").new()
	heros.add_child(animateur)
	# la caméra suit le héros, bornée au lieu : immobile quand le lieu fait la taille de l'écran (640 × 360)
	camera = Camera2D.new()
	camera.top_level = true
	camera.limit_left = 0
	camera.limit_top = 0
	camera.limit_right = int(largeur_monde)
	camera.limit_bottom = int(hauteur_monde)
	add_child(camera)
	camera.make_current()
	camera.global_position = (heros.position + Vector2(0, -28)).round()
	for p in plans:
		if p[0].get_parent() == null:
			add_child(p[0])
	add_child(devant)
	var zone: Array = lieu.get("lucioles", [110, 250, largeur_monde - 40, 430])
	for i in 16:
		lucioles.append([Vector2(hasard.randf_range(zone[0], zone[2]), hasard.randf_range(zone[1], zone[3])),
				hasard.randf() * TAU, hasard.randf_range(0.5, 1.2)])
	v = _cible()
	_placer()
	if "--promenade" in args:
		_promenade()


## Promenade automatique (pour les films et les captures) : marcher, sauter, courir jusqu'au bout, revenir.
func _promenade() -> void:
	var pas := [["", 1.0], ["droite", 2.2], ["", 0.4], ["droite+saut", 0.3], ["droite", 1.6],
			["droite+courir", 2.6], ["", 0.8], ["gauche", 1.2], ["", 1.0]]
	for p in pas:
		for a in ["droite", "gauche", "saut", "courir"]:
			Input.action_release(a)
		for a in String(p[0]).split("+", false):
			Input.action_press(a)
		await get_tree().create_timer(p[1]).timeout
	for a in ["droite", "gauche", "saut", "courir"]:
		Input.action_release(a)


## Le sol : un rectangle plein sous chaque morceau du tracé, et un mur à chaque bout.
func _sol() -> void:
	var corps := StaticBody2D.new()
	monde.add_child(corps)
	var formes := []
	for m in lieu["trace"]:
		var x0 := float(m[0])
		var x1 := float(m[1])
		var y := float(m[2])
		formes.append(Rect2(x0, y, x1 - x0, hauteur_monde + 40 - y))
	var debut := float(lieu["trace"][0][0])
	formes.append(Rect2(debut - 16, -200, 16, hauteur_monde + 240))
	formes.append(Rect2(float(lieu["trace"][-1][1]), -200, 16, hauteur_monde + 240))
	for r in formes:
		var f := CollisionShape2D.new()
		var rect := RectangleShape2D.new()
		rect.size = r.size
		f.shape = rect
		f.position = r.position + r.size / 2
		corps.add_child(f)


## La place du héros, de -1 (tout à gauche) à 1 (tout à droite).
func _cible() -> float:
	return clampf((heros.position.x - largeur_monde / 2.0) / (largeur_monde * 0.44), -1.0, 1.0)


func _process(delta: float) -> void:
	t += delta
	if Input.is_action_just_pressed("retour"):
		heros.position = Vector2(lieu["depart"][0], lieu["depart"][1])
		heros.velocity = Vector2.ZERO
	if Input.is_action_just_pressed("plein_ecran"):
		var plein := DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if plein else DisplayServer.WINDOW_MODE_FULLSCREEN)
	# les plans du fond suivent la place du héros, en douceur
	v = lerpf(v, _cible(), 1.0 - exp(-SUIVI * delta))
	camera.global_position = (heros.position + Vector2(0, -28)).round()
	_placer()
	for c in cascades:
		c[0].frame = int(t * c[2]) % c[1]
	_vivre(delta)
	effets.queue_redraw()
	lueurs.queue_redraw()
	devant.queue_redraw()


## Chaque plan au pixel entier : sa marge à gauche, puis son décalage (amplitude × place du héros). Le héros va
## à droite : le lointain glisse un peu avec lui, comme il le ferait pour quelqu'un qui marche (le premier plan fixe).
func _placer() -> void:
	for p in plans:
		p[0].position = Vector2(-p[2] + roundf(p[1] * v), 0)


func _vivre(delta: float) -> void:
	# la fumée : une bouffée toutes les 0,3 s, qui monte, dérive avec le vent, gonfle et s'efface
	prochaine_bouffee -= delta
	if prochaine_bouffee <= 0.0:
		prochaine_bouffee = hasard.randf_range(0.22, 0.38)
		var c := Vector2(lieu["cheminee"][0], lieu["cheminee"][1])
		fumee.append([c + Vector2(hasard.randf_range(-3, 3), 0), Vector2(hasard.randf_range(2, 6), -hasard.randf_range(14, 20)),
				0.0, hasard.randf_range(3.2, 4.4), hasard.randf_range(2.0, 3.0)])
	for f in fumee:
		f[2] += delta
		f[1].x += 6.0 * delta
		f[0] += f[1] * delta + Vector2(sin(t * 1.3 + f[3] * 7.0) * 3.0 * delta, 0)
	fumee = fumee.filter(func(f): return f[2] < f[3])
	for l in lucioles:
		l[1] += delta * l[2]
		l[0] += Vector2(cos(l[1] * 0.7) * 9.0, sin(l[1] * 1.1) * 6.0) * delta
	for p in poussiere:
		p[2] += delta
		p[1].y += 140.0 * delta
		p[1] *= maxf(0.0, 1.0 - 5.0 * delta)
		p[0] += p[1] * delta
	poussiere = poussiere.filter(func(p): return p[2] < p[3])


func _evenement(nom: String, ou: Vector2, force: float) -> void:
	var n := 0
	if nom == "saut":
		n = 3
	elif nom == "reception_lourde":
		n = 14
	elif nom == "derapage" and force > 0.5:
		n = 3
	elif nom == "ruee":
		n = 4
	for k in n:
		var c := -1.0 if k % 2 else 1.0
		poussiere.append([ou + Vector2(c * hasard.randf_range(3, 7), -1),
				Vector2(c * hasard.randf_range(20, 70), -hasard.randf_range(20, 50)), 0.0, hasard.randf_range(0.22, 0.4)])


## Lueurs des lanternes et des fenêtres (mélange additif : elles réchauffent sans ternir), qui vacillent un peu.
## Trois disques nets emboîtés, au pixel entier : un halo par paliers, comme le reste de l'image.
func _dessiner_lueurs() -> void:
	# les rais du soleil levant (si le lieu en a un) : quelques bandes très pâles qui respirent lentement
	if lieu.has("soleil"):
		var s := Vector2(lieu["soleil"][0], lieu["soleil"][1])
		for i in 5:
			var a0: float = deg_to_rad(184.0 + i * 8.0 + 1.5 * sin(t * 0.15 + i))
			var ouv: float = deg_to_rad(2.2 + 1.4 * fmod(i * 1.7, 2.0))
			# chaque rai s'arrête au sol (il ne descend pas sur la tranche de terre)
			var sol_y: float = float(lieu["depart"][1]) + 8.0
			var pts := PackedVector2Array([s])
			for ang in [a0, a0 + ouv]:
				var d := Vector2(cos(ang), -sin(ang))
				pts.append(s + d * minf(1200.0, (sol_y - s.y) / maxf(0.01, d.y)))
			var al: float = 0.028 + 0.012 * sin(t * 0.4 + i * 1.3)
			lueurs.draw_colored_polygon(pts, Color(1.0, 0.72, 0.55, al))
	for l in lieu["lumieres"]:
		var c := Vector2(l[0], l[1])
		var r: float = l[2] * (1.0 + 0.04 * sin(t * 9.0 + l[0]) + 0.03 * sin(t * 23.0 + l[1]))
		var a: float = l[3] * (0.85 + 0.15 * sin(t * 7.0 + l[0] * 0.1))
		for k in 3:
			lueurs.draw_circle(c, roundf(r * (1.0 - k * 0.3)), Color(1.0, 0.62, 0.3, 0.09 * a))


## Derrière le héros, dans le monde : fumée, poussière.
func _dessiner_effets() -> void:
	for f in fumee:
		var k: float = f[2] / f[3]
		var r: float = roundf(f[4] + k * 7.0)
		var al: float = 0.5 * (1.0 - k) * minf(1.0, f[2] * 4.0)
		var p: Vector2 = f[0].round()
		effets.draw_circle(p, r, Color8(150, 146, 168, int(255 * al)))
		effets.draw_circle(p + Vector2(-1, -1), maxf(1.0, r - 2.0), Color8(184, 178, 196, int(255 * al * 0.8)))
	for p in poussiere:
		var al: float = 0.6 * (1.0 - p[2] / p[3])
		effets.draw_rect(Rect2(p[0].round(), Vector2(1, 1)), Color8(150, 146, 130, int(255 * al)))


## Devant tout : les lucioles.
func _dessiner_devant() -> void:
	for l in lucioles:
		var al: float = 0.5 + 0.5 * sin(l[1] * 3.0)
		if al < 0.15:
			continue
		var p: Vector2 = l[0].round()
		devant.draw_rect(Rect2(p, Vector2(1, 1)), Color(1.0, 0.92, 0.55, al))
		devant.draw_rect(Rect2(p - Vector2(1, 0), Vector2(3, 1)), Color(1.0, 0.85, 0.4, al * 0.25))
		devant.draw_rect(Rect2(p - Vector2(0, 1), Vector2(1, 3)), Color(1.0, 0.85, 0.4, al * 0.25))
