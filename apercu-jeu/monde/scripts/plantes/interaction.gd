extends Area2D
## Ce qu'on peut faire avec ↑ quand le héros est dedans : observer (un texte court), ramasser un souvenir,
## franchir une ouverture (porte vers un intérieur). La région lit la zone où se trouve le héros.

@export_enum("observer", "souvenir", "porte") var sorte := "observer"
@export_multiline var texte := ""
@export var cle := ""          # souvenir : identifiant
@export var vers := ""         # porte : salle d'arrivée
@export var arrivee := ""      # porte : nom du point d'arrivée
var dedans := false
var _t := 0.0


func _ready() -> void:
	add_to_group("interactions")
	body_entered.connect(_entre)
	body_exited.connect(_sort)


func _entre(c: Node) -> void:
	if c is CharacterBody2D:
		dedans = true


func _sort(c: Node) -> void:
	if c is CharacterBody2D:
		dedans = false


func restaurer(etat: Dictionary) -> void:
	if sorte == "souvenir" and etat.get("souvenir_" + cle, false):
		queue_free()


func _process(delta: float) -> void:
	_t += delta
	if sorte == "souvenir":
		var s := get_node_or_null("Eclat")
		if s:
			s.position.y = -10.0 + roundf(sin(_t * 2.0) * 2.0)
	queue_redraw()


func _draw() -> void:
	# un petit signe au-dessus (trois pixels) quand le héros peut agir ; une ouverture n'en a pas besoin
	if dedans and sorte != "porte":
		var c := Color8(240, 230, 200, 220)
		var y := -40.0 + roundf(sin(_t * 3.0))
		draw_rect(Rect2(-1, y, 2, 2), c)
		draw_rect(Rect2(-3, y + 3, 2, 1), c)
		draw_rect(Rect2(1, y + 3, 2, 1), c)
