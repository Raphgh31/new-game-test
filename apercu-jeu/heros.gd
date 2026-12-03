class_name Heros
extends CharacterBody2D
## Le héros : la PHYSIQUE seulement (vitesses, gravité, saut, collisions).
## Il ne sait rien de ses images : l'animateur (animateur_heros.gd) le regarde
## et choisit quoi montrer. Aucune animation ne bloque jamais une commande.
##
## Valeurs de l'ancien aperçu (640×360), multipliées par 1,5 pour l'image de 960×540 :
## mêmes sensations, à la nouvelle échelle.

signal a_saute
signal a_atterri(vitesse_chute: float)

const MARCHE := 66.0        # le pied d'appui recule de 4 px par image : 16,5 images/s
const COURSE := 135.0       # 7 px par image : 19 images/s
const ACCEL := 450.0
const FREIN := 630.0
const DEMI_TOUR := 1350.0
const ACCEL_AIR := 570.0
const IMPULSION := -382.5   # 64 px de haut, quatre tuiles
const GRAVITE := 1140.0
## Seul ajout à la physique : relâcher le saut pendant la montée la coupe (saut à hauteur
## variable). Sans lui, « relâcher la commande pendant un saut » ne changerait rien.
const COUPE_SAUT := 0.45

var direction := 0.0        # commande gauche/droite (-1, 0, 1)
var court := false
var temps_en_l_air := 0.0
var _en_l_air := false


func _ready() -> void:
	var forme := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = Vector2(18, 45)          # 12×30 de l'ancien aperçu, ×1,5
	forme.shape = rect
	forme.position = Vector2(0, -22.5)
	add_child(forme)


func _physics_process(delta: float) -> void:
	direction = Input.get_axis("gauche", "droite")
	court = Input.is_action_pressed("courir")

	if not is_on_floor():
		velocity.y += GRAVITE * delta
		if velocity.y < 0.0 and Input.is_action_just_released("saut"):
			velocity.y *= COUPE_SAUT

	var cible := direction * (COURSE if court else MARCHE)
	var a := ACCEL_AIR
	if is_on_floor():
		a = FREIN if direction == 0.0 else (DEMI_TOUR if velocity.x * direction < 0.0 else ACCEL)
	velocity.x = move_toward(velocity.x, cible, a * delta)

	if Input.is_action_just_pressed("saut") and is_on_floor():
		velocity.y = IMPULSION
		a_saute.emit()

	var vy_avant := velocity.y
	move_and_slide()
	var en_l_air := not is_on_floor()
	temps_en_l_air = temps_en_l_air + delta if en_l_air else 0.0
	if _en_l_air and not en_l_air:
		a_atterri.emit(vy_avant)
	_en_l_air = en_l_air
