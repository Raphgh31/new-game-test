class_name Sepale
extends Node
## Le Sépale mécanique : la MACHINE D'ÉTATS de l'arme (docs/sepale-mecanique.md, section 4).
## Elle lit ses deux commandes (« estoc », « sepale »), décide de l'état, et dit au corps (heros.gd)
## ce qui change dans sa physique : planage, garde, fente. Elle ne dessine rien : l'animateur la regarde.
## Les réglages sont dans reglages_sepale.tres.
##
## États : range · rangement (après un coup au sol, l'arme rangée ; on peut encore enchaîner) · estoc (coups 1, 2, 3, air, riposte, plongeant, plonge ; phases anticipation, coup, récupération)
## « plonge » : l'attaque plongeante ; en l'air, bas + saut (7 décembre ; avant : un estoc en redescente).
##         ouverture · garde · impact · parfaite · fermeture          (au sol)
##         deploiement · planage · fermeture_vol · atterrissage       (en l'air)
## Une transition non prévue est refusée ; une commande refusée reste 150 ms en tampon.

signal son(nom: String)                  ## repères pour les sons à venir : fermoir, verrou, impact, estoc…
signal arret_sur_image(duree: float)
signal effet(nom: String, ou: Vector2)   ## pour la salle : étincelle, éclats…

const ANIM_ESTOC := {"1": "estoc_1", "2": "estoc_2", "3": "balayage", "air": "estoc_air", "riposte": "riposte",
		"plongeant": "estoc_plongeant", "plonge": "plongee"}
## L'enchaînement au sol : jab, balayage, et l'on repart du jab (7 décembre, retour de Raph : la fente éclair du milieu
## est retirée ; elle reste dessinée et réglée, « "1": "2", "2": "3" » la remet).
## Après le balayage, pas d'enchaînement direct : il faut attendre un peu (attente_combo).
const SUITE := {"1": "3", "riposte": "3"}
const ANIM_ETAT := {"ouverture": "ouverture_parade", "garde": "garde", "impact": "impact_parade",
		"parfaite": "parade_parfaite", "fermeture": "fermeture_parade", "deploiement": "deploiement",
		"planage": "planage", "fermeture_vol": "fermeture_vol", "atterrissage": "atterrissage_plane", "rangement": "rangement"}
const DUREE_ATTERRISSAGE := 0.30

var R: ReglagesSepale
var corps: Heros
var etat := "range"
var t := 0.0                    # temps passé dans l'état
var depart_anim := 0            # image de départ de l'animation de l'état (déploiement depuis la garde)

# estoc
var coup := ""
var phase := 0                  # 0 anticipation, 1 coup porté (zone active), 2 récupération
var t_phase := 0.0
var a_touche := false
var tampon_estoc := 0.0
var tampon_bas := 0.0           # bas poussé il y a peu (un appui bref compte)
var tampon_saut := 0.0          # un saut demandé EN L'AIR il y a peu (plongeante : bas + saut, dans un sens ou l'autre)
var attente := 0.0              # > 0 : l'enchaînement vient de finir sur le balayage, pas de nouveau jab au sol
var sens_plonge := 1           # plongeante : le côté du piqué en diagonale (choisi à son départ)
var perche := 0.0               # plongeante : hauteur des pieds au-dessus du sol quand la pointe a touché
# parade
var t_appui := 9.0              # temps depuis l'appui de la touche (fenêtre de la parade parfaite)
var riposte := 0.0              # > 0 : riposte prête
# planage
var prise_faite := false        # la prise d'air ne sert qu'une fois par saut
var reouverture := 0.0
var incl := 0.0                 # inclinaison du corps (-1 … 1, dans le monde), ressort amorti
var v_incl := 0.0
var incl_s := 0.0               # inclinaison du Sépale : suit le corps, avec retard
var v_incl_s := 0.0
var sans_commande := 0.0
var courant := 0.0              # poussée d'une colonne d'air (donnée par la salle, px/s²)
var en_descente := false        # pose de longue descente (avec hystérésis : pas de clignotement)


func _ready() -> void:
	corps = get_parent()
	corps.sepale = self
	if R == null:
		R = load("res://reglages_sepale.tres")
	corps.a_atterri.connect(func(_vy: float) -> void: prise_faite = false)


