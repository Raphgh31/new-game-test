extends SceneTree
## Test de la locomotion (docs/locomotion.md) dans la vraie salle d'essai, sans écran :
## godot --headless --path apercu-jeu --script ../outils/test_locomotion.gd
## Chaque cas écrit OK ou ÉCHEC ; le code de sortie est le nombre d'échecs.

var salle: Node
var h: Heros
var echecs := 0
var evts := []


func _init() -> void:
	salle = load("res://apercu.tscn").instantiate()
	root.add_child(salle)
	_deroule.call_deferred()


func _attendre(s: float) -> void:
	for i in maxi(1, roundi(s * 60.0)):
		await physics_frame


func _verifier(quoi: String, ok: bool, detail := "") -> void:
	print("%s  %-58s %s" % ["OK   " if ok else "ÉCHEC", quoi, detail])
	if not ok:
		echecs += 1


func _lacher_tout() -> void:
	for a in ["gauche", "droite", "bas", "saut", "courir", "ruee", "estoc", "sepale"]:
		Input.action_release(a)


func _placer(p: Vector2, v := Vector2.ZERO) -> void:
	_lacher_tout()
	await _attendre(0.05)
	h.position = p
	h.velocity = v
	h.sens = 1
	await _attendre(0.05)


func _deroule() -> void:
	await _attendre(0.3)
	h = salle.heros
	salle.lanceur_actif = false
	h.evenement.connect(func(n: String, _o: Vector2, f: float) -> void: evts.append([n, f]))
	var sol: float = salle.SOL

	# 1. Coyote : il quitte le rebord de droite en marchant, saute 50 ms plus tard
	await _placer(Vector2(900, 448))
	Input.action_press("droite")
	var t := 0.0
	while h.is_on_floor() and t < 1.0:
		await physics_frame
		t += 1.0 / 60.0
	await _attendre(0.05)
	Input.action_press("saut")
	await _attendre(0.05)
	_verifier("coyote : saut 50 ms après le bord", h.velocity.y < -300.0, "vy %d" % h.velocity.y)
	# … mais pas 250 ms après
	await _placer(Vector2(900, 448))
	Input.action_press("droite")
	t = 0.0
	while h.is_on_floor() and t < 1.0:
		await physics_frame
		t += 1.0 / 60.0
	await _attendre(0.25)
	Input.action_press("saut")
	await _attendre(0.02)
	_verifier("pas de saut 250 ms après le bord", h.velocity.y > 0.0, "vy %d" % h.velocity.y)

	# 2. Tampon : saut demandé à 10 px du sol, tenu : il repart à l'atterrissage, saut entier
	await _placer(Vector2(400, sol - 60), Vector2(0, 300))
	while h.position.y < sol - 12.0:
		await physics_frame
	Input.action_press("saut")
	var y_min := 999.0
	for i in 70:
		await physics_frame
		y_min = minf(y_min, h.position.y)
	_verifier("tampon : saut demandé avant le sol, parti à l'atterrissage", sol - y_min > 85.0, "%.1f px" % (sol - y_min))
	# demandé et relâché avant le sol : saut court
	await _placer(Vector2(400, sol - 60), Vector2(0, 300))
	while h.position.y < sol - 12.0:
		await physics_frame
	Input.action_press("saut")
	await _attendre(0.03)
	Input.action_release("saut")
	y_min = 999.0
	for i in 70:
		await physics_frame
		y_min = minf(y_min, h.position.y)
	_verifier("tampon, bouton déjà relâché : saut court", sol - y_min > 8.0 and sol - y_min < 40.0, "%.1f px" % (sol - y_min))

	# 3. Saut entier et sommet : la hauteur ne change pas (93 px)
	await _placer(Vector2(400, sol))
	Input.action_press("saut")
	y_min = 999.0
	for i in 70:
		await physics_frame
		y_min = minf(y_min, h.position.y)
	_verifier("saut entier : 93 px (suspension au sommet sans gain de hauteur)", absf(sol - y_min - 93.5) < 1.0, "%.1f px" % (sol - y_min))

	# 4. Glissade murale contre le mur de droite, puis saut mural
	await _placer(Vector2(940, 300), Vector2(0, 200))
	Input.action_press("droite")
	await _attendre(0.5)
	_verifier("glissade murale (mur de droite)", h.etat == "mur" and absf(h.velocity.y - h.R.glisse_mur) < 2.0,
			"état %s vy %d anim %s sens %d" % [h.etat, h.velocity.y, salle.animateur.nom, salle.animateur.sens])
	_verifier("glissade : la pose dessinée", salle.animateur.nom == "glissade_mur", salle.animateur.nom)
	_verifier("en glissade, il regarde à l'opposé du mur", salle.animateur.sens == -1)
	Input.action_press("saut")
	await _attendre(0.03)
	_verifier("saut mural : part à l'opposé, vers le haut", h.velocity.x < -150.0 and h.velocity.y < -300.0,
			"vx %d vy %d" % [h.velocity.x, h.velocity.y])
	await _attendre(0.05)
	_verifier("après le saut mural, il regarde où il part", salle.animateur.sens == -1, "sens %d" % salle.animateur.sens)
	Input.action_release("saut")

	# 5. Un seul saut mural avant de retoucher le sol (7 décembre, retour de Raph) : on ne grimpe plus un mur en les enchaînant
	evts.clear()
	await _placer(Vector2(12, sol))
	y_min = 999.0
	Input.action_press("gauche")
	for k in 8:
		Input.action_press("saut")
		await _attendre(0.30)
		Input.action_release("saut")
		await _attendre(0.08)
		y_min = minf(y_min, h.position.y)
	# deux sauts muraux jamais à la suite : il faut retoucher le sol (réception) entre les deux
	var suite := 0
	var pire := 0
	var n_muraux := 0
	for e in evts:
		if e[0] == "saut_mural":
			suite += 1
			n_muraux += 1
			pire = maxi(pire, suite)
		elif e[0] in ["reception", "reception_lourde"]:
			suite = 0
	_verifier("un seul saut mural entre deux passages au sol", n_muraux >= 1 and pire == 1,
			"%d saut(s) mural(aux), au plus %d à la suite, monté de %.0f px" % [n_muraux, pire, sol - y_min])
	_verifier("on ne grimpe plus un mur", sol - y_min < 200.0, "monté de %.0f px" % (sol - y_min))
	_lacher_tout()
	await _attendre(1.0)

	# 5 bis. Endurance : au bout de 2,5 s de glissade, il lâche et tombe ; plus de glissade avant le sol
	evts.clear()
	await _placer(Vector2(940, 60), Vector2(0, 100))
	Input.action_press("droite")
	var t_mur := 0.0
	var vu_cede := false
	var vy_cede := 0.0
	for i in 400:
		await physics_frame
		if h.etat == "mur":
			t_mur += 1.0 / 60.0
			if salle.animateur.nom == "glissade_cede":
				vu_cede = true
				vy_cede = maxf(vy_cede, h.velocity.y)
		elif t_mur > 0.0:
			break
	_verifier("il lâche le mur au bout de %.1f s" % h.R.endurance_mur, absf(t_mur - h.R.endurance_mur) < 0.1, "%.2f s au mur" % t_mur)
	_verifier("les mains cèdent avant (image, glissade plus rapide)", vu_cede and vy_cede > h.R.glisse_mur + 60.0,
			"vy %d" % vy_cede)
	var reprend := false
	while not h.is_on_floor():
		await physics_frame
		reprend = reprend or h.etat == "mur"
	_verifier("après avoir lâché, pas de nouvelle glissade avant le sol", not reprend)
	Input.action_press("saut")
	await _attendre(0.05)
	Input.action_release("saut")
	await _attendre(0.2)
	_lacher_tout()
	await _attendre(0.6)
	Input.action_press("droite")
	var regrip := false
	for i in 60:
		await physics_frame
		regrip = regrip or h.etat == "mur"
	_verifier("au sol, l'endurance revient (glissade possible)", regrip or h.is_on_floor(), "état %s" % h.etat)
	_lacher_tout()

	# 6. Le flanc d'un rebord de 16 px n'est pas un mur
	await _placer(Vector2(735, 430), Vector2(0, 100))
	Input.action_press("droite")
	var vu_mur := false
	for i in 40:
		await physics_frame
		vu_mur = vu_mur or h.etat == "mur"
	_verifier("pas de glissade contre le flanc d'un rebord de 16 px", not vu_mur)

	# 7. Ruée au sol : vitesse, durée, distance ; puis recharge
	await _placer(Vector2(300, sol))
	await _attendre(0.6)
	var x0 := h.position.x
	Input.action_press("ruee")
	await _attendre(0.04)
	_verifier("ruée : départ immédiat à %d px/s" % h.R.vitesse_ruee, h.etat == "ruee" and absf(h.velocity.x - h.R.vitesse_ruee) < 1.0,
			"état %s vx %d" % [h.etat, h.velocity.x])
	_verifier("ruée : la pose dessinée", salle.animateur.nom == "ruee", salle.animateur.nom)
	Input.action_release("ruee")
	await _attendre(0.25)
	_verifier("ruée finie, distance lisible", h.etat == "sol" and h.position.x - x0 > 65.0 and h.position.x - x0 < 105.0,
			"%.0f px" % (h.position.x - x0))
	# une seule ruée en l'air
	await _placer(Vector2(300, 250))
	await _attendre(0.5)
	h.position = Vector2(300, 250)
	h.velocity = Vector2.ZERO
	Input.action_press("ruee")
	await _attendre(0.03)
	Input.action_release("ruee")
	var vy_ruee := h.velocity.y
	await _attendre(0.5)
	Input.action_press("ruee")
	await _attendre(0.03)
	_verifier("ruée en l'air : gravité coupée", vy_ruee == 0.0)
	_verifier("une seule ruée en l'air (rendue au sol)", h.etat != "ruee", "état %s" % h.etat)
	Input.action_release("ruee")

	# 8. Ruée puis saut : l'élan se garde
	await _placer(Vector2(200, sol))
	await _attendre(0.6)
	Input.action_press("droite")
	Input.action_press("ruee")
	await _attendre(0.08)
	Input.action_press("saut")
	await _attendre(0.2)
	_verifier("saut pendant la ruée : l'élan se garde", h.velocity.x > Heros.COURSE, "vx %d" % h.velocity.x)

	# 9. Chute rapide et réception lourde
	evts.clear()
	await _placer(Vector2(400, 100))
	Input.action_press("bas")
	var vmax := 0.0
	while not h.is_on_floor():
		await physics_frame
		vmax = maxf(vmax, h.velocity.y)
	_verifier("chute rapide : bas tenu, jusqu'à %d px/s" % h.R.chute_rapide, absf(vmax - h.R.chute_rapide) < 1.0, "%d" % vmax)
	await _attendre(0.02)
	var lourde := evts.any(func(e): return e[0] == "reception_lourde")
	_verifier("réception lourde signalée (poussière, secousse)", lourde)
	_verifier("réception lourde : sa propre animation, pliée plus bas", salle.animateur.nom == "reception_lourde", salle.animateur.nom)

	# 10. Correction de coin : la tête accroche de 2 px le coin du promontoire, il passe
	await _placer(Vector2(121, 190), Vector2(0, -320))
	await _attendre(0.25)
	_verifier("correction de coin au plafond (2 px)", h.position.y < 150.0 and h.position.x >= 121.0,
			"x %.0f y %.0f" % [h.position.x, h.position.y])
	# … mais pas si le coin dépasse de 8 px
	await _placer(Vector2(115, 190), Vector2(0, -320))
	await _attendre(0.25)
	_verifier("pas de correction au-delà de 4 px", h.position.y > 180.0, "x %.0f y %.0f" % [h.position.x, h.position.y])

	# 11. La plongeante (bas + saut en l'air) prend le saut : pas de rebond à l'atterrissage
	await _placer(Vector2(400, 300))
	Input.action_press("bas")
	Input.action_press("saut")
	await _attendre(0.1)
	_verifier("plongeante toujours là (bas + saut en l'air)", h.sepale.etat == "estoc" and h.sepale.coup == "plonge")
	Input.action_release("saut")
	Input.action_release("bas")
	for i in 120:
		await physics_frame
		if h.is_on_floor():
			break
	await _attendre(0.3)
	_verifier("pas de saut parasite après la plongeante", h.is_on_floor(), "vy %d" % h.velocity.y)

	# 12. Le planage ne se change pas en glissade murale
	await _placer(Vector2(930, 200))
	Input.action_press("sepale")
	await _attendre(0.4)
	Input.action_press("droite")
	await _attendre(0.4)
	_verifier("le Sépale ouvert ne s'accroche pas au mur", h.etat != "mur", "état %s arme %s" % [h.etat, h.sepale.etat])

	# 13. Accroupi (8 décembre) : bas tenu au sol ; la marche basse de droite (32 px sous elle) ne se passe qu'accroupi
	var anim: Node = salle.animateur
	await _placer(Vector2(560, sol))
	Input.action_press("bas")
	await _attendre(0.1)
	_verifier("accroupi : bas tenu au sol", h.accroupi and anim.nom == "accroupi_entree", "anim %s" % anim.nom)
	await _attendre(0.4)
	_verifier("accroupi : il respire (repos accroupi)", anim.nom == "accroupi", anim.nom)
	_verifier("à découvert, la pointe de la capuche reste levée", not h.plafond_bas() and anim.pli == 0, "pli %d" % anim.pli)
	Input.action_press("droite")
	await _attendre(0.5)
	_verifier("marche accroupie à 72 px/s", absf(h.velocity.x - h.R.vitesse_accroupi) < 1.0 and anim.nom == "accroupi_marche",
			"vx %d anim %s" % [h.velocity.x, anim.nom])
	Input.action_press("courir")
	Input.action_press("ruee")
	await _attendre(0.2)
	_verifier("accroupi : ni course ni ruée", h.etat == "sol" and absf(h.velocity.x - h.R.vitesse_accroupi) < 1.0,
			"état %s vx %d" % [h.etat, h.velocity.x])
	Input.action_release("courir")
	Input.action_release("ruee")
	Input.action_press("estoc")
	await _attendre(0.1)
	Input.action_release("estoc")
	_verifier("accroupi : l'arme reste rangée", h.sepale.etat == "range", h.sepale.etat)
	# debout, il bute contre la marche basse ; accroupi, il passe dessous
	await _placer(Vector2(700, sol))
	Input.action_press("droite")
	await _attendre(1.0)
	_verifier("debout, il bute contre la marche basse", h.position.x < 752.0, "x %.0f" % h.position.x)
	Input.action_press("bas")
	await _attendre(1.2)
	_verifier("accroupi, il passe dessous", h.position.x > 770.0 and h.accroupi, "x %.0f" % h.position.x)
	_verifier("sous la marche, la pointe de la capuche est pliée", h.plafond_bas() and anim.nom == "accroupi_marche_pli2",
			"anim %s" % anim.nom)
	Input.action_release("droite")
	Input.action_release("bas")
	await _attendre(0.3)
	_verifier("sous la marche, il reste accroupi (bas lâché)", h.accroupi and anim.nom == "accroupi_pli2", "anim %s" % anim.nom)
	Input.action_press("saut")
	await _attendre(0.2)
	Input.action_release("saut")
	_verifier("sous la marche, pas de saut", h.is_on_floor() and h.accroupi, "vy %d" % h.velocity.y)
	Input.action_press("droite")
	var t_sortie := 0.0
	while h.accroupi and t_sortie < 4.0:
		await physics_frame
		t_sortie += 1.0 / 60.0
	_verifier("sorti de dessous, il se relève seul", not h.accroupi and h.position.x > 912.0, "x %.0f" % h.position.x)
	await _attendre(0.05)
	_verifier("… en jouant la sortie", anim.nom in ["accroupi_sortie", "marche"], anim.nom)
	Input.action_release("droite")

	_lacher_tout()
	print("%d échec(s)" % echecs)
	quit(echecs)
