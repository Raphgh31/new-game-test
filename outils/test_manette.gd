extends SceneTree
## Test de la manette dans Godot, sans manette : on injecte des événements de manette (boutons nommés par leur
## place : A en bas = croix, B à droite = rond, X à gauche = carré) dans la salle d'essai.
## godot --headless --path apercu-jeu --script ../outils/test_manette.gd

var salle: Node


func _init() -> void:
	salle = load("res://apercu.tscn").instantiate()
	root.add_child(salle)
	_deroule.call_deferred()


func _bouton(b: int, presse: bool) -> void:
	var e := InputEventJoypadButton.new()
	e.button_index = b
	e.pressed = presse
	e.pressure = 1.0 if presse else 0.0
	Input.parse_input_event(e)


func _axe(a: int, v: float) -> void:
	var e := InputEventJoypadMotion.new()
	e.axis = a
	e.axis_value = v
	Input.parse_input_event(e)


func _attendre(s: float) -> void:
	for i in roundi(s * 60.0):
		await physics_frame


func _etat(quoi: String) -> void:
	var h: Heros = salle.heros
	print("%-38s %-14s arme %-10s vx %4d vy %4d" % [quoi, salle.animateur.nom, h.sepale.etat, roundi(h.velocity.x),
			roundi(h.velocity.y)])


func _deroule() -> void:
	await _attendre(0.5)
	_axe(JOY_AXIS_LEFT_X, 0.9)
	await _attendre(0.5)
	_etat("joystick à droite (marche)")
	_axe(JOY_AXIS_TRIGGER_RIGHT, 1.0)
	await _attendre(0.5)
	_etat("+ R2 (course)")
	_axe(JOY_AXIS_TRIGGER_RIGHT, 0.0)
	_axe(JOY_AXIS_LEFT_X, 0.0)
	await _attendre(0.8)
	_axe(JOY_AXIS_LEFT_X, 0.15)
	await _attendre(0.3)
	_etat("joystick à peine poussé")
	_axe(JOY_AXIS_LEFT_X, 0.0)
	_bouton(JOY_BUTTON_A, true)
	await _attendre(0.15)
	_etat("croix (saut)")
	_bouton(JOY_BUTTON_A, false)
	await _attendre(1.0)
	_bouton(JOY_BUTTON_X, true)
	await _attendre(0.05)
	_bouton(JOY_BUTTON_X, false)
	_etat("carré (estoc)")
	await _attendre(0.8)
	_bouton(JOY_BUTTON_B, true)
	await _attendre(0.25)
	_etat("rond tenu (garde)")
	_bouton(JOY_BUTTON_B, false)
	await _attendre(0.6)
	_bouton(JOY_BUTTON_A, true)
	await _attendre(0.25)
	_bouton(JOY_BUTTON_A, false)
	await _attendre(0.1)
	_axe(JOY_AXIS_LEFT_Y, 0.9)
	_bouton(JOY_BUTTON_A, true)
	await _attendre(0.05)
	_bouton(JOY_BUTTON_A, false)
	_axe(JOY_AXIS_LEFT_Y, 0.0)
	await _attendre(0.1)
	_etat("en l'air, bas + croix (plongeante)")
	await _attendre(1.5)
	_bouton(JOY_BUTTON_A, true)
	await _attendre(0.25)
	_bouton(JOY_BUTTON_A, false)
	await _attendre(0.1)
	_axe(JOY_AXIS_LEFT_Y, 0.3)
	_bouton(JOY_BUTTON_A, true)
	await _attendre(0.05)
	_bouton(JOY_BUTTON_A, false)
	_axe(JOY_AXIS_LEFT_Y, 0.0)
	await _attendre(0.1)
	_etat("bas à peine poussé + croix (rien)")
	await _attendre(1.2)
	_bouton(JOY_BUTTON_A, true)
	await _attendre(0.25)
	_bouton(JOY_BUTTON_A, false)
	await _attendre(0.1)
	_bouton(JOY_BUTTON_A, true)
	await _attendre(0.05)
	_axe(JOY_AXIS_LEFT_Y, 0.9)
	await _attendre(0.05)
	_bouton(JOY_BUTTON_A, false)
	_axe(JOY_AXIS_LEFT_Y, 0.0)
	await _attendre(0.05)
	_etat("croix puis bas 50 ms après (plongeante)")
	await _attendre(1.5)
	_bouton(JOY_BUTTON_A, true)
	await _attendre(0.25)
	_bouton(JOY_BUTTON_A, false)
	await _attendre(0.1)
	_axe(JOY_AXIS_LEFT_Y, 0.9)
	_bouton(JOY_BUTTON_X, true)
	await _attendre(0.05)
	_bouton(JOY_BUTTON_X, false)
	_axe(JOY_AXIS_LEFT_Y, 0.0)
	await _attendre(0.05)
	_etat("en l'air, bas + carré (plongeante)")
	await _attendre(1.5)
	_bouton(JOY_BUTTON_A, true)
	await _attendre(0.25)
	_bouton(JOY_BUTTON_A, false)
	await _attendre(0.1)
	_bouton(JOY_BUTTON_X, true)
	await _attendre(0.05)
	_bouton(JOY_BUTTON_X, false)
	await _attendre(0.05)
	_etat("en l'air, carré seul (estoc aérien)")
	# le côté du piqué en diagonale : devant lui, ou du côté où penche (un peu) le joystick
	for cote in [0.0, -0.22]:
		await _attendre(1.5)
		var h: Heros = salle.heros
		var sens0 := h.sens
		_bouton(JOY_BUTTON_A, true)
		await _attendre(0.25)
		_bouton(JOY_BUTTON_A, false)
		await _attendre(0.1)
		var x0 := h.position.x
		_axe(JOY_AXIS_LEFT_X, cote)
		_axe(JOY_AXIS_LEFT_Y, 0.9)
		_bouton(JOY_BUTTON_A, true)
		await _attendre(0.05)
		_bouton(JOY_BUTTON_A, false)
		_axe(JOY_AXIS_LEFT_Y, 0.0)
		await _attendre(0.5)
		_axe(JOY_AXIS_LEFT_X, 0.0)
		await _attendre(0.3)
		print("piqué, joystick x %+.2f (regardait %+d) : il pique vers %+d, avance de %+d px, finit à %d px du sol" % [
				cote, sens0, h.sepale.sens_plonge, roundi(h.position.x - x0), roundi(496.0 - h.position.y)])
	quit()
