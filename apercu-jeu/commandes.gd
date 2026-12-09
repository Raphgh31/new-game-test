class_name Commandes
## Les commandes du jeu (clavier et manette), communes à l'aperçu (apercu.gd) et à la région du Hameau des Ronces
## (monde/scripts/region.gd). Sorties d'apercu.gd le 9 décembre 2026, sans rien y changer, plus deux actions pour
## la région : « haut » (↑ : entrer par une ouverture, observer, ramasser) et « carte » (M, manette : triangle).


static func installer() -> void:
	var t := {
		"gauche": [KEY_LEFT, KEY_Q, KEY_A], "droite": [KEY_RIGHT, KEY_D], "bas": [KEY_DOWN, KEY_S],
		"courir": [KEY_SHIFT], "saut": [KEY_SPACE, KEY_Z, KEY_W, KEY_UP],
		"ralenti": [KEY_TAB], "quadrillage": [KEY_G], "retour": [KEY_R], "plein_ecran": [KEY_F11],
		"estoc": [KEY_J, KEY_X], "sepale": [KEY_K, KEY_C], "promontoire": [KEY_H], "lanceur": [KEY_L],
		"zones": [KEY_V], "ruee": [KEY_E],
		# la région (Hameau des Ronces) : ↑ entrer par une porte, observer, ramasser ; M la carte
		"haut": [KEY_UP, KEY_W], "carte": [KEY_M],
	}
	for i in 10:
		t["vitrine_%d" % i] = [KEY_1 + i if i < 9 else KEY_0]
	for action in t:
		if not InputMap.has_action(action):
			InputMap.add_action(action)
		for k in t[action]:
			var e := InputEventKey.new()
			e.physical_keycode = k
			InputMap.action_add_event(action, e)
	# Manette (7 décembre ; DualSense de PS5 ou toute manette reconnue par Godot : les boutons sont nommés par
	# leur place, A en bas, B à droite, X à gauche, Y en haut). Croix sauter, carré estoc, rond (ou L2) tenir le
	# Sépale (parade au sol, planage en l'air), joystick gauche ou croix directionnelle se déplacer, R2 ou R1
	# courir ; en l'air, bas + croix : attaque plongeante. Options : retour au départ ; Créer : ralenti.
	var manette := {"saut": [JOY_BUTTON_A], "estoc": [JOY_BUTTON_X], "sepale": [JOY_BUTTON_B],
			"gauche": [JOY_BUTTON_DPAD_LEFT], "droite": [JOY_BUTTON_DPAD_RIGHT], "bas": [JOY_BUTTON_DPAD_DOWN],
			"courir": [JOY_BUTTON_RIGHT_SHOULDER], "ruee": [JOY_BUTTON_LEFT_SHOULDER], "retour": [JOY_BUTTON_START], "ralenti": [JOY_BUTTON_BACK],
			"haut": [JOY_BUTTON_DPAD_UP], "carte": [JOY_BUTTON_Y]}
	for action in manette:
		for bouton in manette[action]:
			var b := InputEventJoypadButton.new()
			b.button_index = bouton
			InputMap.action_add_event(action, b)
	for axe in [[JOY_AXIS_LEFT_X, -1.0, "gauche"], [JOY_AXIS_LEFT_X, 1.0, "droite"], [JOY_AXIS_LEFT_Y, 1.0, "bas"],
			[JOY_AXIS_LEFT_Y, -1.0, "haut"],
			[JOY_AXIS_TRIGGER_RIGHT, 1.0, "courir"], [JOY_AXIS_TRIGGER_LEFT, 1.0, "sepale"]]:
		var m := InputEventJoypadMotion.new()
		m.axis = axe[0]
		m.axis_value = axe[1]
		InputMap.action_add_event(axe[2], m)
	# zones mortes : le joystick doit être franchement poussé (pas de marche « fantôme » ni de plongeante en
	# poussant en biais) ; les gâchettes au tiers de leur course
	InputMap.action_set_deadzone("gauche", 0.3)
	InputMap.action_set_deadzone("droite", 0.3)
	InputMap.action_set_deadzone("bas", 0.55)
	InputMap.action_set_deadzone("haut", 0.6)
	InputMap.action_set_deadzone("courir", 0.3)
	InputMap.action_set_deadzone("sepale", 0.3)
	# la barre lumineuse de la DualSense, couleur de la cape (si la manette en a une)
	for j in Input.get_connected_joypads():
		_manette_branchee(j, true)
	if not Input.joy_connection_changed.is_connected(_manette_branchee):
		Input.joy_connection_changed.connect(_manette_branchee)


static func _manette_branchee(j: int, branchee: bool) -> void:
	if branchee and Input.has_joy_light(j):
		Input.set_joy_light(j, Color8(150, 110, 70))
