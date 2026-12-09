class_name Salle
extends Node2D
## Une salle du Hameau des Ronces (scène générée par outils/construire_region.gd depuis
## monde/hameau/salles/salle_XX.json ; on peut aussi la retoucher dans l'éditeur).
##
## Organisation (de l'arrière vers l'avant, docs/hameau-des-ronces.md, « Architecture technique ») :
##   Plans (Parallax2D) P0 ciel · P1 cimes · P2 forêt lointaine · P3 forêt intermédiaire (ou Mur, intérieurs)
##   DecorLoin · DecorFond (Sprite2D posés à la main, échelle 1) · Terrain (TileMapLayer, collisions) ·
##   Habillage (TileMapLayer sans collision : herbes, radicelles) · Plantes (interactives) · [le héros, z 5] ·
##   Eaux · DecorDevant · BrumesDevant · Particules · P5 premier plan (Parallax2D 1,15)
## Le héros n'appartient pas à la salle : la région (region.gd) le garde d'une salle à l'autre.

@export var id := ""
@export var nom := ""
@export var secteur := ""
@export var taille := Vector2(960, 544)
## Position de la salle dans le repère commun de la région (null pour un intérieur)
@export var origine := Vector2.ZERO
@export var interieur := false
## [{cote, debut, fin, vers}] en pixels de la salle ; cote : gauche, droite, haut, bas
@export var sorties: Array = []
## nom → position (pixels de la salle) : les points d'arrivée des portes et le départ
@export var arrivees: Dictionary = {}
@export var ambiance := Color.WHITE

var region: Node = null          # la région, donnée avant l'entrée dans l'arbre
var _modulation: CanvasModulate
var _t := 0.0


func _ready() -> void:
	_modulation = get_node_or_null("Ambiance")
	# les éléments qui gardent un état (lianes ouvertes, souvenirs ramassés) le relisent dans la région
	for n in get_tree().get_nodes_in_group("etat_" + id):
		if n.has_method("restaurer") and region != null:
			n.restaurer(region.etat)


func _process(delta: float) -> void:
	# variation très lente de la lumière (± 3 %) : un nuage qui passe, sans jamais clignoter
	if _modulation == null:
		return
	_t += delta
	var k := 1.0 + 0.03 * sin(_t * 0.21) * sin(_t * 0.077 + 1.0)
	_modulation.color = Color(ambiance.r * k, ambiance.g * k, ambiance.b * k, 1.0)


## Les limites de la caméra : la salle, ou centrée si elle est plus étroite que l'écran.
func limites(ecran: Vector2) -> Rect2:
	var r := Rect2(Vector2.ZERO, taille)
	if taille.x < ecran.x:
		r.position.x = -(ecran.x - taille.x) / 2.0
		r.size.x = ecran.x
	if taille.y < ecran.y:
		r.position.y = -(ecran.y - taille.y) / 2.0
		r.size.y = ecran.y
	return r


## La sortie franchie par un point (les pieds du héros), ou {} : le point a quitté la salle par une jonction.
func sortie_franchie(p: Vector2, vy: float) -> Dictionary:
	for s in sorties:
		match s["cote"]:
			"droite":
				if p.x > taille.x and p.y - 12.0 >= s["debut"] - 8.0 and p.y - 12.0 <= s["fin"] + 8.0:
					return s
			"gauche":
				if p.x < 0.0 and p.y - 12.0 >= s["debut"] - 8.0 and p.y - 12.0 <= s["fin"] + 8.0:
					return s
			"bas":
				if p.y > taille.y + 2.0 and p.x >= s["debut"] - 8.0 and p.x <= s["fin"] + 8.0:
					return s
			"haut":
				if p.y - 24.0 < 0.0 and vy < 0.0 and p.x >= s["debut"] - 8.0 and p.x <= s["fin"] + 8.0:
					return s
	return {}


## Un coup de l'arme (rectangle dans la salle) : les plantes qui y réagissent (souffles, lianes) le reçoivent.
func coup(zone: Rect2) -> void:
	for n in get_tree().get_nodes_in_group("touchable"):
		if is_ancestor_of(n) and n.has_method("toucher"):
			n.toucher(zone)


## Une vibration (réception lourde, impact de la plongeante) : les lianes dormantes proches se réveillent.
func vibration(ou: Vector2, force: float) -> void:
	for n in get_tree().get_nodes_in_group("vibrable"):
		if is_ancestor_of(n) and n.has_method("vibrer"):
			n.vibrer(ou, force)