## Appelé par le corps au début de chaque pas de physique, avant la gravité et les vitesses.
func avant_physique(delta: float) -> void:
	var sol := corps.is_on_floor()
	var tient := Input.is_action_pressed("sepale")
	t_appui = 0.0 if Input.is_action_just_pressed("sepale") else t_appui + delta
	if Input.is_action_just_pressed("estoc"):
		tampon_estoc = R.tampon
	else:
		tampon_estoc = maxf(0.0, tampon_estoc - delta)
	tampon_bas = R.tampon if Input.is_action_just_pressed("bas") else maxf(0.0, tampon_bas - delta)
	if Input.is_action_just_pressed("saut") and not sol:
		tampon_saut = R.tampon
	else:
		tampon_saut = maxf(0.0, tampon_saut - delta)
	riposte = maxf(0.0, riposte - delta)
	attente = maxf(0.0, attente - delta)
	reouverture = maxf(0.0, reouverture - delta)
	t += delta
	match etat:
		"range":
			if corps.etat == "ruee" or corps.accroupi:
				pass                            # pendant la ruée, ou accroupi, l'arme attend (l'estoc reste en tampon)
			elif plonge_demandee(sol):
				_estoc("plonge")                # en l'air, bas + saut : l'attaque plongeante
			elif tampon_estoc > 0.0 and not (sol and attente > 0.0 and riposte <= 0.0):
				# (juste après le balayage, au sol, on souffle : pas de nouveau jab avant la fin de l'attente)
				_estoc("riposte" if riposte > 0.0 and sol else ("1" if sol else "air"))
			elif tient and sol:
				_etat("ouverture")
				son.emit("fermoir")
			elif tient and not sol and reouverture <= 0.0:
				_etat("deploiement")
				son.emit("fermoir")
		"estoc":
			_avancer_estoc(delta, sol)
		"rangement":
			# le coup est fini, il range l'arme ; l'enchaînement reste possible (il repart de la garde)
			if tampon_estoc > 0.0 and coup in SUITE:
				_estoc(SUITE[coup])
			elif tampon_estoc > 0.0 and attente <= 0.0:
				_estoc("1")
			elif tient:
				_etat("ouverture")
				son.emit("fermoir")
			elif not sol or corps.direction != 0.0 or t >= R.temps_rangement:
				_etat("range")
		"ouverture":
			if not sol:
				_deployer_depuis_garde()
			elif t >= R.temps_ouverture:
				_etat("garde")
				son.emit("verrou")
		"garde":
			if not sol:
				_deployer_depuis_garde()
			elif tampon_estoc > 0.0 and riposte > 0.0:
				_estoc("riposte")
			elif not tient or tampon_estoc > 0.0:
				_etat("fermeture")          # un estoc demandé en garde attend la fermeture (tampon)
		"impact":
			if t >= R.blocage_impact:       # le prix du coup reçu : ni frapper ni refermer avant
				_etat("garde")
		"parfaite":
			if tampon_estoc > 0.0:
				_estoc("riposte")
			elif t >= R.duree_parfaite:
				_etat("garde")
		"fermeture":
			if t >= R.temps_fermeture:
				_etat("range")
		"deploiement":
			if sol:
				_etat("atterrissage")
			elif not tient and t > 0.08:
				_fermer_en_vol()
			elif t >= R.temps_deploiement:
				_etat("planage", depart_anim)
				if not prise_faite and corps.velocity.y > 0.0:
					corps.velocity.y = R.prise_d_air    # la chute devient portance, d'un coup
					prise_faite = true
					son.emit("prise_d_air")
		"planage":
			if sol:
				_etat("atterrissage")
			elif plonge_demandee(sol):
				_estoc("plonge")                # il referme le Sépale et pique
			elif tampon_estoc > 0.0:
				_estoc("plongeant")
			elif not tient:
				_fermer_en_vol()
		"fermeture_vol":
			if plonge_demandee(sol):
				_estoc("plonge")
			elif sol or t >= R.delai_fermeture:
				_etat("range")
		"atterrissage":
			if t >= DUREE_ATTERRISSAGE or (t > 0.12 and corps.direction != 0.0):
				_etat("range")
	_ressorts(delta)


## L'attaque plongeante est demandée : en l'air, bas tenu (joystick ou flèche) et saut appuyé.
## 7 décembre (retour de Raph : « ne marche plus ») : tolérante. Bas peut venir un peu avant ou un peu après le bouton
## (tampon de 0,15 s), et bas + estoc marche aussi (comme bas + saut).
func plonge_demandee(sol: bool) -> bool:
	return not sol and (Input.is_action_pressed("bas") or tampon_bas > 0.0) and (tampon_saut > 0.0 or tampon_estoc > 0.0)


