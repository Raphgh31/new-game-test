class_name Heros
extends CharacterBody2D
## Le héros : la PHYSIQUE seulement (vitesses, gravité, saut, collisions) et l'état de LOCOMOTION.
## Il ne sait rien de ses images : l'animateur (animateur_heros.gd) le regarde et choisit quoi montrer.
## Aucune animation ne bloque jamais une commande. Réglages : reglages_heros.tres (docs/locomotion.md).
##
## Deux couches d'états, chacune avec sa machine (docs/locomotion.md, « Architecture ») :
##   - la locomotion, ici : sol · air · mur (glissade) · ruee (dash) ;
##   - l'arme, dans sepale.gd : range · estoc · garde · planage… Elle prime : tant qu'elle n'est pas rangée
##     (`_libre()`), ni glissade murale, ni saut mural, ni ruée, ni chute rapide ne commencent.
##
## Historique : 3 décembre, plus vif et plus aérien ; 7 décembre, déplacements ×1,15 et saut de 93 px ;
## 7 décembre (locomotion) : coyote, tampon de saut, suspension au sommet, chute rapide, élan gardé en l'air,
## correction des coins, réception lourde, glissade et saut muraux, ruée.

signal a_saute
signal a_atterri(vitesse_chute: float)
## Pour la salle (effets, secousses) et l'animateur : saut, saut_mural, reception, reception_lourde, ruee,
## derapage, mur (contact). « force » va de 0 à 1.
signal evenement(nom: String, ou: Vector2, force: float)

## Vitesses liées à la cadence des images dessinées (une image tous les N pixels) : constantes, pas réglages.
## 7 décembre (Raph : « accélère un peu tous les mouvements », sans toucher aux animations ni à leur cadence) :
## ×1,15 ; les animations gardent leur cadence (images/s) : voir RYTHME_DESSIN.
const VIF := 1.15
const MARCHE := 125.0 * VIF    # 144 px/s (125 jusqu'au 6 décembre)
const COURSE := 215.0 * VIF    # 247 px/s (215)
## Vitesses pour lesquelles marche et course ont été dessinées (une image tous les 10,5 et 15 px) : l'animateur
## étire ces pas d'autant, pour que la cadence des images ne change pas (les pieds glissent un peu plus).
const RYTHME_DESSIN := VIF

var R: ReglagesHeros
var direction := 0.0        # commande gauche/droite (-1, 0, 1)
var bas := false            # bas tenu (chute rapide ; plongeante avec saut ou estoc, dans sepale.gd)
var sens := 1               # côté où il regarde (tenu à jour par l'animateur ; l'arme frappe et pare de ce côté)
## L'arme (sepale.gd), branchée par la salle. Sans elle (null), le héros se déplace seul.
var sepale: Node = null
var court := false
var temps_en_l_air := 0.0
var etat := "sol"           # sol · air · mur · ruee
var t_etat := 0.0
var mur := 0                # en glissade : côté du mur (-1 à gauche, 1 à droite)
var saut_mural := false     # en l'air après un saut mural (l'animateur s'oriente sur la vitesse)
var blocage := 0.0          # > 0 : juste après un saut mural, la commande vers le mur est presque sans effet
var recuperation := 0.0     # > 0 : juste après une réception lourde, il repart moins vite
var sens_ruee := 1
var fatigue := 0.0          # glissade murale : 0 au début, 1 quand les mains cèdent (l'animateur la lit)
var _en_l_air := false
var _tampon_saut := 0.0
var _coyote := 0.0
var _saute := false         # en l'air après un saut (sommet suspendu si le bouton reste tenu)
var _coupe := false         # ce saut a déjà été coupé (une seule fois)
var _dernier_mur := 0
var _grace_mur := 0.0
var _decroche := 0.0
var _tampon_ruee := 0.0
var _recharge := 0.0
var _ruees := 1
var _sauts_muraux := 1      # rendus au sol
var _endurance := 0.0       # s de glissade depuis le dernier passage au sol
var _epuise := false        # il a lâché le mur, à bout : plus de glissade avant le sol
var accroupi := false       # bas tenu au sol : boîte basse, il avance à vitesse_accroupi (l'animateur le lit)
var _forme: CollisionShape2D
var _rect: RectangleShape2D
const H_DEBOUT := 37.0
const H_CAPUCHE_ACCROUPI := 40.0   # haut de la capuche dessinée, accroupi (pointe levée) : 39 px, plus 1


