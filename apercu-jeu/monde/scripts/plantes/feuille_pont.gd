extends Node2D
## Feuille-pont (10.9) : grande feuille articulée au bord d'un fossé. Le héros approche : elle se déploie
## (0,45 s) et porte son poids (plateforme traversable par-dessous) ; il la quitte : elle attend un peu, puis se
## replie progressivement.

@export var attente := 1.1
var sprite: Sprite2D
var plancher: CollisionShape2D
var _n := 6
var _frame := 0.0
var _ouvrir := false
var _loin := 0.0


func _ready() -> void:
	sprite = $Sprite
	plancher = $Corps/Forme
	_n = sprite.hframes
	var a: Area2D = $Zone
	a.body_entered.connect(_entre)
	a.body_exited.connect(_sort)
	plancher.set_deferred("disabled", true)


func _entre(c: Node) -> void:
	if c is CharacterBody2D:
		_ouvrir = true


func _sort(c: Node) -> void:
	if c is CharacterBody2D:
		_ouvrir = false


func _process(delta: float) -> void:
	if _ouvrir:
		_loin = 0.0
		_frame = minf(_n - 1, _frame + delta * (_n - 1) / 0.45)
	else:
		_loin += delta
		if _loin > attente:
			_frame = maxf(0.0, _frame - delta * (_n - 1) / 1.4)
	var f := int(floor(_frame + 0.001))
	if sprite.frame != f:
		sprite.frame = f
	plancher.disabled = f < _n - 1