## Vibration de la manette (toutes celles branchées) : faible et fort de 0 à 1, durée en secondes.
## La locomotion prend la main (ruée) : un rangement en cours se termine.
func liberer() -> void:
	if etat == "rangement":
		_etat("range")


func vibrer(faible: float, fort_: float, duree: float) -> void:
	for j in Input.get_connected_joypads():
		Input.start_joy_vibration(j, faible, fort_, duree)


func _etat(e: String, depart := 0) -> void:
	etat = e
	t = 0.0
	depart_anim = depart


func _deployer_depuis_garde() -> void:
	# il saute (ou tombe) en garde : l'arme est déjà ouverte, le déploiement reprend aux membranes tendues
	_etat("deploiement", 6)
	t = R.temps_deploiement * 0.6


func _fermer_en_vol() -> void:
	_etat("fermeture_vol")
	reouverture = R.delai_reouverture
	son.emit("fermoir")


# --- Estoc ---------------------------------------------------------------------------------------------
func durees(c: String) -> Array:
	match c:
		"2":
			return [R.anticipation_2, R.coup_2, R.recuperation_2, R.portee_2]
		"riposte":
			return [R.anticipation_riposte, R.coup_riposte, R.recuperation_riposte, R.portee_riposte]
		"3":
			return [R.anticipation_3, R.coup_3, R.recuperation_3, R.portee_3]
		"air":
			return [R.anticipation_air, R.coup_air, R.recuperation_air, R.portee_air]
		"plonge":
			return [R.anticipation_plonge, R.coup_plonge, R.recuperation_plonge, R.portee_plonge]
		"plongeant":
			return [R.anticipation_plongeant, R.coup_plongeant, R.recuperation_plongeant, R.portee_plongeant]
	return [R.anticipation_1, R.coup_1, R.recuperation_1, R.portee_1]


func _estoc(c: String) -> void:
	_etat("estoc")
	coup = c
	phase = 0
	t_phase = 0.0
	a_touche = false
	tampon_estoc = 0.0
	tampon_saut = 0.0
	tampon_bas = 0.0
	if c == "riposte":
		riposte = 0.0
	elif c == "plonge":
		sens_plonge = corps.sens
		corps.oublier_saut()                    # le saut qui a lancé la plongeante ne repart pas à l'atterrissage
		corps.velocity.y = -R.sursaut_plonge    # la chute s'arrête : un petit sursaut, puis tout flotte
	son.emit("estoc")


