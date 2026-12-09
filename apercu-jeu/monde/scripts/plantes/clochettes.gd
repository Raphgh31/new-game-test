extends Node2D
## Clochettes (10.5) : au passage du héros, les fleurs se contractent (deux images) puis se relâchent lentement.

var sprite: Sprite2D
var _t := -1.0


func _ready() -> void:
	sprite = $Sprite
	$Zone.body_entered.connect(_entre)
	set_process(false)


func _entre(c: Node) -> void:
	if c is CharacterBody2D:
		_t = 0.0
		set_process(true)


func _process(delta: float) -> void:
	_t += delta
	sprite.frame = 1 if _t < 0.15 else (2 if _t < 1.2 else (1 if _t < 1.9 else 0))
	if _t >= 1.9:
		set_process(false)