func _ready() -> void:
	if R == null:
		R = load("res://reglages_heros.tres")
	_ruees = R.ruees_en_l_air
	_sauts_muraux = R.sauts_muraux
	floor_snap_length = maxf(1.0, float(R.marche) + 1.0)   # descendre une marche sans décoller
	_forme = CollisionShape2D.new()
	_rect = RectangleShape2D.new()
	# 18×45 jusqu'au 6 décembre ; le corps tassé (55 px au lieu de 63, art/personnages/outils/corps.py) : le col
	# descend de 8 px, la boîte aussi (la tête, inchangée, dépasse toujours au-dessus)
	_forme.shape = _rect
	_hauteur(H_DEBOUT)
	add_child(_forme)


func _physics_process(delta: float) -> void:
	# tout ou rien : le joystick (au-delà de sa zone morte) donne la même vitesse que les touches
	direction = signf(Input.get_axis("gauche", "droite"))
	court = Input.is_action_pressed("courir")
	bas = Input.is_action_pressed("bas")
	_tampon_saut = R.tampon_saut if Input.is_action_just_pressed("saut") else maxf(0.0, _tampon_saut - delta)
	_tampon_ruee = R.tampon_ruee if InputMap.has_action("ruee") and Input.is_action_just_pressed("ruee") \
			else maxf(0.0, _tampon_ruee - delta)
	if sepale != null:
		sepale.avant_physique(delta)
	var sol := is_on_floor()
	t_etat += delta
	_recharge = maxf(0.0, _recharge - delta)
	blocage = maxf(0.0, blocage - delta)
	recuperation = maxf(0.0, recuperation - delta)
	_grace_mur = maxf(0.0, _grace_mur - delta)
	if sol:
		_coyote = R.coyote
		_ruees = R.ruees_en_l_air
		_sauts_muraux = R.sauts_muraux
		_endurance = 0.0
		_epuise = false
	else:
		_coyote = maxf(0.0, _coyote - delta)

	_maj_accroupi(sol)
	if etat == "ruee":
		_pas_ruee(sol)
	elif _tampon_ruee > 0.0 and R.ruee and _recharge <= 0.0 and (sol or _ruees > 0) and _libre() and not accroupi:
		_lancer_ruee(sol)
	else:
		_pas_normal(delta, sol)
	_bouger(delta)


# --- Accroupi (8 décembre) ---------------------------------------------------------------------------------
## Bas tenu au sol, l'arme rangée : il s'accroupit (boîte de hauteur_accroupi, la base aux pieds). Il se relève
## dès que bas est lâché ou qu'il quitte le sol, mais seulement si la boîte debout tient : sous un plafond trop
## bas, il reste accroupi.
func _maj_accroupi(sol: bool) -> void:
	var veut := R.accroupi and bas and sol and etat == "sol" and _libre()
	if veut and not accroupi:
		accroupi = true
		_hauteur(R.hauteur_accroupi)
	elif accroupi and not veut and _peut_se_lever():
		accroupi = false
		_hauteur(H_DEBOUT)


func _hauteur(h: float) -> void:
	_rect.size = Vector2(18, h)
	_forme.position = Vector2(0, -h / 2.0)


## La boîte debout tiendrait-elle ici ? (la boîte basse, montée de la différence, ne touche rien)
func _peut_se_lever() -> bool:
	if not accroupi:
		return true
	return not test_move(global_transform, Vector2(0, -(H_DEBOUT - R.hauteur_accroupi)))


## Accroupi, un plafond passe-t-il sous la pointe de sa capuche ? (l'animateur la plie contre lui)
func plafond_bas() -> bool:
	return accroupi and test_move(global_transform, Vector2(0, -(H_CAPUCHE_ACCROUPI - R.hauteur_accroupi)))


## L'arme est rangée : la locomotion a la main (glissade, saut mural, ruée, chute rapide).
func _libre() -> bool:
	return sepale == null or sepale.etat in ["range", "rangement"]


