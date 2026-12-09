extends SceneTree
## Fabrique les scènes du Hameau des Ronces à partir des descriptions générées par Python
## (art/decor/outils/generer.py → apercu-jeu/monde/hameau/salles/salle_XX.json).
##
##   godot --headless --path apercu-jeu --import
##   godot --headless --path apercu-jeu --script ../outils/construire_region.gd [-- --salles=17,18]
##
## Produit : monde/hameau/tuiles/<matériau>.tres (TileSet avec collisions : pleins, plateformes traversables,
## pentes douces) et monde/hameau/salles/salle_XX.tscn (scène ordinaire, modifiable dans l'éditeur ; mais une
## nouvelle construction l'écrase : retoucher plutôt la description Python, ou noter la retouche dans le document).

const SALLES := "res://monde/hameau/salles/"
const TUILES := "res://monde/hameau/tuiles/"
const T := 16
## z des couches (docs/hameau-des-ronces.md, « Architecture technique »)
const Z_PLAN := {"p0": -100, "p1": -90, "p2": -80, "p3": -70, "mur": -70, "p5": 50}
const Z_DECOR := {"loin": -40, "fond": -20, "milieu": -6, "sol": 3, "devant": 10}
const MODES := {"balance": 0, "vague": 1, "pendule": 2}

var cat := {}
var desc := {}
var tilesets := {}
var materiaux := {}            # matériaux partagés d'une scène (ondulation par mode et amplitude, etc.)
var bilan := []


func _initialize() -> void:
	cat = JSON.parse_string(FileAccess.get_file_as_string("res://monde/images/decor/catalogue.json"))
	desc = JSON.parse_string(FileAccess.get_file_as_string("res://monde/images/tuiles/tuiles.json"))
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(TUILES))
	var choix := []
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--salles="):
			choix = a.trim_prefix("--salles=").split(",")
	var fichiers := DirAccess.get_files_at(SALLES)
	var n := 0
	for f in fichiers:
		if not f.ends_with(".json"):
			continue
		var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(SALLES + f))
		if not choix.is_empty() and not d["id"] in choix:
			continue
		construire(d)
		n += 1
	for b in bilan:
		print(b)
	print("salles construites : %d" % n)
	quit()


# --- Tuiles -------------------------------------------------------------------------------------------------
func _carre() -> PackedVector2Array:
	return PackedVector2Array([Vector2(-8, -8), Vector2(8, -8), Vector2(8, 8), Vector2(-8, 8)])


func tileset(mat: String) -> TileSet:
	if tilesets.has(mat):
		return tilesets[mat]
	var chemin := TUILES + mat + ".tres"
	var ts := TileSet.new()
	ts.tile_size = Vector2i(T, T)
	ts.add_physics_layer()
	ts.set_physics_layer_collision_layer(0, 1)
	ts.set_physics_layer_collision_mask(0, 0)
	var src := TileSetAtlasSource.new()
	src.texture = load("res://monde/images/tuiles/%s.png" % mat)
	src.texture_region_size = Vector2i(T, T)
	ts.add_source(src, 0)
	var formes := {}
	for k in desc["blobs"]:
		formes[_v(desc["blobs"][k])] = [_carre(), false]
	for c in desc["plein_variantes"]:
		formes[_v(c)] = [_carre(), false]
	for k in desc["plateformes"]:
		formes[_v(desc["plateformes"][k])] = [PackedVector2Array([Vector2(-8, -8), Vector2(8, -8), Vector2(8, -2), Vector2(-8, -2)]), true]
	var pentes := {
		"a": [Vector2(-8, 8), Vector2(8, 0), Vector2(8, 8)],
		"b": [Vector2(-8, 0), Vector2(8, -8), Vector2(8, 8), Vector2(-8, 8)],
		"c": [Vector2(-8, -8), Vector2(8, 0), Vector2(8, 8), Vector2(-8, 8)],
		"d": [Vector2(-8, 0), Vector2(8, 8), Vector2(-8, 8)],
	}
	for k in pentes:
		formes[_v(desc["pentes"][k])] = [PackedVector2Array(pentes[k]), false]
	var sans := []
	for liste in ["herbes", "pendants", "cailloux"]:
		for c in desc[liste]:
			sans.append(_v(c))
	for c in formes:
		src.create_tile(c)
		var td := src.get_tile_data(c, 0)
		td.add_collision_polygon(0)
		td.set_collision_polygon_points(0, 0, formes[c][0])
		if formes[c][1]:
			td.set_collision_polygon_one_way(0, 0, true)
	for c in sans:
		if not src.has_tile(c):
			src.create_tile(c)
	ResourceSaver.save(ts, chemin)
	var charge: TileSet = load(chemin)
	tilesets[mat] = charge
	return charge