func _avancer_estoc(delta: float, sol: bool) -> void:
	if coup == "air" and phase == 0 and not sol and (Input.is_action_pressed("bas") or tampon_bas > 0.0):
		_estoc("plonge")                # l'estoc aérien vient de partir et bas arrive juste après : la plongeante
		return
	t_phase += delta
	var d := durees(coup)
	if phase == 0 and t_phase >= d[0]:
		phase = 1
		t_phase -= d[0]
		match coup:
			"2":
				corps.velocity.x = corps.sens * R.fente_2            # le pas en avant de la fente
			"3":
				corps.velocity.x = corps.sens * R.pas_3              # le balayage avance d'un demi-pas
			"plonge":
				# le piqué en diagonale raide : du côté où penche le joystick (même un peu), sinon devant lui
				var c := Input.get_action_raw_strength("droite") - Input.get_action_raw_strength("gauche")
				sens_plonge = int(signf(c)) if absf(c) > R.choix_cote_plonge else corps.sens
				corps.velocity.y = R.depart_plonge                   # le piqué part vite et accélère encore
				corps.velocity.x = sens_plonge * R.depart_plonge * R.pente_plonge
			"riposte":
				corps.velocity.x = corps.sens * 60.0
			"plongeant":
				corps.velocity.x = corps.sens * (absf(corps.velocity.x) + R.impulsion_plongeant)
				corps.velocity.y = maxf(corps.velocity.y, R.chute_plongeant)
	elif phase == 1 and coup == "plonge":
		# le piqué dure jusqu'à ce que la POINTE touche le sol (au plus 1,5 s) : elle ne le traverse jamais. On
		# regarde un pas plus loin que l'aiguille ; au contact, le corps s'arrête, perché sur l'arme plantée.
		var d_sol := sol_pointe(R.aiguille_plonge + maxf(corps.velocity.y, 0.0) * delta + 2.0)
		if sol or d_sol <= R.aiguille_plonge + maxf(corps.velocity.y, 0.0) * delta or t_phase >= 1.5:
			if not sol and d_sol > R.aiguille_plonge:
				corps.position.y += d_sol - R.aiguille_plonge     # la pointe pile sur le sol
			perche = 0.0 if sol else minf(d_sol, R.aiguille_plonge)
			corps.velocity = Vector2.ZERO
			phase = 2
			t_phase = 0.0
			son.emit("impact")
			effet.emit("onde", corps.position + Vector2(sens_plonge * R.pointe_plonge_x, perche))
			vibrer(0.6, 0.9, 0.18)
	elif phase == 1 and t_phase >= d[1]:
		phase = 2
		t_phase -= d[1]
	elif phase == 2:
		if coup == "3" and attente <= 0.0:
			attente = R.recuperation_3 + R.attente_combo          # le souffle après le troisième coup
		if tampon_estoc > 0.0 and coup in SUITE and sol:
			_estoc(SUITE[coup])                                      # l'enchaînement continue
		elif coup == "air" and plonge_demandee(sol):
			_estoc("plonge")
		elif tampon_estoc > 0.0 and coup == "air" and not sol:
			_estoc("air")
		elif corps.direction != 0.0 and t_phase > d[2] * 0.4:
			_etat("range")                                           # la fin s'annule si l'on bouge
		elif t_phase >= d[2]:
			# les coups au sol finissent en garde : il range ensuite l'arme (animation « rangement »), sauf
			# s'il enchaîne ; jamais de retour au repos entre deux coups
			_etat("rangement" if sol and coup in ["1", "2", "3", "riposte"] else "range")


## La zone qui touche (dans le monde), vide hors du coup porté.
func zone_active() -> Rect2:
	if etat == "estoc" and coup == "plonge" and phase == 2 and t_phase < R.impact_plonge:
		# l'impact : l'onde de choc au sol, de part et d'autre de la pointe plantée sous lui
		var xc := corps.position.x + sens_plonge * R.pointe_plonge_x
		return Rect2(xc - 22.0, corps.position.y + perche - 14.0, 44.0, 14.0)
	if etat != "estoc" or phase != 1:
		return Rect2()
	var portee: float = durees(coup)[3]
	var x0 := corps.position.x + corps.sens * 6.0
	match coup:
		"3":
			# le balayage : un arc large, de derrière lui à loin devant, haut de la tête aux genoux
			x0 = corps.position.x - corps.sens * 14.0
			var xb := corps.position.x + corps.sens * portee
			return Rect2(minf(x0, xb), corps.position.y - 34.0, absf(xb - x0), 28.0)
		"plonge":
			# l'aiguille sous les pieds pendant le piqué ; à l'impact, autour de la pointe plantée devant lui
			# l'aiguille en diagonale, des pieds à la pointe (devant lui)
			var xa := corps.position.x + sens_plonge * 2.0
			var xb := corps.position.x + sens_plonge * (R.pointe_plonge_x + 4.0)
			return Rect2(minf(xa, xb), corps.position.y - 4.0, absf(xb - xa), R.aiguille_plonge + 4.0)
	var haut := 20.0 if coup != "plongeant" else 12.0      # 28 et 20 avant le corps tassé (l'aiguille descend de 8 px)
	var x1 := x0 + corps.sens * portee
	# 10 px de haut : le jab engagé descend la pointe de 3 px (corps plié)
	return Rect2(minf(x0, x1), corps.position.y - haut - 4.0, absf(x1 - x0), 10.0 if coup != "plongeant" else 14.0)


## Le coup en cours est-il un coup fort (fente, riposte, plongeant) ? Plus d'arrêt sur image, plus de secousse.
func fort() -> bool:
	return coup in ["2", "3", "riposte", "plongeant", "plonge"]


## La salle signale que le coup porté a touché (une fois par coup).
func touche(lourd: bool) -> void:
	if a_touche:
		return
	a_touche = true
	arret_sur_image.emit(R.arret_sur_image_fort if fort() else R.arret_sur_image)
	son.emit("touche")
	vibrer(0.5, 0.5 if fort() else 0.0, 0.12 if fort() else 0.06)
	if lourd and corps.is_on_floor():
		corps.velocity.x = -corps.sens * 30.0