func _pas_normal(delta: float, sol: bool) -> void:
	if not sol:
		if sepale != null and sepale.plane():
			velocity.y = sepale.vertical_plane(velocity.y, delta)
		elif etat == "mur" and velocity.y > 0.0:
			# la glissade : la chute est freinée jusqu'à la vitesse de glissade, puis la tient ; à la fin de
			# l'endurance, les mains cèdent : elle accélère jusqu'à glisse_fin, puis il lâche (_maj_mur)
			var g_mur := lerpf(R.glisse_mur, R.glisse_fin, _cede())
			if velocity.y > g_mur:
				velocity.y = move_toward(velocity.y, g_mur, R.frein_mur * delta)
			else:
				velocity.y = minf(velocity.y + R.gravite_descente * delta, g_mur)
		else:
			var g := R.gravite_montee if velocity.y < 0.0 else R.gravite_descente
			var plafond := R.chute_max
			if _saute and velocity.y >= 0.0 and velocity.y < R.seuil_suspension and Input.is_action_pressed("saut"):
				g *= R.gravite_suspension          # le sommet s'attarde (en début de descente : même hauteur)
			elif bas and velocity.y > 0.0 and _libre():
				g *= R.gravite_rapide              # chute rapide : bas tenu en descente
				plafond = R.chute_rapide
			if velocity.y <= plafond:
				velocity.y = minf(velocity.y + g * delta, plafond)
			else:
				velocity.y = move_toward(velocity.y, plafond, 1500.0 * delta)   # bas relâché : on revient au plafond
		if velocity.y < 0.0 and Input.is_action_just_released("saut") and not _coupe:
			velocity.y *= R.coupe_saut
			_coupe = true

	var cible := direction * (COURSE if court else MARCHE)
	if accroupi:
		cible = direction * R.vitesse_accroupi    # ni course ni ruée accroupi
	var a: float
	if sol:
		a = R.frein if direction == 0.0 else (R.demi_tour if velocity.x * direction < 0.0 else R.accel)
		if recuperation > 0.0:
			cible *= R.vitesse_recuperation
	else:
		a = R.accel_air if direction != 0.0 else R.frein_air
		if direction != 0.0 and velocity.x * direction > absf(cible):
			a = R.frein_elan_air                   # l'élan au-delà de la vitesse visée se garde (course, ruée, mur)
		if blocage > 0.0:
			a = R.accel_blocage
	if sepale != null:
		var h: Vector2 = sepale.horizontal(cible, a, sol)
		cible = h.x
		a = h.y
	velocity.x = move_toward(velocity.x, cible, a * delta)
	if etat == "mur":
		velocity.x = mur * 30.0                    # il reste plaqué au mur (le mur l'arrête)

	if _tampon_saut > 0.0 and (sepale == null or sepale.saut_permis()) and not (accroupi and not _peut_se_lever()):
		# (sous un plafond trop bas, il ne saute pas : le saut reste en tampon le temps d'en sortir)
		if sol or _coyote > 0.0:
			_sauter()
		elif R.glissade_murale and (etat == "mur" or _grace_mur > 0.0) and _sauts_muraux > 0 and _libre():
			_sauter_du_mur()


func _sauter() -> void:
	velocity.y = R.impulsion
	_coupe = not Input.is_action_pressed("saut")
	if _coupe:
		velocity.y *= R.coupe_saut                 # demandé en avance et déjà relâché : le saut court
	_tampon_saut = 0.0
	_coyote = 0.0
	_saute = true
	saut_mural = false
	etat = "air"
	if sepale != null:
		sepale.a_saute()
	a_saute.emit()
	evenement.emit("saut", position, clampf(absf(velocity.x) / COURSE, 0.0, 1.0))


