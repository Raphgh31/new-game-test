extends StaticBody2D
## Lianes dormantes (10.10) : un rideau qui semble mort et bouche un passage. Une vibration assez proche (réception
## lourde, impact de la plongeante) ou un coup les réveille : elles se rétractent vers le haut et libèrent le
## passage. « cote » : -1 ou 1 pour qu'elles ne s'ouvrent que de ce côté (un raccourci à sens unique), 0 sinon.
## Une fois ouvertes, elles le restent (l'état est gardé par la région).

@export var cle := ""
@export var cote := 0
@export var portee := 150.0
var sprite: Sprite2D
var forme: CollisionShape2D
var _ouvert := false
var _frame := 0.0
var _zone := Rect2()


func _ready() -> void:
	add_to_group("touchable")
	add_to_group("vibrable")
	sprite = $Sprite
	forme = $Forme
	var r: RectangleShape2D = forme.shape
	_zone = Rect2(global_position + forme.position - r.size / 2.0, r.size)
	set_process(false)


func restaurer(etat: Dictionary) -> void:
	if etat.get("lianes_" + cle, false):
		_ouvert = true
		_frame = sprite.hframes - 1
		sprite.frame = sprite.hframes - 1
		forme.set_deferred("disabled", true)


func _du_bon_cote(x: float) -> bool:
	return cote == 0 or signf(x - _zone.get_center().x) == float(cote)


func vibrer(ou: Vector2, _force: float) -> void:
	if not _ouvert and ou.distance_to(_zone.get_center()) < portee and _du_bon_cote(ou.x):
		_ouvrir()


func toucher(zone: Rect2) -> void:
	if not _ouvert and zone.grow(6.0).intersects(_zone) and _du_bon_cote(zone.get_center().x):
		_ouvrir()


func _ouvrir() -> void:
	_ouvert = true
	var region := get_tree().get_first_node_in_group("region")
	if region:
		region.etat["lianes_" + cle] = true
		region.annoncer("Les lianes se réveillent et se retirent.")
	set_process(true)


func _process(delta: float) -> void:
	_frame = minf(sprite.hframes - 1, _frame + delta * 7.0)
	sprite.frame = int(_frame)
	if _frame >= 3.0:
		forme.disabled = true
	if _frame >= sprite.hframes - 1:
		set_process(false)
