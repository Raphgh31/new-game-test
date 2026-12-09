extends Camera2D
## Caméra de la région : suit le héros avec un léger regard vers l'avant, reste dans les limites de la salle,
## et se pose sur des pixels entiers (pas de tremblement du pixel art). Le héros, lui, garde sa position exacte :
## on n'arrondit que la caméra, jamais la physique.
##
## Lissage modéré et différent selon l'axe : à l'horizontale il rattrape vite ; à la verticale il ignore les
## petits sauts (il ne suit franchement que la chute ou un nouveau sol).

var cible: Node2D
var limites_salle := Rect2(0, 0, 960, 544)
var regard := 38.0             # px devant le héros, du côté où il regarde
var hausse := -36.0            # le héros un peu sous le centre : on voit davantage au-dessus de lui
var vitesse_x := 5.0
var vitesse_y := 3.2
var _pos := Vector2.ZERO
var _regard := 0.0
var _y_sol := 0.0


func _ready() -> void:
	anchor_mode = Camera2D.ANCHOR_MODE_DRAG_CENTER
	position_smoothing_enabled = false
	limit_enabled = false             # on borne nous-mêmes (salles plus étroites que l'écran : centrées)


func placer(r: Rect2) -> void:
	limites_salle = r
	if cible:
		_regard = regard * float(cible.get("sens") if cible.get("sens") != null else 1)
		_y_sol = cible.position.y
		_pos = _borner(cible.position + Vector2(_regard, hausse))
		global_position = _pos.round()
		reset_smoothing()


func _borner(p: Vector2) -> Vector2:
	var demi := get_viewport_rect().size / 2.0
	var r := limites_salle
	p.x = clampf(p.x, r.position.x + demi.x, r.end.x - demi.x) if r.size.x >= demi.x * 2.0 else r.get_center().x
	p.y = clampf(p.y, r.position.y + demi.y, r.end.y - demi.y) if r.size.y >= demi.y * 2.0 else r.get_center().y
	return p


func _process(delta: float) -> void:
	if cible == null:
		return
	var sens := float(cible.get("sens") if cible.get("sens") != null else 1)
	_regard = lerpf(_regard, regard * sens, 1.0 - exp(-delta * 2.2))
	var sol: bool = cible.is_on_floor() if cible.has_method("is_on_floor") else true
	var vy: float = cible.velocity.y if "velocity" in cible else 0.0
	# la hauteur suivie : le sol où il se tient ; en l'air, seulement s'il descend nettement sous ce sol ou monte
	# très haut au-dessus (planage, grandes chutes)
	if sol:
		_y_sol = cible.position.y
	elif cible.position.y > _y_sol + 24.0 or vy > 330.0:
		_y_sol = cible.position.y
	elif cible.position.y < _y_sol - 110.0:
		_y_sol = cible.position.y + 60.0
	var but := _borner(Vector2(cible.position.x + _regard, _y_sol + hausse))
	var ky := vitesse_y * (2.2 if vy > 330.0 else 1.0)
	_pos.x = lerpf(_pos.x, but.x, 1.0 - exp(-delta * vitesse_x))
	_pos.y = lerpf(_pos.y, but.y, 1.0 - exp(-delta * ky))
	global_position = _pos.round()