func _v(a) -> Vector2i:
	return Vector2i(int(a[0]), int(a[1]))


func _plein(g: Array, x: int, y: int, w: int, h: int) -> bool:
	if x < 0 or y < 0 or x >= w or y >= h:
		return true                     # hors de la salle : la roche continue
	return g[y][x] in ["#", "a", "b", "c", "d"] if g[y][x] != "#" else true


func _solide(g: Array, x: int, y: int, w: int, h: int) -> bool:
	if x < 0 or y < 0 or x >= w or y >= h:
		return true
	return g[y][x] == "#"


func _masque(g: Array, x: int, y: int, w: int, h: int) -> int:
	var n := _plein(g, x, y - 1, w, h)
	var e := _plein(g, x + 1, y, w, h)
	var s := _solide(g, x, y + 1, w, h) or _plein(g, x, y + 1, w, h)
	var o := _plein(g, x - 1, y, w, h)
	var m := 0
	if n: m |= 1
	if e: m |= 4
	if s: m |= 16
	if o: m |= 64
	if n and e and _plein(g, x + 1, y - 1, w, h): m |= 2
	if s and e and _plein(g, x + 1, y + 1, w, h): m |= 8
	if s and o and _plein(g, x - 1, y + 1, w, h): m |= 32
	if n and o and _plein(g, x - 1, y - 1, w, h): m |= 128
	return m


func _hasard(x: int, y: int, graine: int) -> float:
	var h := hash(Vector3i(x, y, graine))
	return float(h & 0xffff) / 65535.0


func terrain(d: Dictionary, racine: Node2D) -> void:
	var ts := tileset(d["materiau"])
	var g: Array = []
	for ligne in d["grille"]:
		g.append(Array(ligne.split("")))
	var h := g.size()
	var w: int = g[0].size()
	var couche := TileMapLayer.new()
	couche.name = "Terrain"
	couche.tile_set = ts
	_ajouter(racine, couche)
	var habit := TileMapLayer.new()
	habit.name = "Habillage"
	habit.tile_set = ts
	habit.collision_enabled = false
	habit.z_index = 1
	_ajouter(racine, habit)
	var graine := int(d["id"]) * 7
	for y in h:
		for x in w:
			var c: String = g[y][x]
			var p := Vector2i(x, y)
			match c:
				"#":
					var m := _masque(g, x, y, w, h)
					var at := _v(desc["blobs"][str(m)]) if desc["blobs"].has(str(m)) else _v(desc["blobs"]["255"])
					if m == 255 and _hasard(x, y, graine) < 0.35:
						var vs: Array = desc["plein_variantes"]
						at = _v(vs[int(_hasard(x, y, graine + 1) * vs.size()) % vs.size()])
					couche.set_cell(p, 0, at)
				"=":
					var gch: bool = x > 0 and g[y][x - 1] == "="
					var dte: bool = x < w - 1 and g[y][x + 1] == "="
					var k := "seul"
					if gch and dte:
						k = "m" if (x % 3) != 1 else "m2"
					elif dte:
						k = "g"
					elif gch:
						k = "d"
					couche.set_cell(p, 0, _v(desc["plateformes"][k]))
				"a", "b", "c", "d":
					couche.set_cell(p, 0, _v(desc["pentes"][c]))
				".":
					# habillage : herbes et cailloux sur les sols, radicelles sous les plafonds
					if y + 1 < h and g[y + 1][x] == "#" and _hasard(x, y, graine + 2) < float(d["habillage"]):
						var liste: Array = desc["cailloux"] if _hasard(x, y, graine + 3) < 0.12 else desc["herbes"]
						habit.set_cell(p, 0, _v(liste[int(_hasard(x, y, graine + 4) * liste.size()) % liste.size()]))
					elif y > 0 and g[y - 1][x] == "#" and _hasard(x, y, graine + 5) < float(d["pendants"]):
						var lp: Array = desc["pendants"]
						habit.set_cell(p, 0, _v(lp[int(_hasard(x, y, graine + 6) * lp.size()) % lp.size()]))


