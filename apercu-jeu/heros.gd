class_name Heros
extends CharacterBody2D
## Le héros : la PHYSIQUE seulement (vitesses, gravité, saut, collisions).
## Il ne sait rien de ses images : l'animateur (animateur_heros.gd) le regarde
## et choisit quoi montrer. Aucune animation ne bloque jamais une commande.
##
## Réglage du 3 décembre (retour de Raph : trop lourd, saut laborieux) :
## marche ×1,5 et course plus rapide, accélérations plus vives ; saut un peu plus haut
## (74 px au lieu de 64) et surtout plus aérien : la gravité est plus douce à la descente.

signal a_saute
signal a_atterri(vitesse_chute: float)

## Plus rapide (3 décembre, retour suivant : « la marche surtout est trop lente », sans aller aussi vite que
## le Knight de Hollow Knight, environ 5 à 6 hauteurs de personnage par seconde) :
const MARCHE := 125.0       # 99 avant (×1,26) : 2 hauteurs/s ; une image tous les 10,5 px, 11,9 images/s
const COURSE := 215.0       # 180 avant (×1,19) : 3,4 hauteurs/s ; une image tous les 15 px, 14,3 images/s
const ACCEL := 1050.0       # vitesse de marche toujours atteinte en 0,12 s
const FREIN := 1250.0
const DEMI_TOUR := 2400.0
const ACCEL_AIR := 900.0
const IMPULSION := -385.0
const GRAVITE_MONTEE := 1000.0   # 74 px de haut, en 0,39 s
const GRAVITE_DESCENTE := 820.0  # on redescend plus lentement qu'on ne monte (0,42 s)
const CHUTE_MAX := 520.0         # vitesse de chute plafonnée : on garde la main dans les longues chutes
## Relâcher le saut pendant la montée le coupe (saut à hauteur variable).
const COUPE_SAUT := 0.45

var direction := 0.0        # commande gauche/droite (-1, 0, 1)
var sens := 1               # côté où il regarde (tenu à jour par l'animateur ; l'arme frappe et pare de ce côté)
## L'arme (sepale.gd), branchée par la salle. Sans elle (null), le héros est exactement celui d'avant :
## elle ne change la physique que dans ses propres états (planage, garde, estoc).
var sepale: Node = null
var court := false
var temps_en_l_air := 0.0
var _en_l_air := false


func _ready() -> void:
	var forme := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	# 18×45 jusqu'au 6 décembre ; le corps tassé (55 px au lieu de 63, art/personnages/outils/corps.py) : le col
	# descend de 8 px, la boîte aussi (la tête, inchangée, dépasse toujours au-dessus)
	rect.size = Vector2(18, 37)
	forme.shape = rect
	forme.position = Vector2(0, -18.5)
	add_child(forme)


func _physics_process(delta: float) -> void:
	direction = Input.get_axis("gauche", "droite")
	court = Input.is_action_pressed("courir")
	if sepale != null:
		sepale.avant_physique(delta)

	if not is_on_floor():
		if sepale != null and sepale.plane():
			velocity.y = sepale.vertical_plane(velocity.y, delta)
		else:
			velocity.y += (GRAVITE_MONTEE if velocity.y < 0.0 else GRAVITE_DESCENTE) * delta
			velocity.y = minf(velocity.y, CHUTE_MAX)
		if velocity.y < 0.0 and Input.is_action_just_released("saut"):
			velocity.y *= COUPE_SAUT

	var cible := direction * (COURSE if court else MARCHE)
	var a := ACCEL_AIR
	if is_on_floor():
		a = FREIN if direction == 0.0 else (DEMI_TOUR if velocity.x * direction < 0.0 else ACCEL)
	if sepale != null:
		var h: Vector2 = sepale.horizontal(cible, a, is_on_floor())
		cible = h.x
		a = h.y
	velocity.x = move_toward(velocity.x, cible, a * delta)

	if Input.is_action_just_pressed("saut") and is_on_floor() and (sepale == null or sepale.saut_permis()):
		velocity.y = IMPULSION
		if sepale != null:
			sepale.a_saute()
		a_saute.emit()

	var vy_avant := velocity.y
	move_and_slide()
	var en_l_air := not is_on_floor()
	temps_en_l_air = temps_en_l_air + delta if en_l_air else 0.0
	if _en_l_air and not en_l_air:
		a_atterri.emit(vy_avant)
	_en_l_air = en_l_air
