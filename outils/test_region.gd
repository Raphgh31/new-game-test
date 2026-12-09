extends SceneTree
## Test du Hameau des Ronces, sans écran : le vrai héros, les vraies salles, les commandes simulées.
##
##   godot --headless --path apercu-jeu --script ../outils/test_region.gd [-- --seulement=17,18]
##
## Vérifie : chaque point d'arrivée (le héros s'y pose, sur un sol, sans tomber hors de la salle) ; chaque
## jonction, dans les deux sens (marcher vers la sortie, tomber dans un trou, sauter dans un trou du plafond
## depuis la marche prévue dessous) ; chaque porte (on arrive dans la bonne salle, sur un sol). Les passages à
## sens unique voulus (raccourcis, chutes) sont listés dans SENS_UNIQUE.

## a → b qui ne doit PAS marcher dans ce sens (ou pas sans réveiller les lianes) ; b → a reste vérifié
const SENS_UNIQUE := {"29>24": "lianes dormantes (à réveiller depuis 29)", "24>29": "lianes dormantes (côté 24 : fermées)",
		"29>26": "chute cachée (on ne remonte pas)", "25>22": "", "22>25": "corniche haute, on n'y remonte pas"}

var region: Node
var echecs := []
var reussites := 0
var choix := []


func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--seulement="):
			choix = a.trim_prefix("--seulement=").split(",")
	region = load("res://monde/hameau/region.tscn").instantiate()
	root.add_child(region)
	_lancer.call_deferred()


func _images(n: int) -> void:
	for i in n:
		await physics_frame


func _relacher() -> void:
	for a in ["gauche", "droite", "saut", "bas", "courir", "haut"]:
		Input.action_release(a)


func _ok(cond: bool, quoi: String) -> void:
	if cond:
		reussites += 1
	else:
		echecs.append(quoi)
		print("ÉCHEC : ", quoi)


func _concerne(ids: Array) -> bool:
	if choix.is_empty():
		return true
	for i in ids:
		if i in choix:
			return true
	return false


func _lancer() -> void:
	await _images(3)
	var d: Dictionary = region.donnees
	var ids: Array = d["salles"].keys()
	ids.sort()
	# 1. les points d'arrivée
	for sid in ids:
		if not _concerne([sid]):
			continue
		region.entrer(sid)
		await _images(2)
		for nom in region.salle.arrivees:
			await _arrivee(sid, nom)
	# 2. les jonctions, dans les deux sens
	for j in d["jonctions"]:
		for sens in [[j["a"], j["b"]], [j["b"], j["a"]]]:
			if not _concerne(sens):
				continue
			var cle: String = "%s>%s" % sens
			if SENS_UNIQUE.has(cle):
				continue
			await _jonction(sens[0], sens[1])
	# 3. les portes
	for sid in ids:
		if not _concerne([sid]):
			continue
		region.entrer(sid)
		await _images(2)
		var portes := []
		for n in region.salle.find_children("*", "Area2D", true, false):
			if n.get("sorte") == "porte":
				portes.append([n.position + n.get_parent().position, n.vers, n.arrivee])
		for p in portes:
			await _porte(sid, p[0], p[1], p[2])
	_relacher()
	print("--- test de la région : %d réussites, %d échecs" % [reussites, echecs.size()])
	for e in echecs:
		print("  ", e)
	quit(1 if echecs.size() > 0 else 0)


func _arrivee(sid: String, nom: String) -> void:
	region.entrer(sid, nom)
	var sol := false
	for i in 90:
		await physics_frame
		if region.heros.is_on_floor():
			sol = true
	var p: Vector2 = region.heros.position
	_ok(region.salle_id == sid and sol and p.y < region.salle.taille.y + 8.0,
			"arrivée %s/%s : sol=%s position=%s salle=%s" % [sid, nom, sol, p, region.salle_id])


func _jonction(a: String, b: String) -> void:
	region.entrer(a)
	await _images(2)
	var s: Dictionary = {}
	for x in region.salle.sorties:
		if x["vers"] == b:
			s = x
	if s.is_empty():
		_ok(false, "jonction %s → %s : pas de sortie" % [a, b])
		return
	var t: Vector2 = region.salle.taille
	var h: CharacterBody2D = region.heros
	var reussi := false
	match s["cote"]:
		"droite", "gauche":
			var droite: bool = s["cote"] == "droite"
			h.position = Vector2(t.x - 40.0 if droite else 40.0, float(s["fin"]) - 2.0)
			h.velocity = Vector2.ZERO
			await _images(4)
			Input.action_press("droite" if droite else "gauche")
			for i in 240:
				await physics_frame
				if region.salle_id == b:
					reussi = true
					break
			# encore quelques pas dans la nouvelle salle : il doit tenir sur un sol
			for i in 30:
				await physics_frame
			_relacher()
		"bas":
			h.position = Vector2((float(s["debut"]) + float(s["fin"])) * 0.5, t.y - 20.0)
			h.velocity = Vector2.ZERO
			for i in 120:
				await physics_frame
				if region.salle_id == b:
					reussi = true
					break
		"haut":
			for cote in ["droite", "gauche"]:
				region.entrer(a)
				await _images(2)
				var x: float = float(s["fin"]) - 12.0 if cote == "droite" else float(s["debut"]) + 12.0
				h.position = Vector2(x, 32.0)
				h.velocity = Vector2.ZERO
				await _images(24)
				Input.action_press("saut")
				Input.action_press(cote)
				for i in 120:
					await physics_frame
					if i == 24:
						Input.action_release("saut")
				_relacher()
				for i in 30:
					await physics_frame
				if region.salle_id == b and h.is_on_floor():
					reussi = true
					break
	var sol := false
	for i in 90:
		await physics_frame
		if h.is_on_floor():
			sol = true
			break
	_ok(reussi and region.salle_id == b and sol,
			"jonction %s → %s (%s) : salle=%s sol=%s position=%s" % [a, b, s["cote"], region.salle_id, sol, h.position])


func _porte(sid: String, ou: Vector2, vers: String, arrivee: String) -> void:
	region.entrer(sid)
	await _images(2)
	region.heros.position = ou
	region.heros.velocity = Vector2.ZERO
	await _images(20)
	var porte: Node = null
	for n in get_nodes_in_group("interactions"):
		if n.get("sorte") == "porte" and n.dedans and n.vers == vers:
			porte = n
	if porte == null:
		_ok(false, "porte %s → %s : le héros n'est pas dans la zone (%s)" % [sid, vers, region.heros.position])
		return
	await region._agir(porte)
	await _images(30)
	var sol: bool = region.heros.is_on_floor()
	_ok(region.salle_id == vers and region.salle.arrivees.has(arrivee) and sol,
			"porte %s → %s/%s : salle=%s sol=%s" % [sid, vers, arrivee, region.salle_id, sol])