## Les bords de la salle : des murs invisibles partout, sauf sur les jonctions (et pas de fond : on tombe).
func bords(d: Dictionary, racine: Node2D) -> void:
	var corps := StaticBody2D.new()
	corps.name = "Bords"
	_ajouter(racine, corps)
	var L := float(d["largeur"])
	var H := float(d["hauteur"])
	var trous := {"gauche": [], "droite": [], "haut": []}
	for s in d["sorties"]:
		if trous.has(s["cote"]):
			trous[s["cote"]].append(Vector2(s["debut"], s["fin"]))
	for cote in ["gauche", "droite"]:
		var x := -16.0 if cote == "gauche" else L + 16.0
		for seg in _complement(-120.0, H + 80.0, trous[cote]):
			_rect(corps, Rect2(x - 16.0, seg.x, 32.0, seg.y - seg.x))
	for seg in _complement(-64.0, L + 64.0, trous["haut"]):
		_rect(corps, Rect2(seg.x, -72.0, seg.y - seg.x, 32.0))


func _complement(a: float, b: float, trous: Array) -> Array:
	trous.sort_custom(func(u, v): return u.x < v.x)
	var out := []
	var cur := a
	for t in trous:
		if t.x > cur:
			out.append(Vector2(cur, t.x))
		cur = maxf(cur, t.y)
	if cur < b:
		out.append(Vector2(cur, b))
	return out


func _rect(parent: Node, r: Rect2) -> void:
	var f := CollisionShape2D.new()
	var s := RectangleShape2D.new()
	s.size = r.size
	f.shape = s
	f.position = r.get_center()
	_ajouter(parent, f)


# --- Dessins ------------------------------------------------------------------------------------------------
func _mat_ondulation(mode: int, amplitude: float, vitesse := 0.32) -> ShaderMaterial:
	var k := "ond_%d_%.2f_%.2f" % [mode, amplitude, vitesse]
	if not materiaux.has(k):
		var m := ShaderMaterial.new()
		m.shader = load("res://monde/shaders/ondulation.gdshader")
		m.set_shader_parameter("mode", mode)
		m.set_shader_parameter("amplitude", amplitude)
		m.set_shader_parameter("vitesse", vitesse)
		materiaux[k] = m
	return materiaux[k]


func _mat(nom: String) -> Material:
	if not materiaux.has(nom):
		match nom:
			"seve":
				var m := ShaderMaterial.new()
				m.shader = load("res://monde/shaders/seve.gdshader")
				materiaux[nom] = m
			"ajout":
				var c := CanvasItemMaterial.new()
				c.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
				materiaux[nom] = c
	return materiaux[nom]


