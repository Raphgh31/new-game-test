extends Node2D
## Souffle (10.8) : capsule sphérique au sol. Bousculée (le héros passe vite dessus, ou un coup) : elle frémit,
## s'ouvre et libère un nuage de graines légères, puis repousse lentement.

@export var repousse := 12.0
var sprite: Sprite2D
var graines: CPUParticles2D
var _etat := 0                 # 0 intact · 1 frémit · 2-3 éclate · 4 vide
var _t := 0.0
var _zone := Rect2()


func _ready() -> void:
	add_to_group("touchable")
	sprite = $Sprite
	graines = $Graines
	_zone = Rect2(global_position + Vector2(-12, -22), Vector2(24, 24))
	var a: Area2D = $Zone
	a.body_entered.connect(_entre)
	set_process(false)


func _entre(corps: Node) -> void:
	if _etat == 0 and corps is CharacterBody2D and absf(corps.velocity.x) + absf(corps.velocity.y) > 40.0:
		_eclater()


func toucher(zone: Rect2) -> void:
	if _etat == 0 and zone.intersects(_zone):
		_eclater()


func _eclater() -> void:
	_etat = 1
	_t = 0.0
	sprite.frame = 1
	set_process(true)


func _process(delta: float) -> void:
	_t += delta
	if _etat == 1 and _t > 0.12:
		_etat = 2
		sprite.frame = 2
		graines.restart()
		graines.emitting = true
	elif _etat == 2 and _t > 0.24:
		_etat = 3
		sprite.frame = 3
	elif _etat == 3 and _t > 0.7:
		_etat = 4
		sprite.frame = 4
	elif _etat == 4 and _t > repousse:
		_etat = 0
		sprite.frame = 0
		set_process(false)