func _sauter_du_mur() -> void:
	var c := mur if etat == "mur" else _dernier_mur
	velocity = Vector2(-c * R.saut_mural_x, R.saut_mural_y)
	_coupe = false
	_tampon_saut = 0.0
	_coyote = 0.0
	_grace_mur = 0.0
	_saute = true
	saut_mural = true
	_sauts_muraux -= 1                             # un seul saut mural avant de retoucher le sol
	blocage = R.blocage_mural
	_ruees = R.ruees_en_l_air
	sens = -c
	etat = "air"
	mur = 0
	if sepale != null:
		sepale.a_saute()
	a_saute.emit()
	evenement.emit("saut_mural", position + Vector2(c * 9.0, -12.0), 1.0)


## Oublie un saut demandé (la plongeante l'a pris : il ne doit pas repartir à l'atterrissage).
func oublier_saut() -> void:
	_tampon_saut = 0.0
	_coupe = false                                 # son sursaut se coupe au relâchement, comme avant


# --- Ruée ------------------------------------------------------------------------------------------------
func _lancer_ruee(sol: bool) -> void:
	sens_ruee = int(direction) if direction != 0.0 else sens
	if etat == "mur":
		sens_ruee = -mur                           # depuis le mur : à l'opposé
	etat = "ruee"
	t_etat = 0.0
	mur = 0
	_tampon_ruee = 0.0
	_recharge = R.recharge_ruee + R.duree_ruee
	if not sol:
		_ruees -= 1
	velocity = Vector2(sens_ruee * R.vitesse_ruee, 0.0)
	sens = sens_ruee
	saut_mural = false
	blocage = 0.0
	if sepale != null:
		sepale.liberer()
	evenement.emit("ruee", position, 1.0)


func _pas_ruee(sol: bool) -> void:
	# sauter pendant une ruée au sol : le saut part et garde l'élan
	if _tampon_saut > 0.0 and (sol or _coyote > 0.0) and (sepale == null or sepale.saut_permis()):
		etat = "air"
		_sauter()
		return
	var reste := R.duree_ruee - t_etat
	var sortie := COURSE * R.sortie_ruee if direction == sens_ruee else MARCHE
	velocity.y = 0.0                               # gravité coupée : une ligne droite, lisible
	if reste < R.fin_ruee:
		var k := clampf(reste / maxf(R.fin_ruee, 0.001), 0.0, 1.0)
		velocity.x = sens_ruee * lerpf(sortie, R.vitesse_ruee, k)
	else:
		velocity.x = sens_ruee * R.vitesse_ruee
	if reste <= 0.0 or (t_etat > 0.02 and is_on_wall()):
		velocity.x = sens_ruee * minf(absf(velocity.x), sortie)
		etat = "sol" if sol else "air"
		t_etat = 0.0


# --- Déplacement, murs, coins ----------------------------------------------------------------------------
func _bouger(delta: float) -> void:
	_corriger_coins(delta)
	var vy_avant := velocity.y
	move_and_slide()
	var sol := is_on_floor()
	if etat != "ruee":
		_maj_mur(sol, delta)
		if etat != "mur":
			etat = "sol" if sol else "air"
	temps_en_l_air = 0.0 if sol else temps_en_l_air + delta
	if _en_l_air and sol:
		_atterrir(vy_avant)
	_en_l_air = not sol


func _atterrir(vy: float) -> void:
	_saute = false
	saut_mural = false
	blocage = 0.0
	if vy > R.seuil_lourde:
		var k := clampf((vy - R.seuil_lourde) / maxf(1.0, R.chute_rapide - R.seuil_lourde), 0.0, 1.0)
		recuperation = R.recuperation_lourde * (0.4 + 0.6 * k)
		evenement.emit("reception_lourde", position, k)
	else:
		evenement.emit("reception", position, clampf(vy / R.seuil_lourde, 0.0, 1.0))
	a_atterri.emit(vy)