## Un dessin du catalogue posé par son ancre (le pied, en général) au point (x, y) de la salle.
func sprite(nom: String, x: float, y: float, miroir := false) -> Sprite2D:
	if not cat.has(nom):
		bilan.append("dessin inconnu : " + nom)
		nom = "rocher_1"
	var e: Dictionary = cat[nom]
	var s := Sprite2D.new()
	s.name = nom.capitalize().replace(" ", "")
	s.texture = load(e["fichier"])
	s.centered = false
	s.hframes = int(e["images"])
	var ax := float(e["ancre"][0])
	var ay := float(e["ancre"][1])
	s.flip_h = miroir
	s.position = Vector2(roundf(x - (float(e["l"]) - 1.0 - ax if miroir else ax)), roundf(y - ay))
	var anim: String = e.get("anim", "")
	if MODES.has(anim):
		s.material = _mat_ondulation(MODES[anim], float(e.get("amplitude", 1.0)))
	elif anim == "seve":
		s.material = _mat("seve")
	return s


func decors(d: Dictionary, racine: Node2D) -> void:
	var couches := {}
	for k in Z_DECOR:
		var n := Node2D.new()
		n.name = "Decor" + k.capitalize()
		n.z_index = Z_DECOR[k]
		couches[k] = n
		_ajouter(racine, n)
	for e in d["decors"]:
		var plan: String = e.get("plan", "fond")
		var parent: Node2D = couches.get(plan, couches["fond"])
		var nom: String = e["nom"]
		var miroir: bool = e.get("miroir", false)
		var s := sprite(nom, e["x"], e["y"], miroir)
		if e.has("teinte"):
			s.modulate = Color(e["teinte"])
		if e.has("alpha"):
			s.modulate.a = float(e["alpha"])
		if e.has("z"):
			s.z_index = int(e["z"])
		if e.get("ajout", false):
			s.material = _mat("ajout")
		_ajouter(parent, s)
		# l'arbre de verre : sa sève lumineuse par-dessus
		if cat.has(nom + "_seve"):
			var sv := sprite(nom + "_seve", e["x"], e["y"], miroir)
			sv.modulate = s.modulate
			_ajouter(parent, sv)
		# les arbres à lanternes et les fruitiers : capsules et fruits pendus aux branches (balancier propre)
		var cat_e: Dictionary = cat.get(nom, {})
		if cat_e.has("capsules") and e.get("capsules", true):
			var i := 0
			for c in cat_e["capsules"]:
				var cx: float = float(c[0])
				if miroir:
					cx = float(cat_e["l"]) - 1.0 - cx
				var px := s.position.x + cx
				var py := s.position.y + float(c[1])
				var lanterne := nom.begins_with("lanternes")
				var cn := ("capsule_m%d" % (1 + (i * 5 + int(e["x"])) % 6)) if lanterne else ("fruit_%d" % (1 + (i * 3 + int(e["x"])) % 6))
				if lanterne and i % 4 == 3:
					cn = "capsule_v%d" % (1 + i % 3)
				var cs := sprite(cn, px, py)
				cs.position = Vector2(roundf(px - float(cat[cn]["ancre"][0])), roundf(py - float(cat[cn]["ancre"][1])))
				_ajouter(parent, cs)
				if lanterne and cn.begins_with("capsule_m") and i % 2 == 0:
					var hl := sprite("halo_chaud", px, py + 8)
					hl.material = _mat("ajout")
					hl.modulate = Color(1, 1, 1, 0.55)
					_ajouter(parent, hl)
				i += 1
		# une lueur en addition (bulbe, champignons lumineux, fenêtre)
		if e.has("halo"):
			var hl := sprite(e["halo"], e["x"] + float(e.get("halo_dx", 0)), e["y"] + float(e.get("halo_dy", 0)))
			hl.material = _mat("ajout")
			hl.modulate = Color(1, 1, 1, float(e.get("halo_alpha", 0.7)))
			_ajouter(parent, hl)