# --- Parade --------------------------------------------------------------------------------------------
## Un coup arrive, venu de source_x. Rend « parfaite », « paree » ou « » (le héros est touché).
func recevoir(source_x: float) -> String:
	var de_face := signf(source_x - corps.position.x) == corps.sens
	var parfaite := t_appui <= R.fenetre_parfaite
	match etat:
		"ouverture", "garde", "impact", "parfaite":
			if not de_face or (etat == "ouverture" and t < R.protege_des and not parfaite):
				return ""
			if parfaite and etat != "impact":
				_etat("parfaite")
				riposte = R.riposte_prete
				corps.velocity.x = -corps.sens * 20.0
				arret_sur_image.emit(R.arret_parfaite)
				son.emit("verrou")
				return "parfaite"
			_etat("impact")
			vibrer(0.3, 0.6, 0.1)
			corps.velocity.x = -corps.sens * R.recul_parade
			arret_sur_image.emit(R.arret_sur_image)
			son.emit("impact")
			return "paree"
		"deploiement", "planage":
			if parfaite:                       # ouvert au moment du coup : petit rebond, on continue de planer
				corps.velocity.y = R.rebond_parfaite_air
				arret_sur_image.emit(R.arret_parfaite)
				son.emit("verrou")
				return "parfaite"
	return ""


# --- Ce que le corps demande ----------------------------------------------------------------------------
func plane() -> bool:
	return etat == "planage" or (etat == "estoc" and coup == "plongeant" and phase == 0) or \
			(etat == "estoc" and coup == "plonge")


func saut_permis() -> bool:
	return etat in ["range", "rangement", "fermeture", "atterrissage", "ouverture", "garde"] or (etat == "estoc" and phase == 2)


func a_saute() -> void:
	if etat in ["estoc", "rangement", "fermeture", "atterrissage"]:
		_etat("range")


## Vitesse verticale sous le Sépale ouvert.
func vertical_plane(vy: float, delta: float) -> float:
	if etat == "estoc" and coup == "plonge":
		if phase == 1:
			return minf(vy + R.accel_plonge * delta, R.chute_plonge)    # le piqué accélère, droit vers le sol
		if phase == 2:
			# perché un instant sur l'arme plantée, puis il se laisse tomber sur ses pieds (la hampe rentre)
			return 0.0 if t_phase < R.plante_plonge else R.chute_plonge
		# en l'air, tout flotte : une gravité douce, et l'on s'arrête presque au sommet
		return minf(vy + R.gravite_plonge * delta, 40.0)
	if courant > 0.0:
		vy += (R.gravite_planage - courant) * delta
		return clampf(vy, -R.courant_vitesse_max, R.chute_max_planage)
	if vy < 0.0:
		return vy + corps.R.gravite_montee * delta    # monter sous le Sépale ne fait pas sauter plus haut
	if vy > R.chute_max_planage:
		return move_toward(vy, R.chute_max_planage, R.frein_ouverture * delta)   # sans prise d'air : on freine
	return minf(vy + R.gravite_planage * delta, R.chute_max_planage)


## (vitesse visée, accélération) horizontales, d'après celles que le corps aurait sans l'arme.
func horizontal(cible: float, a: float, sol: bool) -> Vector2:
	var d := corps.direction
	match etat:
		"planage":
			if d == 0.0:
				return Vector2(0.0, R.frein_planage)
			# la poussée suit l'inclinaison du Sépale, pas la commande : il faut le temps de le basculer
			var c := R.vitesse_planage * clampf(2.0 * incl_s, -1.0, 1.0)
			var acc := R.accel_planage
			if absf(corps.velocity.x) > R.vitesse_planage and signf(corps.velocity.x) == signf(c):
				acc = R.frein_elan                  # l'élan de la course se perd lentement
			return Vector2(c, acc)
		"ouverture", "garde", "fermeture":
			if sol:
				return Vector2(d * R.vitesse_garde, a)
		"impact", "parfaite":
			return Vector2(0.0, 500.0 if sol else a)
		"estoc":
			if coup == "plongeant" and phase >= 1:
				return Vector2(corps.velocity.x, 60.0)
			if coup == "plonge":
				if phase == 0:
					return Vector2(cible * 0.4, a)          # un peu de contrôle pendant le bond
				if phase == 1:
					return Vector2(sens_plonge * maxf(corps.velocity.y, 0.0) * R.pente_plonge, 100000.0)   # dans la pente
				if t_phase < R.plante_plonge + 0.12:
					return Vector2(0.0, 2000.0)              # le piqué tombe droit ; l'impact plante les pieds
			if sol:
				return Vector2(0.0, 400.0) if phase < 2 else Vector2(cible * 0.5, a)
		"atterrissage":
			return Vector2(cible * 0.6, a)
	return Vector2(cible, a)