func _maj_mur(sol: bool, delta: float) -> void:
	if etat == "mur":
		if sol or not _libre() or not _mur_a(mur):
			_quitter_mur()
			return
		_endurance += delta
		fatigue = _cede()
		if _endurance >= R.endurance_mur:
			# à bout : il lâche et tombe, sans saut mural possible ni nouvelle glissade avant le sol
			var m := mur
			_quitter_mur()
			_grace_mur = 0.0
			_epuise = true
			velocity.x = -m * 40.0
			evenement.emit("lache", position + Vector2(m * 9.0, -20.0), 1.0)
			return
		_decroche = _decroche + delta if direction == -mur else 0.0
		if _decroche >= R.decroche_mur:
			_quitter_mur()
			velocity.x = -mur * 40.0 if mur != 0 else 0.0
		return
	# après le saut mural (un seul) ou à bout de forces, pas de nouvelle glissade avant le sol
	if sol or not R.glissade_murale or not _libre() or direction == 0.0 or velocity.y < -40.0 \
			or _epuise or _sauts_muraux <= 0:
		return
	var c := int(direction)
	if _mur_a(c):
		etat = "mur"
		mur = c
		t_etat = 0.0
		_decroche = 0.0
		_ruees = R.ruees_en_l_air
		sens = -c
		evenement.emit("mur", position + Vector2(c * 9.0, -20.0), clampf(velocity.y / R.chute_max, 0.0, 1.0))


## 0 pendant la glissade, puis de 0 à 1 pendant la fin (fin_glissade) : les mains cèdent.
func _cede() -> float:
	if R.fin_glissade <= 0.0:
		return 0.0
	return clampf((_endurance - (R.endurance_mur - R.fin_glissade)) / R.fin_glissade, 0.0, 1.0)


func _quitter_mur() -> void:
	fatigue = 0.0
	_dernier_mur = mur
	_grace_mur = R.grace_mur
	etat = "air"
	mur = 0


## Un mur assez haut touche-t-il le côté c ? Deux rayons, sous les épaules et près des genoux : un rebord de
## 16 px ne suffit pas (on ne glisse pas contre le flanc d'une marche).
func _mur_a(c: int) -> bool:
	if c == 0 or test_move(global_transform, Vector2(c * 1.0, 0.0)) == false:
		return false
	var espace := get_world_2d().direct_space_state
	for h in [32.0, 32.0 - R.hauteur_mur]:
		var de := global_position + Vector2(0.0, -h)
		var q := PhysicsRayQueryParameters2D.create(de, de + Vector2(c * 12.0, 0.0))
		q.exclude = [get_rid()]
		if espace.intersect_ray(q).is_empty():
			return false
	return true


## Marches (10 décembre, lieu de départ) : au sol, une marche de `marche` px au plus se monte en marchant (on
## soulève le corps juste ce qu'il faut, si la place est libre) ; elle se descend sans décoller grâce à l'aimant
## au sol (floor_snap_length, réglé à la même hauteur dans _ready).
func _monter_marche(delta: float) -> void:
	var m := velocity.x * delta
	if R.marche <= 0 or m == 0.0:
		return
	var t := global_transform
	if not test_move(t, Vector2(m, 0.0)):
		return
	for d in range(1, R.marche + 1):
		var dy := Vector2(0.0, -d)
		if not test_move(t, dy) and not test_move(t.translated(dy), Vector2(m, 0.0)):
			position.y -= d
			return


## Correction des coins (limitée, sans jamais traverser) :
## - en montée, la tête accroche le coin d'un plafond : on glisse de 1 à correction_coin px de côté si cela libère ;
## - en l'air, en descente, le pied bute contre le coin d'un rebord : on monte de 1 à correction_rebord px.
func _corriger_coins(delta: float) -> void:
	if is_on_floor():
		_monter_marche(delta)
		return
	var m := velocity * delta
	var t := global_transform
	if velocity.y < 0.0 and R.correction_coin > 0 and test_move(t, Vector2(0.0, m.y)):
		var cotes := [1, -1] if velocity.x >= 0.0 else [-1, 1]
		for d in range(1, R.correction_coin + 1):
			for s in cotes:
				var dx := Vector2(s * d, 0.0)
				if not test_move(t, dx) and not test_move(t.translated(dx), Vector2(0.0, m.y)):
					position.x += s * d
					return
	elif velocity.y >= 0.0 and m.x != 0.0 and R.correction_rebord > 0 and test_move(t, Vector2(m.x, 0.0)):
		for d in range(1, R.correction_rebord + 1):
			var dy := Vector2(0.0, -d)
			if not test_move(t, dy) and not test_move(t.translated(dy), Vector2(m.x, 0.0)):
				position.y -= d
				return