# --- Plantes interactives -----------------------------------------------------------------------------------
func _zone(parent: Node, r: Rect2) -> Area2D:
	var a := Area2D.new()
	a.name = "Zone"
	a.collision_layer = 0
	a.collision_mask = 1
	_ajouter(parent, a)
	_rect(a, r)
	return a


func plantes(d: Dictionary, racine: Node2D) -> void:
	var couche := Node2D.new()
	couche.name = "Plantes"
	couche.z_index = 2
	_ajouter(racine, couche)
	var n := 0
	for p in d["plantes"]:
		n += 1
		var x: float = p["x"]
		var y: float = p["y"]
		var t: String = p["type"]
		var nd: Node2D
		var miroir: bool = p.get("miroir", false)
		match t:
			"souffle":
				nd = Node2D.new()
				nd.set_script(load("res://monde/scripts/plantes/souffle.gd"))
				nd.position = Vector2(x, y)
				_ajouter(couche, nd)
				var s := sprite(p.get("nom", "souffle_1"), 0, 0, miroir)
				s.name = "Sprite"
				_ajouter(nd, s)
				var gr := CPUParticles2D.new()
				gr.name = "Graines"
				gr.emitting = false
				gr.one_shot = true
				gr.amount = 14
				gr.lifetime = 3.0
				gr.explosiveness = 0.85
				gr.texture = load(cat["p_graine"]["fichier"])
				gr.position = Vector2(0, -10)
				gr.direction = Vector2(0, -1)
				gr.spread = 70.0
				gr.initial_velocity_min = 25.0
				gr.initial_velocity_max = 60.0
				gr.gravity = Vector2(6, 10)
				gr.damping_min = 18.0
				gr.damping_max = 26.0
				gr.scale_amount_min = 0.7
				gr.scale_amount_max = 1.0
				gr.z_index = 9
				_ajouter(nd, gr)
				_zone(nd, Rect2(-14, -24, 28, 24))
			"feuille_pont":
				nd = Node2D.new()
				nd.set_script(load("res://monde/scripts/plantes/feuille_pont.gd"))
				nd.position = Vector2(x, y)
				_ajouter(couche, nd)
				var lg := int(p.get("longueur", 64))
				var s := sprite("feuille_pont_%d" % lg, 0, 0, miroir)
				s.name = "Sprite"
				_ajouter(nd, s)
				var sens := -1.0 if miroir else 1.0
				var corps := StaticBody2D.new()
				corps.name = "Corps"
				_ajouter(nd, corps)
				var f := CollisionShape2D.new()
				f.name = "Forme"
				var r := RectangleShape2D.new()
				r.size = Vector2(lg, 6)
				f.shape = r
				f.one_way_collision = true
				f.position = Vector2(sens * (lg * 0.5 + 2.0), 0)
				_ajouter(corps, f)
				var x0 := -56.0 if sens > 0 else -lg - 56.0
				_zone(nd, Rect2(x0, -72, lg + 112.0, 76))
			"bulbe":
				nd = Node2D.new()
				nd.set_script(load("res://monde/scripts/plantes/bulbe.gd"))
				nd.position = Vector2(x, y)
				nd.set("chaine", p.get("chaine", ""))
				nd.set("ordre", int(p.get("ordre", 0)))
				_ajouter(couche, nd)
				var s := sprite("bulbe", 0, 0, miroir)
				s.name = "Sprite"
				_ajouter(nd, s)
				var hl := sprite("halo_bulbe", 0, -10)
				hl.name = "Halo"
				hl.material = _mat("ajout")
				_ajouter(nd, hl)
				_zone(nd, Rect2(-16, -40, 32, 40))
			"lianes":
				var lb := StaticBody2D.new()
				lb.set_script(load("res://monde/scripts/plantes/lianes.gd"))
				lb.position = Vector2(x, y)
				lb.set("cle", "%s_%d" % [d["id"], n])
				lb.set("cote", int(p.get("cote", 0)))
				_ajouter(couche, lb)
				var s := sprite(p.get("nom", "lianes_1"), 0, 0, miroir)
				s.name = "Sprite"
				_ajouter(lb, s)
				var f := CollisionShape2D.new()
				f.name = "Forme"
				var r := RectangleShape2D.new()
				var hh := float(p.get("hauteur", 84))
				r.size = Vector2(20, hh)
				f.shape = r
				f.position = Vector2(0, hh * 0.5)
				_ajouter(lb, f)
				_etat(lb, d["id"])
				continue
			"clochettes":
				nd = Node2D.new()
				nd.set_script(load("res://monde/scripts/plantes/clochettes.gd"))
				nd.position = Vector2(x, y)
				_ajouter(couche, nd)
				var s := sprite(p.get("nom", "clochettes_1"), 0, 0, miroir)
				s.name = "Sprite"
				_ajouter(nd, s)
				_zone(nd, Rect2(-30, -70, 60, 70) if not miroir else Rect2(-30, -70, 60, 70))
			_:
				bilan.append("plante inconnue : " + t)