# --- Inclinaisons (planage) -----------------------------------------------------------------------------
func _ressorts(delta: float) -> void:
	var d := corps.direction
	var vx := corps.velocity.x
	var cible := 0.0
	if etat in ["planage", "deploiement"]:
		if d != 0.0:
			# il se penche franchement pour prendre de la vitesse, moins une fois lancé
			cible = d * (1.0 if d * vx < 0.85 * R.vitesse_planage else 0.5)
		elif absf(vx) > 40.0:
			cible = -0.5 * signf(vx)            # sans commande, il se redresse et freine
	v_incl += (R.raideur_inclinaison * (cible - incl) - R.amorti_inclinaison * v_incl) * delta
	incl += v_incl * delta
	v_incl_s += (R.raideur_sepale * (incl - incl_s) - R.amorti_sepale * v_incl_s) * delta
	incl_s += v_incl_s * delta
	sans_commande = sans_commande + delta if etat == "planage" and d == 0.0 else 0.0
	if sans_commande >= R.attente_descente and absf(vx) < 30.0 and corps.velocity.y > 20.0 and courant == 0.0:
		en_descente = true
	elif sans_commande == 0.0 or absf(vx) > 45.0 or corps.velocity.y < -20.0 or courant > 0.0:
		en_descente = false


## Longue descente : sans commande depuis un moment, presque sans vitesse horizontale.
## Distance des pieds au sol juste dessous (au plus « jusqu'à » ; au-delà : jusqu'à + 1).
func sol_sous(jusqu_a: float) -> float:
	var c := corps.move_and_collide(Vector2(0.0, jusqu_a), true, 0.08, true)
	if c == null:
		return jusqu_a + 1.0
	return maxf(0.0, c.get_travel().y)


## Plongeante : distance des pieds au sol sous la POINTE (devant lui, le piqué est en diagonale), au plus
## « jusqu'à » ; au-delà : jusqu'à + 1. Un rayon vertical sous la pointe, le corps exclu.
func sol_pointe(jusqu_a: float) -> float:
	var x := corps.position.x + sens_plonge * R.pointe_plonge_x
	var q := PhysicsRayQueryParameters2D.create(Vector2(x, corps.position.y - 2.0), Vector2(x, corps.position.y + jusqu_a))
	q.exclude = [corps.get_rid()]
	var r := corps.get_world_2d().direct_space_state.intersect_ray(q)
	if r.is_empty():
		return jusqu_a + 1.0
	return maxf(0.0, r.position.y - corps.position.y)


func descente() -> bool:
	return en_descente


## Nom de l'animation de l'arme (« » : l'animateur de déplacement reprend la main).
func anim() -> String:
	if etat == "estoc":
		return ANIM_ESTOC[coup]
	return ANIM_ETAT.get(etat, "")


## Où en est l'animation : (phase, avancée 0…1) ; phase -1 : l'animateur la joue à sa propre horloge.
func progression() -> Vector2:
	match etat:
		"estoc":
			return Vector2(phase, clampf(t_phase / float(durees(coup)[phase]), 0.0, 0.999))
		"ouverture":
			return Vector2(0, clampf(t / R.temps_ouverture, 0.0, 0.999))
		"impact":
			return Vector2(0, clampf(t / R.blocage_impact, 0.0, 0.999))
		"parfaite":
			return Vector2(0, clampf(t / R.duree_parfaite, 0.0, 0.999))
		"fermeture":
			return Vector2(0, clampf(t / R.temps_fermeture, 0.0, 0.999))
		"fermeture_vol":
			return Vector2(0, clampf(t / R.delai_fermeture, 0.0, 0.999))
		"atterrissage":
			return Vector2(0, clampf(t / DUREE_ATTERRISSAGE, 0.0, 0.999))
		"rangement":
			return Vector2(0, clampf(t / R.temps_rangement, 0.0, 0.999))
	return Vector2(-1, 0)
