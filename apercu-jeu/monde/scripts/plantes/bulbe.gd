extends Node2D
## Bulbe d'appel (10.10) : petite plante qui s'allume quand le héros approche. Les bulbes d'une même chaîne
## s'allument l'un après l'autre (ordre croissant), comme un chemin qui se dessine ; puis ils s'éteignent
## doucement, sans clignoter.

@export var chaine := ""
@export var ordre := 0
@export var duree := 7.0
var sprite: Sprite2D
var halo: Sprite2D
var _allume := 0.0
var _delai := -1.0


func _ready() -> void:
	add_to_group("bulbes")
	sprite = $Sprite
	halo = $Halo
	halo.visible = false
	$Zone.body_entered.connect(_entre)


func _entre(c: Node) -> void:
	if c is CharacterBody2D:
		allumer(0.0, true)


func allumer(delai: float, propager := false) -> void:
	if _allume > 0.5 and _delai < 0.0:
		_allume = duree
		return
	_delai = delai
	set_process(true)
	if propager and chaine != "":
		for b in get_tree().get_nodes_in_group("bulbes"):
			if b != self and b.chaine == chaine and b.get_parent() == get_parent() and b.ordre > ordre:
				b.allumer(0.16 * (b.ordre - ordre))


func _process(delta: float) -> void:
	if _delai >= 0.0:
		_delai -= delta
		if _delai < 0.0:
			_allume = duree
			sprite.frame = 1
		return
	if _allume > 0.0:
		_allume -= delta
		var f := 2 if (_allume < duree - 0.12 and _allume > 0.6) else 1
		sprite.frame = f
		halo.visible = _allume > 0.3
		halo.modulate.a = clampf(_allume / 1.5, 0.0, 1.0) if _allume < 1.5 else 1.0
	else:
		sprite.frame = 0
		halo.visible = false
		set_process(false)