func _etat(n: Node, sid: String) -> void:
	n.add_to_group("etat_" + sid, true)


# --- Interactions, eau, lumière, brume, particules ----------------------------------------------------------
func interactions(d: Dictionary, racine: Node2D) -> void:
	var couche := Node2D.new()
	couche.name = "Interactions"
	couche.z_index = 4
	_ajouter(racine, couche)
	var listes := [["observer", d["observables"]], ["souvenir", d["souvenirs"]], ["porte", d["portes"]]]
	var n := 0
	for l in listes:
		for e in l[1]:
			n += 1
			var a := Area2D.new()
			a.set_script(load("res://monde/scripts/plantes/interaction.gd"))
			a.name = "%s%d" % [l[0].capitalize(), n]
			a.collision_layer = 0
			a.collision_mask = 1
			a.set("sorte", l[0])
			a.position = Vector2(e["x"], e["y"])
			var larg := 40.0
			match l[0]:
				"observer":
					a.set("texte", e["texte"])
				"souvenir":
					a.set("texte", e["texte"])
					a.set("cle", "%s_%s" % [d["id"], e["nom"]])
					larg = 28.0
				"porte":
					a.set("vers", e["vers"])
					a.set("arrivee", e["arrivee"])
					larg = maxf(24.0, float(e["l"]))
			_ajouter(couche, a)
			_rect(a, Rect2(-larg * 0.5, -44, larg, 44))
			if l[0] == "souvenir":
				var ec := Node2D.new()
				ec.name = "Eclat"
				ec.position = Vector2(0, -10)
				_ajouter(a, ec)
				var hl := sprite("halo_mauve", 0, 0)
				hl.material = _mat("ajout")
				_ajouter(ec, hl)
				var c := sprite("p_lueur", 0, 0)
				c.position = Vector2(-1, -1)
				_ajouter(ec, c)
				_etat(a, d["id"])


func eaux(d: Dictionary, racine: Node2D) -> void:
	if d["eaux"].is_empty() and d["cascades"].is_empty():
		return
	var couche := Node2D.new()
	couche.name = "Eaux"
	_ajouter(racine, couche)
	for e in d["eaux"]:
		var r := ColorRect.new()
		r.position = Vector2(e["x"], e["y"])
		r.size = Vector2(e["l"], e["h"])
		r.z_index = 8
		r.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var m := ShaderMaterial.new()
		m.shader = load("res://monde/shaders/eau.gdshader")
		m.set_shader_parameter("hauteur_px", float(e["h"]))
		m.set_shader_parameter("reflet", 0.35 if e.get("reflet", true) else 0.0)
		r.material = m
		_ajouter(couche, r)
	for e in d["cascades"]:
		var r := ColorRect.new()
		r.position = Vector2(e["x"], e["y"])
		r.size = Vector2(e["l"], e["h"])
		r.z_index = 9 if e.get("devant", true) else -15
		r.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var m := ShaderMaterial.new()
		m.shader = load("res://monde/shaders/cascade.gdshader")
		m.set_shader_parameter("taille", Vector2(e["l"], e["h"]))
		r.material = m
		_ajouter(couche, r)


