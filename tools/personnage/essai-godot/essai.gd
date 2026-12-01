extends Node2D
## Salle grise 640×360 : le Vagabond en situation, animé par AnimatedSprite2D
## à partir de la feuille de sprites et de son découpage JSON.

const SOL := 296
## La feuille de sprites est lue directement dans art/, sans copie.
var DOSSIER := ProjectSettings.globalize_path("res://").path_join("../../../art/personnage/vagabond/").simplify_path()
var marcheur: AnimatedSprite2D
var coureur: AnimatedSprite2D

func _ready() -> void:
	var meta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DOSSIER.path_join("sprites.json")))
	var img := Image.load_from_file(DOSSIER.path_join("sprites.png"))
	var tex := ImageTexture.create_from_image(img)
	var frames := SpriteFrames.new()
	var taille: Array = meta["taille_image"]
	for a in meta["animations"]:
		var nom: String = a["nom"]
		frames.add_animation(nom)
		# chaque image a sa propre durée : vitesse 100 im/s, durée relative = ms / 10
		frames.set_animation_speed(nom, 100)
		frames.set_animation_loop(nom, true)
		var durees: Array = a["durees_ms"]
		for i in int(a["images"]):
			var at := AtlasTexture.new()
			at.atlas = tex
			at.region = Rect2(i * taille[0], int(a["ligne"]) * taille[1], taille[0], taille[1])
			frames.add_frame(nom, at, durees[i] / 10.0)
	var decalage := Vector2(taille[0] / 2.0 - meta["axe_x"], taille[1] / 2.0 - meta["sol_y"])
	var poses := [["repos", 70], ["attaque", 160], ["parade", 270], ["marche", 340], ["course", 470]]
	for p in poses:
		var s := AnimatedSprite2D.new()
		s.sprite_frames = frames
		s.offset = decalage
		s.position = Vector2(p[1], SOL)
		s.play(p[0])
		add_child(s)
		if p[0] == "marche":
			marcheur = s
		if p[0] == "course":
			coureur = s
	queue_redraw()

func _process(delta: float) -> void:
	marcheur.position.x = wrapf(marcheur.position.x + 28.0 * delta, 300, 420)
	coureur.position.x = wrapf(coureur.position.x + 70.0 * delta, 430, 640)

func _draw() -> void:
	draw_rect(Rect2(0, 0, 640, 360), Color8(40, 40, 43))
	for ty in range(0, SOL, 16):
		var off := 8 if (ty / 16) % 2 else 0
		for tx in range(-16, 640, 16):
			if (tx / 16 + ty / 16) % 5 == 2:
				continue
			draw_rect(Rect2(tx + off, ty, 15, 15), Color8(60, 60, 65))
	draw_rect(Rect2(0, SOL, 640, 64), Color8(72, 72, 78))
	draw_line(Vector2(0, SOL), Vector2(640, SOL), Color8(98, 98, 104))