func lumieres(d: Dictionary, racine: Node2D) -> void:
	if d["lumieres"].is_empty():
		return
	var couche := Node2D.new()
	couche.name = "Lumieres"
	_ajouter(racine, couche)
	var tex: Texture2D = load(cat["lumiere_paliers"]["fichier"])
	for e in d["lumieres"]:
		var l := PointLight2D.new()
		l.texture = tex
		l.position = Vector2(e["x"], e["y"])
		l.texture_scale = float(e["rayon"]) / 64.0
		l.color = Color(e["couleur"])
		l.energy = float(e["energie"])
		_ajouter(couche, l)


func brumes(d: Dictionary, racine: Node2D) -> void:
	if d["brumes"].is_empty():
		return
	var tex: Texture2D = load(cat["brume"]["fichier"])
	var couche := Node2D.new()
	couche.name = "Brumes"
	_ajouter(racine, couche)
	var i := 0
	for e in d["brumes"]:
		var s := Sprite2D.new()
		s.texture = tex
		s.centered = false
		s.region_enabled = true
		s.region_rect = Rect2(0, 0, e["l"], 48)
		s.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
		s.position = Vector2(e["x"], float(e["y"]) - 30.0)
		s.z_index = 12 if e.get("devant", false) else -10
		var m := ShaderMaterial.new()
		m.shader = load("res://monde/shaders/brume.gdshader")
		var c := Color(d["brume_couleur"])
		c.a = float(e.get("alpha", 0.22))
		m.set_shader_parameter("teinte", c)
		m.set_shader_parameter("vitesse", (4.0 + 3.0 * i) * (1.0 if i % 2 == 0 else -1.0))
		s.material = m
		_ajouter(couche, s)
		i += 1


const PARTICULES := {
	# texture, vie, vitesse min/max, direction, gravité, densité (par 10 000 px²)
	"graine": ["p_graine", 14.0, 6.0, 14.0, Vector2(1, 0.25), Vector2(0, 1.5), 0.25],
	"pollen": ["p_pollen", 10.0, 3.0, 8.0, Vector2(0.4, -1), Vector2(0, -0.5), 0.6],
	"spore": ["p_spore", 12.0, 2.0, 6.0, Vector2(0, -1), Vector2(0, -0.8), 0.45],
	"goutte": ["p_goutte", 1.4, 20.0, 50.0, Vector2(0, 1), Vector2(0, 260), 1.2],
	"poussiere": ["p_poussiere", 12.0, 1.0, 4.0, Vector2(1, 0.3), Vector2(0, 0.4), 0.5],
	"lueur": ["p_lueur", 7.0, 3.0, 9.0, Vector2(1, -0.2), Vector2(0, 0), 0.18],
}


func particules(d: Dictionary, racine: Node2D) -> void:
	if d["particules"].is_empty():
		return
	var couche := Node2D.new()
	couche.name = "Particules"
	couche.z_index = 11
	_ajouter(racine, couche)
	for e in d["particules"]:
		var cfg: Array = PARTICULES.get(e["type"], PARTICULES["pollen"])
		var p := CPUParticles2D.new()
		p.name = String(e["type"]).capitalize()
		p.texture = load(cat[cfg[0]]["fichier"])
		var l := float(e["l"])
		var h := float(e["h"])
		p.position = Vector2(float(e["x"]) + l * 0.5, float(e["y"]) + h * 0.5)
		p.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
		p.emission_rect_extents = Vector2(l * 0.5, h * 0.5)
		var nb = e.get("n")
		p.amount = int(nb) if nb != null else clampi(int(l * h / 10000.0 * cfg[6]), 4, 90)
		p.lifetime = cfg[1]
		p.preprocess = cfg[1]
		p.direction = cfg[4]
		p.spread = 35.0
		p.initial_velocity_min = cfg[2]
		p.initial_velocity_max = cfg[3]
		p.gravity = cfg[5]
		if e["type"] == "lueur":
			var cb := Curve.new()
			cb.add_point(Vector2(0, 0))
			cb.add_point(Vector2(0.2, 1))
			cb.add_point(Vector2(0.8, 1))
			cb.add_point(Vector2(1, 0))
			p.scale_amount_curve = cb
			p.material = _mat("ajout")
		var grad := Gradient.new()
		grad.set_color(0, Color(1, 1, 1, 0))
		grad.set_color(1, Color(1, 1, 1, 0))
		grad.add_point(0.15, Color(1, 1, 1, 1))
		grad.add_point(0.85, Color(1, 1, 1, 1))
		p.color_ramp = grad
		_ajouter(couche, p)


# --- Plans de parallaxe -------------------------------------------------------------------------------------
func plans(d: Dictionary, racine: Node2D) -> void:
	for k in ["p0", "p1", "p2", "p3", "mur", "p5"]:
		if not d["plans"].has(k):
			continue
		var e: Dictionary = d["plans"][k]
		var px := Parallax2D.new()
		px.name = k.to_upper() if k != "mur" else "Mur"
		px.scroll_scale = Vector2(e["echelle"][0], e["echelle"][1])
		px.z_index = Z_PLAN[k]
		_ajouter(racine, px)
		var s := Sprite2D.new()
		s.texture = load(e["fichier"])
		s.centered = false
		var dec = e.get("decalage", [0, 0])
		s.position = Vector2(dec[0], dec[1])
		_ajouter(px, s)


# --- La salle -----------------------------------------------------------------------------------------------
func _ajouter(parent: Node, n: Node) -> void:
	parent.add_child(n, true)


func _posseder(racine: Node, n: Node) -> void:
	for c in n.get_children():
		c.owner = racine
		_posseder(racine, c)


func construire(d: Dictionary) -> void:
	materiaux.clear()
	var racine := Node2D.new()
	racine.name = "Salle%s" % d["id"]
	racine.set_script(load("res://monde/scripts/salle.gd"))
	racine.set("id", d["id"])
	racine.set("nom", d["nom"])
	racine.set("secteur", d["secteur"])
	racine.set("taille", Vector2(d["largeur"], d["hauteur"]))
	racine.set("interieur", d["interieur"])
	if d["origine"] != null:
		racine.set("origine", Vector2(d["origine"][0], d["origine"][1]))
	racine.set("sorties", d["sorties"])
	var arr := {}
	for k in d["arrivees"]:
		arr[k] = Vector2(d["arrivees"][k][0], d["arrivees"][k][1])
	racine.set("arrivees", arr)
	racine.set("ambiance", Color(d["ambiance"]))
	var amb := CanvasModulate.new()
	amb.name = "Ambiance"
	amb.color = Color(d["ambiance"])
	_ajouter(racine, amb)
	plans(d, racine)
	decors(d, racine)
	terrain(d, racine)
	plantes(d, racine)
	interactions(d, racine)
	eaux(d, racine)
	lumieres(d, racine)
	brumes(d, racine)
	particules(d, racine)
	bords(d, racine)
	_posseder(racine, racine)
	var ps := PackedScene.new()
	var err := ps.pack(racine)
	if err != OK:
		bilan.append("salle %s : erreur d'empaquetage %d" % [d["id"], err])
		return
	err = ResourceSaver.save(ps, SALLES + "salle_%s.tscn" % d["id"])
	if err != OK:
		bilan.append("salle %s : erreur d'écriture %d" % [d["id"], err])
	racine.free()
