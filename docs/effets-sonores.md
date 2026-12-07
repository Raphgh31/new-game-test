# Effets sonores (sélection Splice)

Sélection faite le 7 décembre 2026 dans la bibliothèque Splice, puis complétée le même jour par une deuxième passe (foules et bafouillage du peuple, portes petites et grandes, grilles, nouvelles matières de sol, nage, acide, lave, chaînes, vapeur, cristaux, coffres, araignées, boss…), à partir du jeu tel qu'il est sur `main` (locomotion, Sépale mécanique, univers) et de ce qu'il aura sans doute plus tard (créatures, eau, boss, décors). **703 sons**, choisis sur leur description seulement : ils n'ont pas encore été écoutés.

## Sélection resserrée : les 200 premiers (★)
L'abonnement Splice à 4 € le premier mois ne permet que **200 téléchargements par mois**. Les sons marqués **★** forment ce premier lot : de quoi couvrir tous les signaux déjà présents dans le code (héros, Sépale) et donner au moins un son à chaque famille utile tôt (interface, objets, lumière, créatures, ambiances, eau, peuple, portes, boss).

Règles du tri :
- **Enregistrements longs « à découper » favorisés** : un crédit pour plusieurs sons (pas, foules, forêts, grottes).
- **Sons répétés souvent** (pas, estoc, touches) : 3 à 5 variantes ; **sons rares** (mort, coffre, capacité) : 1 ou 2.
- **Laissés au deuxième lot** : les matières de sol secondaires (sable), les décors encore lointains (chaînes, cristaux, wagonnets, lave, spores, rebonds, cloches, cailloux), les doublons de variantes.
- **Première écoute de Raph (7 décembre)** : 10 sons retirés du lot (n° 40, 46, 59, 60, 80, 244, 245, 252, 411, 567), remplacés quand la fonction restait à couvrir ; 8 variantes en surnombre libérées (n° 7, 15, 23, 33, 54, 156, 180, 205) ; 12 nouveaux sons cherchés pour des besoins qui manquaient (clics de menu en bois, ouverture de carte, pointes, plateforme qui s'effondre, bouton à presser, clochette d'échoppe, point de repos, amélioration du Sépale) et 3 sons déjà listés promus (cristal, chaînes, champignon rebondissant).
- Les sons non marqués restent dans la liste : deuxième mois Splice, ou remplacement par des sons gratuits (paquets Sonniss) si on y a accès.

## Avant de télécharger
- **Rien n'est téléchargé.** Chaque téléchargement consomme des crédits Splice ; on attend que Raph ait activé l'essai gratuit.
- Une fois acquis, un son Splice peut servir dans le jeu (licence Splice).
- Ordre de téléchargement si les crédits ne suffisent pas : **priorité 1** (ce qui sert dès maintenant dans l'aperçu jouable), puis **2** (monde et créatures), puis **3** (contenu plus lointain).
- Ranger les fichiers dans `audio/sfx/<famille>/<sous-famille>/`, nom Splice d'origine conservé.
- Écouter ensuite chaque famille et ne garder que le meilleur ; les variantes en surnombre sont voulues (« trop plutôt que pas assez »).

## Contraintes d'univers suivies
- **Le peuple n'a pas de bouche** : pas de voix humaine ; brouhahas de foule retenus pour les lieux habités, et dialogues en **bafouillage** (syllabes tirées de cris de créatures, de notes de kalimba et de bips, sans voix humaine). Le héros se signale par le souffle, l'étoffe et le corps, pas par des cris.
- Surface végétale et déserte : vent, feuillage, insectes, oiseaux rares. Sous terre : pierre, eau qui goutte, mécanismes, résonance.
- L'ombrelle du père et le Sépale : sons d'étoffe tendue, de baleines, de ressorts et de cliquets, pas de métal d'épée.
- La lumière brûle le virus : grésillements et sifflements plutôt que « magie » brillante.
- Pas de musique déguisée (chœurs, boîtes à musique, montées de synthé).

## Branchement prévu
Le jeu n'a pas encore de système de son. Les signaux existent déjà : `heros.gd` émet `evenement(nom, ou, force)` (« saut », « reception », « reception_lourde », « mur », « saut_mural », « ruee ») et `sepale.gd` émet `son(nom)` (« fermoir », « verrou », « prise_d_air », « estoc », « impact », « touche »). Les pas se déclencheront sur les images de l'animation de marche et de course, en tirant au hasard parmi les variantes de la matière du sol.

Légende : *à découper* = enregistrement long dont on tirera plusieurs sons ; *boucle* = à jouer en continu.

## Sommaire

| Famille | Priorité | Sons | ★ |
|---|---|---|---|
| Héros (locomotion, vie) | 1 | 107 | 38 |
| Sépale mécanique (arme, ombrelle) | 1 | 65 | 30 |
| Créatures et animaux | 2 | 122 | 27 |
| Boss | 3 | 22 | 6 |
| Ambiances (boucles) | 2 | 52 | 14 |
| Eau | 2 | 30 | 12 |
| Décor et mécanismes | 2 | 183 | 29 |
| Interface | 1 | 29 | 14 |
| Objets | 1 | 18 | 9 |
| Lumière et virus | 1 | 18 | 10 |
| Capacités futures | 3 | 6 | 1 |
| Transitions de zone | 3 | 4 | 1 |
| Peuple (foules, bafouillage, métiers) | 2 | 47 | 9 |

## Héros (locomotion, vie) — priorité 1

### pas pierre

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_Fantasy_Game_Footstep_Stone_Light_A` | `4e209599-b589-4784-af25-92f5f40dce34` |
|  | `ESM_Fantasy_Game_Footstep_Stone_Light_B` | `0d8eb541-1579-4a85-bcfa-e37326179405` |
| ★ | `ESM_Fantasy_Game_Footstep_Stone_Light_C` | `87733346-d5ae-41a8-bbb4-228858be0a1a` |
|  | `ESM_Fantasy_Game_Footstep_Stone_Light_D` | `19c025d6-c5f6-44f2-aa25-6a88dd116527` |
| ★ | `ESM_Fantasy_Game_Footstep_Stone_Light_E` | `e7d019fc-c00a-47ba-aae8-42ed2f07e2c5` |
|  | `ESM_Fantasy_Game_Footstep_Stone_Light_F` | `4a6d3fb2-0229-498e-a8a2-89fcbcde354c` |
|  | `ESM_Fantasy_Game_Footstep_Stone_Light_G` | `47a8c18b-82fd-497c-92dc-d3df52db7b59` |
|  | `ESM_Fantasy_Game_Footstep_Stone_Light_H` | `c747d9ad-3e5b-4a06-a0aa-406c34ee4e1f` |
|  | `ESM_Fantasy_Game_Footstep_Stone_Light_I` | `7d6aeda1-70c8-44c5-a87a-d4dd914f54fd` |
|  | `ESM_Fantasy_Game_Footstep_Stone_Light_J` | `02bbefb8-b812-4ecd-84dd-d9d4ee3ea535` |

### pas herbe

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `FF_SFXT_foley_footsteps_grass_leaves` — 18 s, à découper | `05d9edfc-8d56-4af1-bc66-4e49a6a49c6c` |
| ★ | `BRS_Footsteps_Walk_Grass_Leaves_Wet` — 36 s, à découper | `d157f38c-103a-4eb3-af46-a3f52e9a8cce` |

### pas terre

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_SG_fx_footsteps_dirt_boot_gravel_01` | `eddd289f-ebc2-45b2-929d-b1f04bd552c3` |
|  | `ESM_SG_fx_footsteps_dirt_boot_gravel_02` | `b000f20e-1a23-4ee6-854f-afd198affb58` |
|  | `ESM_SG_fx_footsteps_dirt_boot_gravel_03` | `adeec7d9-778f-425b-887c-42b5f8715358` |
|  | `ESM_SG_fx_footsteps_dirt_boot_gravel_04` | `06c781b8-782a-4b5d-bcc3-775c5a04a221` |
|  | `ESM_SG_fx_footsteps_dirt_boot_gravel_05` | `b2606c95-08c9-417a-bd02-31922fcdb2f2` |
| ★ | `ESM_SG_fx_footsteps_dirt_run_boot_gravel_01` | `a0f003df-f893-4cc5-a5fa-ae78406f4609` |
|  | `ESM_SG_fx_footsteps_dirt_run_boot_gravel_04` | `5bf0db32-b5d2-4d2e-baa6-abb780f0dbf2` |

### pas eau

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_DGF_..._puddle_walk_light_impact_splash_small_07` | `6b66591d-be11-4a66-9021-163080cb75a9` |
|  | `ESM_DGF_..._puddle_walk_light_impact_splash_small_08` | `ea8a514f-7c00-4f0c-aeb6-a0ca6fe67112` |
|  | `ESM_DGF_..._puddle_walk_light_impact_splash_small_09` | `e6856fb2-c346-4fa5-948b-abff6b8e1cfd` |
|  | `ESM_DGF_..._puddle_run_light_impact_splash_small_08` | `2944e291-2b04-4efb-84dc-55c49dee61d0` |
|  | `ESM_DGF_..._puddle_run_light_impact_splash_small_13` | `c78b2504-eb4b-4f2d-948a-4e4668de6451` |
| ★ | `ESM_DGF_..._shallow_walk_puddle_splash_surface_wet_01` | `a3ee8a8b-9780-4501-8685-9a2ac68118f8` |
|  | `ESM_DGF_..._shallow_walk_puddle_splash_surface_wet_09` | `dae1957b-74cb-4505-b5d9-30fe290600a2` |

### pas bois

| | Son | Identifiant Splice |
|---|---|---|
|  | `FootstepsWood_BW.8245` | `090649a4-258b-4089-bcc6-1d562299a873` |
|  | `FootstepsBoardwalk_BW.7344` | `b5241396-fa98-4275-9f37-7361496870f7` |
| ★ | `FootstepsBridge_BW.8284` — pont, 5,6 s | `ad94a282-efae-408a-92f3-b50537e551f7` |
| ★ | `FootstepsWood_BW.8374` — 4,7 s, à découper | `edccac51-073e-4472-85d1-d9adb2666992` |

### cape

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_MU_FX_foley_cloth_whoosh_organic_basic_small_quick_swoosh_13` | `8f888f87-188c-4069-9306-4838850aecb4` |
|  | `ESM_SG_fx_foley_cloth_flap_thump_slide_swing_air_fast_02` | `27d5ddf6-b12d-4dd0-8b9b-7216562de6a9` |
|  | `ESM_MU_FX_foley_cloth_whoosh_dash_medium_movement_rustling_jump_01` | `31b86748-f1a8-49e3-981d-913ac91c888f` |
|  | `ESM_MU_FX_foley_cloth_whoosh_dash_medium_movement_rustling_jump_07` | `67b43f69-54bf-47fd-8edf-2082b7a5b59c` |
|  | `ESM_CH_fx_hit_cloth_leather_canvas_tail_rustle_02` | `5cdcd636-8030-441b-bb43-5bdf8a295c61` |
| ★ | `ESM_EM2_FX_whoosh_airy_martial_art_cloth_flap_neutral_05` — cape qui claque | `c73d2012-ff46-41a0-b61f-7e01d8bce40f` |
|  | `ESM_MU_FX_foley_cloth_whoosh_sails_heavy_bassy_wind_blowing_multiple_fabrics_06` — cape dans la bourrasque | `c431f3bd-dafa-4a95-ba65-cadf29cacc53` |
|  | `ESM_EMDP1_fx_foley_loop_rustle_whoosh_flying_01` — chute longue, boucle | `3ef36c0b-2b5c-4faa-ac43-8a860589f34d` |

### ruee — `evenement("ruee")`

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_MVG_fx_movement_one_shot_quick_dash_cloak_armed_whoosh_hard_quick` | `01307091-c57e-4158-bbd0-7725ee8067cf` |
|  | `ESM_MU_FX_foley_cloth_whoosh_dash_long_movement_rustling_flapping_05` | `8f00c17d-2aa4-4c28-a916-e2b7c7e24751` |
| ★ | `ESM_MVG_fx_movement_one_shot_medium_dash_cloak_armed_whoosh_hard` | `de672191-dd8f-4f8a-99e5-fa6f47ff5b07` |
|  | `WhipMovementFast_BWFX.4758` | `b5c86a91-6ebd-48c1-9f10-4e8624ee4d72` |
|  | `ESM_Fast_Airy_Whoosh` | `838c31cc-1c7a-4f6d-88ed-8206d82e592e` |
|  | `ESM_AG_Cinematic_FX_movement_one_shot_fast_dash_leaves_shuffling_07` | `378fe827-1de0-48a0-8a57-d2eed46245f7` |

### saut — `evenement("saut")`

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_Subtle_Jump_Airy_Whoosh_Pass_By` | `e2addfe3-831c-4d0b-b99f-25598e08a8af` |
| ★ | `ESM_Light_Airy_Whoosh_1` | `e4309395-64f8-4dff-a876-1d046eb6aa64` |
|  | `ESM_FG2_FX_footsteps_one_shot_jump_designed_character_playful_04` | `36d205ac-0a19-436a-b997-d4b7034b7f3d` |
|  | `ESM_Jump_and_Land_2` | `3cf00c19-dc38-4329-868d-9c08fea3256e` |

### reception — `evenement("reception")`

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_ICAL_FX_movement_footstep_ice_jump_impact_land_debris_01` — glace/éboulis | `1dd8e5b5-3d0b-46a3-892b-84d6bcdbda70` |
|  | `ESM_ICAL_FX_movement_footstep_ice_jump_impact_land_debris_03` | `cfc8018b-6fa8-47f9-9a74-54f1249cda5e` |
| ★ | `ESM_ICAL_FX_movement_footstep_ice_jump_impact_land_crunch_02` | `daed3e2a-fe5d-49ce-8893-817d16cba534` |

### reception lourde — `evenement("reception_lourde")`

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `DirtHitHeavy_SFXB.2316` | `867ce228-53ec-45be-b326-9bbbb99f408a` |
|  | `BodyFallDirt_BW.11725` | `40e21c38-d60e-4633-b6bf-f263784b1f68` |
|  | `ESM_PG_cinematic_fx_weapons_warefare_bodyfall_crunch_hit_drop_07` | `4b66441a-bf79-4425-a228-a259753f7166` |
|  | `ESM_Fighting_Game_..._Body_Fall_Land_Knockdown_Impact_Downed_Drop_Quick_01` | `ce55cc6a-320a-4a22-a46d-6e31c4238640` |

### glissade murale — `evenement("mur")` (boucle tant que la glissade dure)

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `RockSlateMovement_S08FO.2_3` | `8d208e79-b8a3-44c4-9d2c-f6e273cd135b` |
|  | `RockSlateMovement_S08FO.2_4` | `49900413-f96b-4c18-954c-6d8ea83a72fc` |
| ★ | `ESM_TDG_FX_tower_one_shot_deploy_friction_slide_shale_clatter_drag_impact_02` | `b15cb947-7996-4e80-93cf-eff944306113` |

### derapage

| | Son | Identifiant Splice |
|---|---|---|
|  | `FF_EFX_foley_running_track_skid` | `b2ca65bc-7a52-433d-8db6-5e1ea409fdcd` |
|  | `FF_EFX_foley_running_track_slide` | `1f3b8150-2be7-46b6-8671-2e963cb6e8b5` |
| ★ | `BRS_Feet_Runners_Concrete_Slide_Fast` | `7f9f95b4-a752-4891-abc8-a989bc60702a` |
|  | `FF_HN_foley_footsteps_skid_concrete` | `a54d72ae-2c16-4f6e-85be-e47391a4f340` |

### mort

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_Ambient_Game_Negative_Electro_Death_1_Bad_GameOver_Enemy_Ghost` | `ccbc1894-05eb-4647-9f0c-81f1abe52318` |
|  | `ESM_Ambient_Game_Negative_Bad_Ghost_Touch_1_Death` | `3b06f45b-30a3-452d-a3e6-b543806c1db7` |
| ★ | `FNF_MTT_fx_hit_downer_filtered_low_slow_down` — ralenti, 5 s | `2b991b3e-f46b-4189-9a75-a5e7ee319cea` |
|  | `FNF_MTT_fx_hit_washed_deep_double_tail` | `8fe97bb6-cebb-420e-8c24-4808b7efb52d` |

### soin

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_AG_Cinematic_FX_magic_one_shot_spell_shimmer_cast_heal_health_swell_rise_02` | `e4515df7-02ec-47e3-b06f-f0951439e2e9` |
|  | `ESM_AG_Cinematic_FX_magic_one_shot_spell_shimmer_cast_heal_health_swell_rise_04` | `803190d7-85c8-4c8a-a06c-8c95d9cf2e73` |
|  | `ESM_GB_fx_foley_one_shot_magspel_magic_light_release_01_anime_spark_aura` | `b0ab235c-27de-467e-abc6-f63d326b3da1` |
|  | `ESM_Ancient_Game_Soft_Magic_Poof_Shing_1` | `6ac37f51-f19c-49a7-b51d-1d0f58d6009a` |

### degats

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_Fighting_Game_..._Combat_Hits_Punch_Bone_Break_Impact_01` | `ffa12597-39ff-4640-92a2-397ca6349c15` |
|  | `ESM_Fighting_Game_..._Combat_Hits_Punch_Bone_Break_Impact_03` | `91771711-933d-4cc0-b602-2905f3088b13` |
|  | `ESM_Fighting_Game_..._Attack_Punch_Impact_Wood_Body_Death_Body_Hit_Die` | `4f36047c-38be-414c-b5b6-793b51a13537` |
| ★ | `FNF_MTT_fx_hit_hard_quick_hybrid_future` — coup grave, à couper court | `f2ca6174-5bff-4674-8f4c-73cf0c211238` |

### vie basse

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `MNT_HBT_Heartbeat_Slow_Down_Event` | `28a998e4-656c-4fb3-ac24-4295d9db5365` |
|  | `FNF_ISD_fx_bathroom_door_heartbeat` | `3e241892-c79b-49dc-9817-4942d01c749d` |
|  | `HeartbeatSlowLow_SFXB.1383` — battement grave, boucle à découper | `2eba7b56-2ead-4ed5-9a7f-db2a30980860` |

### pas metal

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `FootstepsMetal_BW.8016` | `a95d5877-9ec4-423d-a78f-cdaae1ec44a8` |
|  | `FootstepsMetal_BW.8028` | `ed4ed1b9-4ae1-40b6-9829-ced4a37bd5f1` |
| ★ | `FF_SFXT_foley_footsteps_metal_walkway_boomy_rattle` — passerelle, à découper | `e3a99d75-a1a3-426e-9506-a94f708a31ee` |
|  | `FootstepsSpiralStaircase__1` — escalier, à découper | `0a188507-b94a-4ee9-a88a-37b05e9cf446` |

### pas sable

| | Son | Identifiant Splice |
|---|---|---|
|  | `ESM_FG_FX_one_shot_foley_footsteps_sand_1` | `1f6de32f-69f6-4491-a01b-ab94518857e6` |
|  | `ESM_FG_FX_one_shot_foley_footsteps_sand_2` | `936fcfd9-1a0f-403a-bfd4-fcaf303c3bde` |
|  | `ESM_FG_FX_one_shot_foley_footsteps_sand_3` | `52fa875d-da67-47d2-b119-468b72fc27a6` |
|  | `ESM_FG_FX_one_shot_foley_footsteps_sand_4` | `b552409c-494a-418e-b0e3-4d66355d4eab` |
|  | `ESM_FG_FX_one_shot_foley_footsteps_sand_5` | `f6e88e41-7459-46c8-9be5-6199c8045fd1` |
|  | `ESM_FG_FX_one_shot_foley_footsteps_sand_6` | `3e1101db-3e12-498b-86c4-a512bfcce473` |

### pas feuilles

| | Son | Identifiant Splice |
|---|---|---|
|  | `FootstepsForest_BW.7717` — feuilles mortes | `bcaac2af-2575-4e19-8850-bcc2c77717c9` |
| ★ | `FootstepsForest_BW.7721` — à découper | `eb612a47-247e-435a-8585-0c96a0d7fa4c` |
|  | `FootstepsForest_BW.60264` — à découper | `7c2b26e6-3949-4154-b75e-7bd20093bf5e` |
|  | `BRS_Feet_Forest_Wood_Sandals_Jolty` — feuilles, à découper | `7261f391-37be-41e0-bd9a-85665378e39f` |

### pas boue

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `FootstepsMud_BW.8039` | `920f7df4-289c-4b5e-9e81-fbb83ccb424c` |
|  | `FootstepsMud_BW.8040` | `c60215b4-cbce-49f8-909f-814bc8e28027` |
| ★ | `ESM_FG2_FX_footsteps_one_shot_mud_liquid_squelch_splat_06` | `4fdfcd82-6bc7-497b-af7b-cd57d87a8c30` |
|  | `ESM_FG2_FX_footsteps_one_shot_mud_squelch_suction_08` | `3692c71d-3d6d-413a-9bb3-033a813a1fa1` |
|  | `ESM_FG2_FX_footsteps_one_shot_mud_muffled_splat_07` | `4b98684c-3c18-4f68-bd79-0cb509b00eb3` |

### escalade

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_PG_fx_footstep_rope_rustle_wood_tension_ladder_climb_01` — échelle de corde | `fe792b10-50f1-4cd4-82d4-7336192bbdcf` |
|  | `ESM_PG_fx_footstep_rope_rustle_wood_tension_ladder_climb_03` | `ea6ad12d-f37c-402c-97c5-8d0b2d943255` |
|  | `ESM_PG_fx_footstep_rope_rustle_wood_tension_ladder_climb_05` | `10f3daad-1d12-41d6-8e69-1fd08c7561c9` |
|  | `ESM_PG_fx_footstep_rope_friction_scrape_tension_slide_climb_05` — glisser le long d'une corde | `bfaa19a9-460e-4c11-9ed5-780412753ed3` |
|  | `FootstepsLadder_BW.7872` — échelle, à découper | `c46a51d1-9547-4b21-9449-ca27bcee42fb` |

### chute au sol

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_Fighting_Game_Designed_Foley_Combat_Body_Floor_Drop_Fall_Hit_Ground_Dirt_01` — héros projeté au sol | `ef709b67-7174-4175-a5a4-4a9bd4d2b5b5` |
|  | `ESM_Fighting_Game_Designed_Foley_Combat_Body_Floor_Drop_Fall_Hit_Ground_Dirt_02` | `ca7c008b-0195-44d1-bb52-26da3eec0892` |
|  | `ESM_Empire_Game_Warfare_Dead_Body_Drop_1_Cloth_Leather_Impact_Collapse` — effondrement | `30135483-0c7b-4c91-9a1c-bd5a44c49a76` |
| ★ | `BodyFall_SFXB.2154` | `84615f8e-2867-482e-a12e-bfb2a3577f8c` |
|  | `BodyFall_SEU04.20` | `56c61999-253d-4a2a-880a-1d59282e4f79` |

### agripper

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `BodyGrab_BW.61622` — s'accrocher, ramasser | `dea5e1d2-46f3-4bea-ba6a-1ec2d52b6110` |

## Sépale mécanique (arme, ombrelle) — priorité 1

### ouverture

| | Son | Identifiant Splice |
|---|---|---|
|  | `BRS_Umbrella_Sml_Open_1` | `f11d7fad-de56-4be4-8db5-733e0f2c2ca9` |
|  | `BRS_Umbrella_Sml_Open_2` | `d0b24b97-7ad1-4fd6-802e-f912245b0627` |
|  | `BRS_Umbrella_Sml_Open_3` | `5c5397a0-96d9-4d76-b899-6e2e8c90e3b6` |
|  | `BRS_Umbrella_Sml_Open_4` | `24edc678-fddb-41dd-8e95-f401b401d249` |
|  | `BRS_Umbrella_Sml_Open_6` | `0cc06a3c-1864-40a6-8383-3f95e377d437` |
| ★ | `BRS_Umbrella_Med_Open_07` | `c2b5c7b3-6f14-404c-8c9e-b39d3f09b98f` |
|  | `BRS_Umbrella_Med_Open_10` | `594a9e12-ee64-46b1-a088-5d9f55c60c5c` |
|  | `Umbrella_13` — claquement court | `2bfb1229-81f9-4175-b56e-b2aaa6e27344` |
| ★ | `UmbrellaLarge_S08FO.2764` — grande ombrelle, à découper | `f0e5c545-15b5-431d-a5e2-ac23e4fc135e` |

### fermeture

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `UmbrellaClose_SFXB.1927` | `b1e4f21e-6cb2-4467-865f-8adbf2a974ef` |

### fermoir — `son("fermoir")`

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_Light_Metal_Latch_Click_Small_Metallic_Mechanism` | `20996e5b-f653-4b72-bec1-a757175b34ae` |
| ★ | `ESM_HDLM_fx_foley_click_basic_mechanism_latch_lock_light_motion_muted_04` | `01865715-c1df-4fcd-9896-1f43177de351` |
|  | `ESM_HDLM_fx_foley_click_basic_mechanism_latch_lock_light_motion_muted_07` | `c4e8b684-0d39-4888-b469-d07aba185dd4` |
|  | `ESM_HDLM_fx_foley_click_basic_mechanism_latch_lock_light_motion_press_12` | `3b7b1d91-c109-4c76-a905-517bce63ec10` |
| ★ | `ESM_HDLM_fx_foley_click_basic_mechanism_latch_lock_light_motion_release_15` | `07ae0c87-2af3-4ca7-8e52-52cce40f2d7c` |

### verrou — `son("verrou")`

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_QG_FX_secret_mechanisms_ring_latch_metal_click_01` | `201f725f-6653-43d4-b506-ff91a8870817` |
|  | `ESM_QG_FX_secret_mechanisms_ring_latch_metal_click_02` | `eadc79a8-8d20-4130-a11e-8d4fef30a89a` |
| ★ | `ESM_QG_FX_secret_mechanisms_lock_latch_metal_turn` | `a54aafdf-365d-41f7-8a30-7c3bd7ee3f54` |

### estoc — `son("estoc")`

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_FG2_FX_combat_one_shot_sword_whoosh_metal_swing_5` | `99f2fa6c-d22f-4a41-83e1-59b8564647a0` |
|  | `ESM_PG_cinematic_fx_weapons_warefare_melee_sword_cloth_combat_whoosh_01` | `35314ab6-5d32-4d99-b2b5-c7461b59a15d` |
| ★ | `ESM_Dry_Sword_Swing` | `1d4caee9-70ce-4f01-8d1d-cbca4023c146` |
|  | `ESM_MVG_fx_weapon_one_shot_bat_quick_swing_1_basic_short_light_swing` | `7abd4baa-2329-418d-bca4-b0d729fc35bd` |
|  | `SwordFightRapier_BW.59149` — rapière, 2,8 s, à découper | `b422e92d-78b1-4aa1-8369-b444416d5e5a` |
| ★ | `SwordWhipFencing_BW.59418` — fouet d'escrime, estoc vif | `6400eb3b-aca3-41ac-b6d2-2efefbd8a19a` |
|  | `SwordWhipFencing_BW.59419` | `3999cebe-95c1-46e4-bff6-2dc2154c6a04` |
|  | `SwordWhipFencing_BW.59422` | `60601163-6573-4b3e-9957-4d342194baee` |
|  | `ESM_MVG_fx_weapon_one_shot_light_swing_2_basic_short_light_swing` | `5dc3446e-8f5b-40bd-835a-9573dd0c3257` |

### touche chair — `son("touche")`

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_AG_Cinematic_FX_combat_one_shot_impact_sword_hit_clatter_weapon_stab_01` | `460f2827-b70a-47d5-b43a-40505e62d23b` |
|  | `ESM_AG_Cinematic_FX_combat_one_shot_impact_sword_hit_clatter_weapon_stab_02` | `fa44e397-115f-47c3-838a-c95f050f8dcf` |
|  | `ESM_AG_Cinematic_FX_combat_one_shot_impact_sword_hit_clatter_weapon_stab_03` | `0acf1fd7-3332-4ca5-a263-ee0900ac1092` |
|  | `ESM_Fighting_Game_..._Quick_Stab_Gore_Blood_Spear_Dagger_Sword_Impact` | `6ac2324f-526d-476e-b3cf-87e9170c185d` |
| ★ | `ESM_Blood_Spill__7_Hit_Wet_Juicy_Splatter_Sword_Impact` — créature molle | `570456dc-e7b3-43f8-8d3c-f7fb99828059` |
| ★ | `PunchBodyHardSolid_SFXB.239` — coup lourd, second estoc | `09432e66-15c6-4228-8686-e10376a212b2` |
|  | `PunchBodyHard_SFXB.2395` | `d9e5aed2-bb26-486d-a0f8-47f373bd4fd4` |
|  | `HitSolid_SFXB.2352` | `a0741e5e-aff9-4d91-8d91-f92cf0631f82` |

### touche pierre — `son("impact")`

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `SwordImpactRock_BW.59333` | `b0dacd04-5a81-47d5-8cdf-587cd96bf0ad` |
|  | `SwordImpactRock_BW.59334` | `5515e1f4-da20-453d-9d49-f70b490ff5c2` |
| ★ | `ESM_PG_..._sword_iron_slash_metal_strike_stone_impact_02` | `8b0c0e3d-791d-42aa-94de-e396e72efe76` |
|  | `ESM_PG_..._sword_iron_slash_metal_strike_stone_impact_05` | `06f4eee1-822a-42a1-86bf-080ae37de9d8` |

### parade

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_Ancient_Game_Metal_Sword_Parry_or_Block_Hit_11_Organic_Raw` | `0df65bcc-9d4c-4bb7-b664-dd3aac248ab2` |
|  | `ESM_TDG_FX_melee_one_shot_combat_sword_impact_hit_ring_parry_tap_01` | `bf5e23c2-489e-46e4-b247-020782ec76f8` |
|  | `ESM_PG_..._sword_blade_parry_strike_metal_impact_iron_03` | `2ad046e2-d126-4321-9cc4-81e4fe7ffa8f` |
| ★ | `ESM_MVG_fx_weapon_one_shot_heavy_parry_metal_parry_clicky_short_conflict_heavy` | `70fa87aa-a4e4-475f-ba22-01fdebeb4be7` |

### parade parfaite

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_Fighting_Game_..._Shield_Block_Short_Ringing_Impact_Metal_Magic_01` | `b8e38bae-29cb-47cc-a312-c9ede9ec3c51` |
|  | `ESM_Fighting_Game_..._Shield_Block_Short_Ringing_Impact_Metal_Magic_02` | `06742069-9905-4fb5-90bb-cde314ec7653` |
| ★ | `ESM_Fighting_Game_..._Shield_Block_Long_Ringing_Impact_Metal_Magic_01` | `7792990e-7c52-43fa-83cd-96d8ce31f113` |

### plongeante

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_Fighting_Game_..._Attack_Ground_Body_Slam_Hit_Fuzzy_Big_Smack_Drop_01` | `66ff86cf-7050-4725-9a1d-5194202782ee` |
|  | `ESM_MMO_Game_Magic_Designed_Earth_Impact_06` | `f2609cae-d7af-4a3d-a905-442d8d266eb1` |

### planage

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_PG_fx_foley_cloth_flag_shake_flap_fabric_01` — prise d'air | `1c82c0fb-b8eb-4877-a5aa-a2ec9350609f` |
|  | `ESM_PG_fx_foley_cloth_flag_shake_flap_fabric_02` | `8e66828e-9b7b-462a-b477-76f0b9e34be6` |
|  | `ESM_PG_fx_foley_cloth_whip_shake_flap_handling_fabric_04` | `7c6238d2-d6d5-41d6-beb8-a654a87af700` |
|  | `ESM_PG_fx_foley_cloth_whip_shake_flap_handling_fabric_06` | `a32f0bde-03d0-420c-86d8-afdb6b67798d` |
| ★ | `ESM_SPG_fx_whoosh_umbrella_spring_airy_circle_14` | `7a83d89f-32ed-41bf-b181-8eb76426dfba` |

### planage boucle

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_SNLS_cinematic_fx_ambience_loop_wind_full_continuous_air_01` | `13d833c2-3086-487b-9cae-ef3295979968` |
|  | `ESM_FG_room_tone_loop_wind_steady_air_flow_ext_1` | `ab4edd6e-fff2-44c7-b5e4-90e047ee8df0` |
| ★ | `ESM_EMDP1_fx_foley_loop_parachute_flag_flap_rustle_01` — ombrelle qui flotte, boucle | `2af93e3b-0372-492b-a1ea-0b4a6cbcade9` |
|  | `ESM_EMDP1_fx_foley_loop_fabric_sail_billowing_wind` — étoffe gonflée par le vent | `ab6c6e8a-5d22-45cb-9bdc-5176580ecf6e` |

### courant air — `son("prise_d_air")`

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_SNLS_cinematic_fx_ambience_loop_wind_constricted_flow_turbulent_02` | `63001bc1-4a80-4ff5-991e-effbae1202c5` |

### pluie

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `RainUmbrella_BW.59778` — pluie sur l'ombrelle ouverte, boucle | `5a7a5136-bac2-41b0-ac50-b16ee719a70a` |
| ★ | `MARS_FOUND_FX_one_shot_rain_umbrella` — à découper | `1ff772f3-93db-4b1d-8b6c-cb4e7ee58cd3` |
|  | `ASO_foley_umbrella` — pluie et manipulation | `12257b8f-a735-4951-be31-718ab90ad837` |

### touche carapace

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_FG2_FX_combat_one_shot_shield_armored_hit_metal_clank_impact_01` — ennemi blindé, coup renvoyé | `5193d2cd-5cad-499e-b301-957fc5e792d6` |
|  | `ESM_FG2_FX_combat_one_shot_shield_armored_hit_metal_clank_impact_03` | `4f210e65-9375-4284-934b-a396ab0da2a8` |
|  | `ESM_FG2_FX_combat_one_shot_shield_armored_hit_metal_clank_impact_05` | `7b6d92d7-e5f3-429a-8fd7-50ce96bc9ec6` |
| ★ | `ESM_FG2_FX_combat_one_shot_blade_metal_strike_armor_deflect_03` | `2208bdf1-738d-4a25-a657-50494ac04428` |

## Créatures et animaux — priorité 2

### petites

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `MonsterSmallFurry_SFXB.1444` | `00bdd21c-a285-4d4a-9a17-1b71f9dd8c1e` |
|  | `AlienChirpCritter_SFXB.3501` | `7bcbec51-9ace-469d-b3fd-b740fb1985fe` |
| ★ | `ESM_Ocean_Game_One_Shot_Creature_Small_Vocalization_07` | `4461cf81-9d92-4264-bf33-5df9eec1b692` |
|  | `ESM_Ocean_Game_One_Shot_Creature_Small_Vocalization_10` | `1ad2fe8d-61fa-498b-9ab1-f3f8867e2864` |
|  | `ESM_Ocean_Game_One_Shot_Creature_Small_Vocalization_15` | `ed1d4d4f-4658-4e11-ae14-b96dc866d74d` |
|  | `ESM_FG2_Vocals_creatures_one_shot_charming_01` — créature amicale | `d42641cf-0a30-44d1-9102-55ff10b06210` |
|  | `jh2_fx_nature_alarmed` — animal effrayé | `5a14f8af-8255-4137-80c3-9e7b3f380ea6` |
|  | `ESM_Oneshot_Alien_Game_Footstep_Small_Alien_6` — petite patte | `4d99e428-afd6-4f01-8eda-3267db57bd6f` |

### chauves souris

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_HG_Cinematic_FX_creature_animal_bats_squeak_07` | `6715ed7c-4395-408d-8967-c340950b9a1d` |
|  | `ESM_HG_Cinematic_FX_creature_animal_bats_squeak_08` | `5ab9912e-f8b4-4ba1-bfb8-f33e111b0069` |
| ★ | `ESM_HG_Cinematic_FX_creature_animal_bats_wing_flapping_01` | `7c0c6e5b-96e7-473d-bfe9-35734a8e99a2` |
|  | `ESM_HG_Cinematic_FX_creature_animal_bats_wing_flapping_04` | `d5c20163-d795-434d-a926-c55d0e8a5741` |
|  | `ESM_HG_Cinematic_FX_creature_animal_bats_wing_flaps_04` | `3a858fca-dbb7-4208-8c3c-c37df30cfe3b` |
|  | `ESM_HG_Cinematic_FX_creature_animal_bats_wing_flutter_06` | `71ff548c-2e2a-4a9a-9885-63257ff0cc20` |

### moyennes

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_One_Shot_Vocal_Balor_Monster_Growl_Supernatural_Creature_Deep_Gurgle` | `a52bf3ef-1756-4835-81a9-a9d2304328e5` |
|  | `ESM_Deep_Cinematic_Monster_Growl_4_Creature_Gurgle_Groan` | `9b6add97-ec6c-4a76-9078-4da8fcf59705` |
| ★ | `ESM_FG2_Vocals_creatures_one_shot_magic_orc_growls_01` | `17ac48ed-9a92-4f56-922f-51e6a7975664` |
|  | `ESM_FG2_Vocals_creatures_one_shot_magic_orc_growls_02` | `b92c9830-53e0-44c9-a71d-3ef4df2f73f1` |
|  | `ESM_HC3_cinematic_fx_voice_sewer_dweller_pain_breathy_throaty_roar` — douleur | `4d0602e6-8e35-4900-80bc-4e25b118febb` |

### insectes

| | Son | Identifiant Splice |
|---|---|---|
|  | `InsectBugMovement_S08AN.148` | `76613f7e-b843-44a0-a995-5059189f90cd` |
|  | `InsectWalkMove_BU01.461` | `cd583fa7-f73a-468f-8851-957f31e1b625` |
| ★ | `InsectMoveClick_BU01.274` | `af002e4d-688d-4780-ae62-1baa09d73ae0` |
|  | `InsectMoveClick_BU01.275` | `2dd0449b-7ef8-4b86-a0c4-be35b412f78e` |
|  | `InsectMoveClick_BU01.278` | `8dc2b9e9-b10c-4c58-a10f-861738ff279b` |
|  | `InsectMoveWet_BU01.325` | `a645b28a-f477-4231-8f09-868395d563ed` |
|  | `InsectMoveSlimy_BU01.308` | `9b5775c6-44eb-42b6-b566-b47cbd51b3ec` |
|  | `MillipedeWalk_BU01.547` — mille-pattes | `fa0e6f54-3f49-4198-8ac9-3929cf66b38d` |
|  | `ESM_FG_animal_one_shot_bug_insect_bee_hive_nest_hum` — ruche | `a2e7ef17-2682-4a3d-839b-4bb16eab360e` |
| ★ | `ESM_WNL_fx_insect_loop_bees_swarming_buzz_distant_01` — essaim, boucle | `7e9e38b8-0523-44df-83da-91338d866e63` |
|  | `ESM_WNL_fx_insect_loop_bees_swarming_buzz_distant_intense_01` — essaim menaçant | `63bcf12c-87ed-4aec-b640-768509b601bb` |
|  | `InsectMoveClick_BU01.273` — scarabée, cliquetis | `d8a8bed4-7ebf-4042-bfda-2992fbdced06` |
|  | `InsectMoveClick_BU01.276` | `36cee60c-7489-42df-90d3-ff94d0b30e8a` |
|  | `InsectRattleClick_BU01.330` — avertissement | `26b58299-6f82-4bd7-a6f1-d65ade8493df` |
|  | `SCP_CH_ambience_hydrophone_underwater_ufo_click_eq` — clics étranges, profondeurs | `4c151275-23a9-4626-8a0d-ba051ec3dc8a` |

### araignees

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `SpiderWalk_BU01.611` | `d3992710-51d2-41cc-950c-0b154e4a36fc` |
|  | `SpiderHiss_SFXB.329` | `cf20d7d2-a12e-40bc-a762-dafac1a9d5d1` |
|  | `SpiderBiteFang_BU01.593` | `469eed22-2951-4d51-9e4a-c4702295177a` |
|  | `SpiderWebShoot_BU01.618` — projectile de toile | `4640c455-39d2-43c9-b287-27e6c9c5ecb3` |
|  | `SpiderDaddyLong_BU01.598` | `745ae5af-4b12-4c3d-b40d-bfe52b0e6186` |
|  | `SpiderWebDescend_BU01.616` — araignée qui descend | `12a0e1a0-0911-478d-8411-c90655fd535f` |
| ★ | `SpiderWebShoot_BU01.617` — jet de toile | `d8481cfb-6e45-4ff1-aca9-e0abc65bb386` |
|  | `SpiderWebShoot_BU01.619` | `31fd112e-da45-4753-b618-f1bab2a95baf` |
|  | `SpiderWebWrap_BU01.621` — héros pris dans la toile | `771853a6-74b0-4368-971f-c8cbae52b0d0` |
|  | `ESM_One_Shot_Vocal_Spider_Queen_Monster_Climb_Footstep_Sticky_Web` — reine araignée | `9e320811-6167-4e81-ac74-7f4b89a90071` |

### limaces

| | Son | Identifiant Splice |
|---|---|---|
|  | `SlugCrawlMove_BU01.585` | `7713aa69-24a7-4968-9c10-bac8ddeff136` |
|  | `WormCrawl_BU01.669` | `81c6b6bd-e72a-42cd-90a2-0dd7a3d08817` |
|  | `ESM_DGF_fx_foley_footstep_slime_small_run_bubbles_bounce_light_12` | `c3813638-d830-40b1-851c-f0cdaabd6f5d` |
| ★ | `ESM_DGF_fx_foley_footstep_slime_monster_walk_slow_rev_wet_goo_07` | `1c55e748-d7df-4f07-bfb7-c8ec355e4794` |
|  | `ESM_DGF_fx_foley_footstep_slime_monster_run_fast_goo_squeeze_13` | `63e24867-781a-47bc-896c-be3fa3ecd635` |

### volants

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `SPLC-3930_FX_Oneshot_Birds_Hawk_Wings_Flap_Flutter` | `167ffa09-b221-4dea-abe2-e30da7f84d25` |
|  | `ESM_One_Shot_Vocal_Roc_Monster_Wing_Flap_and_Shuffle` — grandes ailes | `ccd7271d-4a82-4e24-a9cb-67d8d1dcd5bb` |
|  | `ESM_One_Shot_Vocal_Harpy_Monster_Wings_2` | `312e5883-fc0e-4142-8ab3-62d75fedcce2` |
|  | `InsectWingsFly_BU01.474` — papillon de nuit, battements | `11feb2b3-0b15-43d0-9ef4-172b2622725c` |
|  | `InsectWingsFly_BU01.481` | `cec54ca2-1710-4570-9263-60d3483275f3` |
|  | `InsectWingsMove_BU01.497` | `021e00cf-47fb-4f31-9702-586ca3d1096b` |
|  | `InsectWingsMove_BU01.507` | `2c74e1b4-a5e8-42e8-b3c6-082cca424e4d` |
|  | `BugPassBy_BW.1935` — insecte qui passe | `37797804-01da-4656-bb95-d3b419b8b421` |

### morts

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_One_Shot_Vocal_Spider_Queen_Monster_Death_3_Insect_Bug_Screech` | `a0d91d19-665b-407c-afae-558628850e29` |
|  | `ESM_SFSG_cinematic_fx_science_fiction_creature_monster_death` | `5f381fb6-659d-42d9-a935-d1bc088c7428` |
|  | `ESM_HC3_cinematic_fx_voice_mutant_growth_death_throaty_and_squishy` | `0d37344f-0a70-4962-a528-ad778ebfe8f3` |
|  | `ESM_Oneshot_Alien_Game_Vocal_Alien_Insectoid_Death_3` | `ef2a19d6-95cb-4aa2-a81a-03a77879af30` |
|  | `ESM_HC4_Cinematic_FX_insectoid_creature_death_struggled_drop_02_2` | `745f6844-6b29-4df7-9138-72d699f25fd6` |
|  | `ESM_One_Shot_Vocal_Basilisk_Monster_Death_2_Lizard_Reptile` | `c55bc754-d5b5-44f2-ae5e-ce41bded3665` |
| ★ | `ESM_GB_fx_foley_one_shot_magpoof_crystal_to_dust_dusty_impact_scatter` — ennemi qui tombe en poussière | `44673a9d-519f-47c8-b585-4fc0912e6849` |
|  | `ZombieDeathChoking_BW.13399` — créature infectée qui meurt | `852d64c4-3c22-4ac3-aaab-5cad83fcdc4c` |
|  | `ESM_MU_FX_ice_whoosh_disintegration_short_high_watery_08` — dissolution | `05cd6a98-8083-4a18-963a-0640290d5eb6` |

### grenouilles

| | Son | Identifiant Splice |
|---|---|---|
|  | `ESM_GT_cinematic_fx_animals_frog_croak_01_foley` | `0d14cc96-6a60-43b3-b486-099ea953fd2c` |
|  | `ESM_GT_cinematic_fx_animals_frog_croak_02_foley` | `67468b9d-6c13-497f-8628-b327460779e7` |
|  | `ESM_GT_cinematic_fx_animals_frog_croak_05_foley` | `4113959e-c26a-40b0-a1f1-6854f57f73c7` |
| ★ | `SPLC-5106_FX_Oneshot_Animal_Frog_Croaks_Bangs_Hollow` | `472bda69-20cb-40ec-a2b8-6dd93094185b` |

### attaques

| | Son | Identifiant Splice |
|---|---|---|
|  | `FNF_NE_foley_whoosh_swipe_fast_monster_hiss` | `773edf05-72e3-4a60-86fa-28928debe0fe` |
| ★ | `BRS_Flesh_Splat_Juicy_Squish_2` — éclatement | `7ec293e0-b281-4cd4-8a63-4b0479c55e9d` |
|  | `BRS_Flesh_Splat_Beefy_Hit` | `b478cf44-926d-4c66-8039-2d6cba01ee24` |
|  | `BladeScrape_BW.54368` — griffe qui racle | `b49bc287-f2e3-407a-9175-b76fac329d86` |

### projectiles

| | Son | Identifiant Splice |
|---|---|---|
|  | `ESM_Ninja_Projectile_Throw_v5` — lancer | `6542fcc4-336d-458b-917f-0f48fe5d3a6b` |
| ★ | `ESM_EM2_FX_whoosh_airy_thin_bullet_flyby_05` — graine qui passe | `bbb3cbc0-b3d2-4701-a733-4a920a83e0e3` |
|  | `ESM_AG_Cinematic_FX_combat_one_shot_flyby_airy_whistle_whoosh_05` | `a8eba4ec-02a1-4478-8fe8-3a8c309d49f8` |

### oiseaux

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `BRS_Bird_Forest_Call_Fly_By` | `3a286cb4-9a2b-4fb8-a60f-692a8ccce519` |
|  | `SO_SN_field_bird_chirp_forest` — cri isolé | `b55ed079-0063-4c12-aad5-55e01d84d7aa` |
|  | `ESM_EMWI_FX_whoosh_wind_flap_wing_fluffy_motion_bird_double_06` — envol | `cf3b2f1c-9303-473d-b0a5-23c5a1690df7` |
|  | `EX_SW_ambience_birds_barred_owl_hoot` — chouette | `f697609e-b9f5-4d18-a114-a776687ddb12` |
|  | `FNF_WW_foley_creature_owl_hoot_reverb` | `8ccf04ed-cb4a-4b88-bc2d-a23255c53fee` |
|  | `SPLC-3948_FX_Oneshot_Birds_Owl_Hooting_Reverb` | `0f8d9f3a-7331-42e4-a5f8-c1fffde66205` |

### grandes

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `EX_SCP_field_rec_sea_lions_groaning` — gémissements de grande créature | `78c10a45-31c4-4db8-be70-802159b13352` |
|  | `EX_WS_tone_humpback_whale_hi_C` — chant de créature des profondeurs | `6575193f-61aa-4c1b-a49b-ee9f56a598a3` |
|  | `EX_WS_tonal_humpback_whale_screeches` — créature des profondeurs | `308a418d-544f-43c6-82e7-0280ef8be304` |
|  | `EX_WS_tonal_humpback_whale_long_varied_tone` | `46b30ff5-441b-4e74-897e-ff618d0c58d5` |
|  | `EX_WS_perc_humpback_whale_rubberband` — claquement étrange | `96f0006e-d735-4774-a10e-952e1c92a680` |
|  | `FNF_WW_foley_monster_ogre_troll_sleeping_snore` — grosse bête endormie | `f9208344-c7cd-4b27-ad4f-40948fe231c6` |
|  | `FF_HFFX_sfx_creature_sleeping_dragon_green` — souffle de créature endormie | `c432896c-d1dd-436c-b057-a4ccf13568d5` |
|  | `ESM_One_Shot_Vocal_Ancient_Dragon_Monster_Snore_Inhale_Exhale_Breath_Airy` | `efc60f83-7dcb-48d7-824a-4c0081343d6e` |

### visqueuses

| | Son | Identifiant Splice |
|---|---|---|
|  | `ESM_DGF_fx_foley_footstep_slime_small_walk_bubbles_bounce_light_17` | `8791d086-fc82-46d4-97a7-1273e6803e6f` |
| ★ | `ESM_DGF_fx_foley_footstep_slime_monster_jumping_wet_sticky_squelchy_13` | `3afb235b-158b-4271-82c7-d0d841422eda` |
|  | `ESM_MU_FX_liquid_whoosh_slime_movement_cast_poision_08` | `dd1428fc-9cd9-464f-973c-f327f63008de` |

### rongeurs

| | Son | Identifiant Splice |
|---|---|---|
|  | `RatSqueak_BW.13616` | `a1eb83b5-0d87-4b77-9b6a-653677245b66` |
|  | `RatSqueak_BW.13620` | `d17019a4-2024-443a-9af6-91d1dddf2898` |
|  | `RatSqueak_BW.13622` | `22c05943-2334-49d4-98af-4f3b6469baaa` |
| ★ | `RatSqueaksInfected_ZA02.432` — rongeur malade du virus | `60ecada5-55de-47a7-9f2a-79abc47fe1cb` |
|  | `RatSqueak_ZA02.431` | `f171c05b-f6f4-40f0-a2a0-896f9317f51c` |

### cris

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_HC4_Cinematic_FX_goblin_creature_alert_throaty_growl_05` — ennemi qui repère le héros | `1acea546-eea9-4957-be56-3d041b901168` |
| ★ | `ESM_Fantasy_Game_Creature_Growl_4_Monster_Hiss_Bass_Rumble_Gurgle` | `ca5da487-911f-49c5-b0ab-0a2c33cb728b` |
|  | `ESM_Fantasy_Game_Creature_Growl_Loud_2_Monster_Hiss_Bass_Rumble_Gurgle` | `e22fadac-ca13-4298-b168-0e3993e7eb01` |
| ★ | `ESM_One_Shot_Vocal_Basilisk_Monster_Attack_1_Hiss` — reptile qui attaque | `9d3ff3a2-f3ec-49f6-a0ac-74cf1013fbae` |
|  | `ESM_One_Shot_Vocal_Basilisk_Monster_Attack_4_Hiss` | `954c36ba-eb42-46ec-b5b9-3a6c703b15f1` |
|  | `ESM_HC3_cinematic_fx_voice_basalisk_gradual_lowered_pitch` | `96023efb-d7ab-428d-b242-4bec5ad21dde` |
|  | `ESM_One_Shot_Vocal_Sphinx_Monster_Hiss_1_Growl_Breath` — grand fauve | `c7677ea1-311a-43ac-857b-5ceb42e67c9b` |
|  | `ESM_Ocean_Game_One_Shot_Creature_Small_Hit_01` — petite créature touchée | `5b8eb89e-3c48-48fe-83cf-76a1fd81e7b1` |
|  | `ESM_HCREA_voice_creahmn_choker_chatter_jibberish_2` — créature qui marmonne | `91b117cb-d0c8-455d-b32f-c17c95cd70cb` |
|  | `ESM_HC3_cinematic_fx_voice_lava_monster_berserk_angry_chattering` — enragé | `89a0a3e8-c62b-4745-a170-2666a822f921` |

### fouisseurs

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `InsectDigDirt_BU01.210` — créature qui creuse | `6b0cfd32-2a3f-4a08-b4c3-7e476fd357e9` |
|  | `InsectDigDirt_BU01.212` | `0510ffc8-ebec-4cf0-9688-fec571495a07` |
|  | `InsectDigDirt_BU01.213` — sortie de terre | `bddedaad-9f17-4e66-9726-4b752081d025` |
|  | `InsectDigDirt_BU01.214` | `f8d8b4d4-73dc-407c-b0b1-c72be9151077` |
|  | `ShovelDigDirt_ZA02.496` — fouille, cachette | `5ec3db2a-442c-4886-adfe-ba1b0d5106e8` |

### apparition

| | Son | Identifiant Splice |
|---|---|---|
|  | `ESM_FG2_FX_magic_dark_spell_ability_element_shadow_sumoning_rituals_03` — ennemis qui surgissent | `875c7843-fad1-4d29-9ccb-3be34fa53e98` |
|  | `ESM_FG2_FX_magic_dark_spell_ability_element_earthquakes_01` — secousse de boss | `bd6079c6-4057-4f94-964b-eba6cb83df00` |

### betes

| | Son | Identifiant Splice |
|---|---|---|
|  | `FNF_NE_foley_beasts_hound_growl_fast` — bête de la surface | `b8b91bd2-3982-4528-802d-1aa8905c3d7a` |
| ★ | `FNF_NE_foley_beasts_hound_hell_growl_warning` — grognement d'avertissement | `555d1561-5ecf-4c9e-af46-e050c5fe22e0` |
|  | `FNF_NE_foley_beasts_dogs_big_ripping_flesh_bone_aggressive` — bête qui dévore, à découper | `d015b398-9de7-4278-bb1b-7af4fb484349` |

### infectees

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_Dragon_Vocal_Coughing_Wheezy_Sick_Cough_Monster` — créature malade du virus | `87c309c9-2193-40db-afbc-76d426a8f8c3` |
|  | `ESM_Dragon_Vocal_Coughing_Wheezy_Cough_2_Monster` | `35ff1526-0ebd-4842-93cb-51e9cd4f4125` |
|  | `ESM_One_Shot_Vocal_Frost_Giant_Monster_Cough_Airy_Breath_Sick` | `e2cfe29d-0ade-41fe-b0c4-ba48b4d7e1e2` |

## Boss — priorité 3

### cris

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `BRS_Abominog_Roar_Long_Battle_Cry` | `d9d40351-6bd8-4878-a511-dddc243725ad` |
|  | `ESM_HC3_cinematic_fx_voice_lava_monster_attack_big_roar_heavy` | `84b5018b-c71f-4c8b-8f35-7ef8686edcd8` |
|  | `FNF_WW_foley_monster_graphorn_roar_growl_purr_giant` | `0ec59a7b-4765-42f8-95b1-9f9774ed4416` |
|  | `ESM_PG_cinematic_fx_creature_sea_monsters_leviathan_vocal_serpent_roar_03` | `7700b71e-9f72-4953-b209-03997a923293` |
|  | `FNF_WW_foley_monster_ogre_roar_growl_walking_giant` — 12,6 s | `b1f6c2be-7388-4889-8bc0-8e9f18c2fa79` |
| ★ | `BRS_Abominog_Roar_Deep_Snarl` | `ff47f4fa-6e57-442a-8466-13527c1dbd8a` |
|  | `BRS_Abominog_Roar_Med_Heavy_Breaths` — boss essoufflé, phase 2 | `603cec33-ce43-40ce-a6e8-6d000df9da86` |
|  | `ESM_HC3_cinematic_fx_voice_lava_monster_attack_roaring_big_swing` | `062f48cc-a96e-4df2-9ffa-024ce43c1fed` |

### mort

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_HCREA_cinematic_FX_voice_one_shot_creahmn_giant_death_dying_collapse_05_Fm` | `ef37471d-f58d-4fb4-866f-7d0c34e45ab3` |
|  | `ESM_HC4_Cinematic_FX_draconid_creature_death_01` | `f9beffe6-df80-40d2-89e7-54f367c8762a` |
|  | `ESM_One_Shot_Vocal_Rock_Golem_Monster_Death_3` | `ea234f03-321b-4a49-90d6-73649ba1a891` |

### pas

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `BRS_Creature_Feet_Dirt-Grass_Heavy_Stomps` | `5d76731b-d2a2-4a13-8ab9-84c22415d52a` |
|  | `FF_HFFX_foley_footstep_creature_orange` | `baac1d0e-03e6-412b-a21d-b4beabee24ee` |
|  | `FF_HFFX_foley_footstep_creature_magenta` | `72822636-90ed-43de-be74-1126d17f951f` |
|  | `FF_HFFX_foley_footstep_creature_octogon` | `9c494bca-6ce9-4713-a70e-d6a15b9324c3` |
|  | `ESM_DGF_fx_foley_footstep_stone_undead_knight_slow_walk_clunky_metalic_heavy_19` — gardien en armure | `3d8e8db4-1dc2-4497-9ba4-bb9bc37e7fb0` |
|  | `ESM_DGF_fx_foley_footstep_stone_undead_knight_walk_clunky_metalic_heavy_07` | `1c5374a6-e1bb-4ced-9656-089f20f80b6c` |

### impacts

| | Son | Identifiant Splice |
|---|---|---|
|  | `FNF_MTT_fx_hit_braam_wash_massive_ringing` — révélation | `5df58fcc-66c2-4af3-a68d-c6067f523b0f` |
| ★ | `FF_IE_fx_slam_heavy` — frappe au sol | `9fc4074e-5613-4b30-b04d-3f9b92e5ada7` |
| ★ | `FF_IE_fx_slam_massive` — onde de choc | `e50e46aa-5269-4826-9849-73f3660fb1a3` |
|  | `FF_IE_fx_slam_smash` | `7852fc2f-31d0-4029-9784-1f7332d3d4ab` |
|  | `FF_IE_fx_slam_piledrive` — chute du boss | `08539b0c-cb30-4b6d-b608-a832a4ac0196` |

## Ambiances (boucles) — priorité 2

### surface

| | Son | Identifiant Splice |
|---|---|---|
|  | `ESM_VCSFX_Cinematic_FX_ambience_forest_bird_chirping_breeze_calm_01` — boucle | `a8e58504-77d7-4250-a5e0-db00be47c89e` |
|  | `ForestBirdsChirp_SFXB.70` — 2 min | `7870267e-036a-41f2-934f-f10003f639ee` |
|  | `EX_ARC_ambience_morning_rising_birds` | `8880a081-ae42-496b-a1c7-2f28afb6e57e` |
| ★ | `ESM_FG_nature_loop_ambience_soft_breeze_1_wind_leaves_summer_air` — boucle 2 min | `09216b0c-7f13-4c3f-ad4b-2b6c71b409e8` |
|  | `ForestMorningBirds_SFXB.75` — matin à la surface, à découper | `a72f0ed1-513c-472a-839d-999f303d921f` |
|  | `ESM_FX_ambience_loop_elvish_forest_birds_leaves_rustle_winds_01` — boucle | `4d476333-c0ed-4acf-a2b1-432553128612` |
|  | `FF_SJ_ambience_forest_black` | `b9586e00-c2b8-4fb8-a749-f39a467a622e` |
| ★ | `ForestDay_BW.83` — 5 min, à découper | `7bbf8683-dff8-4b71-b0f2-bf871dbb0ca2` |

### marais

| | Son | Identifiant Splice |
|---|---|---|
|  | `EX_HC_ambience_tree_frogs_croaking_dry` | `097f8e46-f2a4-46ab-b5f7-7c21683b388c` |
| ★ | `jh2_90_fx_loop_ambience_marsh` | `e2723645-f73b-4ec0-8053-afed1c455d82` |

### insectes

| | Son | Identifiant Splice |
|---|---|---|
|  | `FF_AS_bugs_ambience` | `f528351f-25c9-42c5-ad9e-f5ca466aeb37` |

### grottes

| | Son | Identifiant Splice |
|---|---|---|
|  | `ESM_EMDP1_cinematic_fx_ambience_loop_cave_water_drop_hollow_dark_04` | `69f80564-11b9-4f9b-a70b-970cf56f1717` |
|  | `ESM_EMDP1_cinematic_fx_ambience_loop_bat_cave_water_drip_hollow_03` | `77dbc932-7fc3-4890-8625-017e32eb2430` |
| ★ | `ESM_PG_cinematic_fx_ambience_loop_cave_water_drips_waves_wind_reverb_01` — boucle | `8c4052a9-8dca-4b06-a77e-2297938a1d17` |
|  | `ESM_FW_fx_underground_loop_decrepit_cave_tunnel_damp_1` | `cb3221ba-2a19-4631-adae-2eeb129dd1fc` |
|  | `ESM_FX_ambience_loop_magical_cave_natural_forest_water_drips_01` — grotte végétale | `2ec5617a-921b-430e-be06-33bf0391fa44` |
|  | `CaveAmbienceDrips_HV.138` — 2 min | `1d1d79b8-c825-4ecf-beb6-c983eef9a7a3` |
| ★ | `Cave_BW.71` — 2,5 min | `614ec4bc-0e23-4d00-ab8e-a26d8ddd88da` |

### orage

| | Son | Identifiant Splice |
|---|---|---|
|  | `FF_ES_fx_thunder_distant` | `e6aa1edb-9bb7-427a-ae9f-64058e9bbd8c` |
|  | `ESM_Horror_Game_Foley_Nature_Thunder_Deep_Rumble_1_Approaching_Distant` | `c3d69f45-16a9-4744-95ae-47f0f737ee64` |

### vent

| | Son | Identifiant Splice |
|---|---|---|
|  | `FF_SFXT_foley_swirling_wind_mountain` | `bd75dd04-9cf8-4d36-babf-ab418e8c6922` |
|  | `ESM_ICAL_Cinematic_FX_ambience_loop_wind_smooth_calm_noise_noise_01` — calme | `3bb8286c-5fdc-4818-9241-8527bab5c3c5` |
|  | `ESM_ICAL_Cinematic_FX_ambience_loop_wind_wispy_whistle_howl_01` — sifflant | `5a427cf5-2705-438b-abbb-a2045afe24e9` |
|  | `ESM_ICAL_Cinematic_FX_ambience_loop_wind_noise_gusty_01` — rafales | `d6dfa4bc-3140-47cc-9ab3-5e44fdbfcb1e` |
| ★ | `WindGhostlyGusts_S011SSFX.3` — ruines, rafales fantomatiques, à découper | `f9af073d-093f-4ca9-83f7-33a94eba5966` |
|  | `BRS_Wind_Attic_Space_Gusts_Med_1` — vent dans une salle fermée | `51c8867b-f4a4-4db4-842a-f3bbe7337fea` |
| ★ | `Soundiron_Sick3_WindyInteriors_SewerHowl_02` — vent dans les galeries | `539f8833-192c-46ee-b588-55cf44411ff0` |
|  | `ESM_ICAL_Cinematic_FX_ambience_loop_wind_howl_gust_08` — boucle | `fc0a8c0e-f509-458e-b814-5906e825d36a` |
|  | `SPLC-0571_FX_Oneshot_Wind_Storm_Whistling` — vent qui siffle | `178c3f40-27c2-4e28-9424-73d7c2a46e83` |

### profondeurs

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_SGAL2_..._horror_industrial_deep_below_full_chasm_cave_underground_tunnel_d#m` | `f0584f5a-7cc0-44d0-8316-90f3423e4b97` |
| ★ | `ESM_SGAL2_..._horror_dark_poison_air_full_eerie_motion_wind_rumble_deep_gm` — zone du virus ? | `867771ca-d2dc-407e-951b-7d66178507b0` |
|  | `ESM_Ancient_Game_Dank_Crypt_Nature_Surreal_Background` — boucle | `2d3d12fb-1d32-4785-bbd4-1c6bca09baa0` |
|  | `Atmos_UndergroundHall_TL` | `c695febb-2f41-4deb-8f7c-1f2a7d8f0934` |
|  | `PlanetaryRumble_BW.95` | `232bab69-60b4-4e88-84cb-60e3aaea82ea` |
| ★ | `ESM_Deep_Bass_LFE_Room_Tone_Drone_Hum_Tension` — fond grave | `f746265f-c986-44a1-8f21-840bad388d98` |
|  | `CaveEvilWhispers_BW.11862` — chuchotements de grotte, zone maudite | `ece6bf65-8c44-4f25-93b2-236c01b5baae` |

### cite

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_SPG_fx_ambience_loop_sewers_machinery_muffled_pulsing_01` — machines de la cité | `3410fd8c-c897-401d-a6b1-908f5db9af62` |
|  | `ESM_VCSFX_Cinematic_FX_ambience_factory_machine_hum_distance_worker_01` — boucle | `3dede316-5e8c-4631-9cd3-ec84f1c2f1fb` |
|  | `WaterPumpRun_SFXB.4907` — pompe à eau | `369efe22-2111-4691-be14-a150bc3cf1d5` |
|  | `AbandonedFactory_ZA01.7` — quartier abandonné | `2e7cc959-320e-4397-8c94-7a39816c1792` |

### nuit

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_FG_nature_loop_ambience_night_evening_crickets_calm_subtle` | `59eda255-ff2e-4804-b636-3a3905aaf87f` |
|  | `RU_OW_Environment_Summer_Night` | `a68562c2-8295-47ef-9af2-ab392425467d` |

### pluie

| | Son | Identifiant Splice |
|---|---|---|
|  | `ESM_SNLS_cinematic_fx_ambience_loop_rain_night_crickets_tarp_muffled_01` — pluie sous l'ombrelle ? | `de82598f-ceb5-4b10-97a5-f054537b9752` |
| ★ | `ESM_SNLS_ambience_loop_rain_forest_distant_lively_01` — boucle | `a468475c-e7a4-421f-9bda-13290138f8a6` |
|  | `ESM_SNLS_ambience_loop_rain_forest_distant_lively_02` — boucle | `7b818dfe-732f-47da-bcb6-01758b3c7c21` |
|  | `ESM_SNLS_ambience_loop_rain_forest_distant_lively_03` — boucle | `f3676c51-59dc-42cd-a107-7d575e728982` |
|  | `ESM_SNLS_ambience_loop_rain_forest_distant_lively_04` — boucle | `9ea0df7d-b4b4-4b6c-8a22-544e4dcd2368` |

### machines

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_FW_fx_industrial_loop_tunnel_distant_machines_running_hum` — tunnels, machines lointaines | `1e7eb866-7bd3-4937-8a1e-a8632bd43bb3` |
|  | `BRS_Roomtone_Machine_Hum` — salle des machines | `c1998983-ef94-4484-9efe-f3d7e8771611` |
|  | `FactoryLow_SFXB.59` — grave, à découper | `c6c525f6-f155-4f8a-a776-f4a1f9f2c803` |

### interieurs

| | Son | Identifiant Splice |
|---|---|---|
|  | `BarCellar_S08AM.3` — cave, taverne souterraine, à découper | `b6d11abc-a0ee-4387-a6f2-9b964ff57675` |
|  | `RoomTone_BW.61052` — silence d'une pièce fermée | `b0a6a95b-a2e8-4a34-a761-575bc65537c4` |

## Eau — priorité 2

### gouttes

| | Son | Identifiant Splice |
|---|---|---|
|  | `ESM_MVG_fx_water_one_shot_drop2_element_quick_short_reverb` | `6bbd2966-5701-44d4-aa97-9606e9a1fd4f` |
|  | `KSHMR_Water_Drop_03_-__B_` | `34bf4a97-b487-4824-9100-05b1ded3107e` |
| ★ | `CaveWaterDrips_SFXB.25` — 2 min, à découper | `bb309d19-64f4-4bed-ae37-6bdebfc4439e` |
| ★ | `SewerWaterDripsSlow_ZA02.48` — égouts, gouttes lentes | `51860e9b-3f7d-460d-acea-90966a17c2ef` |

### ruisseau

| | Son | Identifiant Splice |
|---|---|---|
|  | `ESM_FG_nature_loop_ambience_creek_1_water_stream_soft_flow` | `64464eeb-f4b2-46c8-b53d-0dfecf86b615` |
|  | `ESM_FG_nature_loop_ambience_creek_2_water_stream_soft_flow` | `470c3f02-3b92-441e-a91c-e36841821fe4` |
| ★ | `EX_West_Yosemite_Cave_Water_Stream_Atmosphere` — rivière en grotte | `fb61e3f7-e55e-414e-a91a-551c16a8fb92` |
|  | `ESM_SNLS_cinematic_fx_ambience_loop_water_quick_flow_ripple_river_liquid_03` | `6bc2490d-d5ac-4b54-96ad-680cb96fc551` |

### cascade

| | Son | Identifiant Splice |
|---|---|---|
|  | `FF_AW_ambience_waterfall` | `7c9d004a-5ee9-4f41-9db0-f1498e119cd9` |
|  | `FF_AW_ambience_waterfall_close` | `43436b67-268a-417a-9c29-235829af0ad5` |
| ★ | `FF_AW_field_rec_small_waterfall_cave` | `6eaf4266-056c-4aa8-be1a-23d19fe86791` |
|  | `FF_MN_ambience_waterfall_small` | `a115d6d8-e1de-4546-b579-b4abc9ce291c` |
| ★ | `WaterfallLargeDist_SFXB.491` — grande cascade lointaine | `9771edb3-d3f2-4b65-bfa5-2aa079bb8f6d` |
|  | `ESM_EMDP1_cinematic_fx_ambience_loop_waterfall_flowing_impact_02` | `c9648839-d8ee-4a17-8ff7-84416d72e707` |
|  | `Waterfall_BW.54239` | `7a690942-cc80-4c92-9465-b16c75a2fb5c` |

### plongeon

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_PG_fx_water_splash_body_hit_human_impact_thunk_wave_drips_01` | `80d5b4f1-da9a-4ac8-a6ee-0659696e34ee` |
|  | `ESM_PG_fx_water_splash_body_hit_human_impact_thunk_wave_drips_02` | `356a4651-aa4e-4bd8-8b93-dfa6a504c70e` |
| ★ | `SplashDivePool_S08WR.96` | `f023bad4-1bbe-4186-8746-81d357903261` |
|  | `ESM_EMWI_FX_impact_water_splash_puddle_bright_slap_punch_06` | `90d8552f-b3b5-4ded-a82d-c6f9c15d41df` |

### sous eau

| | Son | Identifiant Splice |
|---|---|---|
|  | `ESM_FG_nature_loop_ambience_underwater_1_below_water_bubbles_filtered` | `3553f4da-8635-491e-af8d-ee2bf60988d5` |
| ★ | `ESM_PG_cinematic_fx_ambience_loop_underwater_water_air_bubbles_rising_pop_rumble` | `0ae3c5f9-e734-4c6d-aee5-9b20d4680de3` |
|  | `ESM_Ancient_Game_Underwater_Loop_2_Nature_Surreal_Background` | `de15fb69-e83d-41ad-beff-133ede27fc5f` |
| ★ | `ESM_GB_fx_foley_one_shot_toonpop_bubbles_going_underwater_pop_gurgle` | `7a274804-42f4-4281-b16e-e2efdeccff8a` |

### nage

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_PG_fx_water_swimming_ripple_stroke_04` | `bfc27aac-bb0a-4598-8702-86d3cb43a5e1` |
|  | `ESM_PG_fx_water_swimming_ripple_stroke_08` | `c4aa4340-4030-479a-9732-d68933d2561e` |
| ★ | `ESM_PG_fx_water_swimming_ripple_stroke_15` | `b4530391-ee33-4771-ad2e-2e0307f6b94b` |
|  | `ESM_PG_fx_water_swimming_ripple_stroke_29` | `502fc42e-2ddc-4ce9-adf5-bcd4ddbff769` |
|  | `ESM_PG_fx_water_swimming_ripple_stroke_46` | `afe00ff9-2478-43ef-a9e5-2c254fb5135a` |

### bassin

| | Son | Identifiant Splice |
|---|---|---|
|  | `FF_IG_ambience_swimming_pool_long` — bassin souterrain, réverbération | `e7c8f0df-c43b-4c35-9c93-47cb0f7ac98c` |

### egouts

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `Sewer_BW.53861` — égouts, canalisations, à découper | `84967602-2939-4c5d-be30-ebbefd7dcb28` |

## Décor et mécanismes — priorité 2

### vegetation

| | Son | Identifiant Splice |
|---|---|---|
|  | `FoliageMovement_S08FO.1028` | `59fce5bb-61bb-4472-8eb6-91f3e52294c3` |
|  | `FoliageMovement_S011TX.352` | `734207c5-e0fd-41fd-99cf-4083bb79d985` |
| ★ | `FoliageHitBush_SFXB.2331` — buisson frappé | `867b6dbb-194e-425e-87b4-114872cbb7c6` |
|  | `FoliageCrunchMove_SFXB.2329` | `0a03f74d-47de-4168-9279-8de2464c1113` |
|  | `Bushes_and_Brush_Accessories_13` | `a06a2ccb-13b0-4a19-b6bb-63b221b0b0eb` |
|  | `ESM_MU_FX_vegetation_whoosh_vine_growth_long_nature_creak_02_em` — ronces qui poussent | `6d9d3f64-9fb3-4766-9b87-399de042f7b6` |
|  | `SCP_MUSH_field_rec_polypores_fomitopsis` — champignon | `776ba9dc-f68a-448d-bfb5-2cc355084087` |
|  | `SCP_MUSH_field_rec_polypores_reishi_snap` | `d5032549-e651-4b07-94a6-235a334ffa17` |
|  | `ESM_HDS2_Cinematic_FX_foliage_vegetation_whisk_broom_rustles_crack_04` — traverser un buisson | `713ba39a-e554-4b5b-a289-05a80a593929` |
|  | `BranchDrag_BW.60335` — branche traînée | `7360d96e-7731-4d7e-978f-2300c3b34c52` |
|  | `ESM_FG_FX_one_shot_farming_dismantle_wood_cracked_1_tree_log_fall_split` — bois qui éclate | `205077d2-bf31-497f-9677-a915efc732c8` |
|  | `ESM_FG_FX_one_shot_farming_dismantle_wood_cracked_2_tree_log_fall_split` | `1599b486-ae50-4f5a-a032-57a4e54cae60` |

### feu

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_PG_cinematic_fx_ambience_loop_cave_wall_torches_burning_flame_fire_crackle_01` | `90869f24-f4b2-4e73-8ef8-fe1e9ffafbd9` |
|  | `ESM_Builder_Game_Torch_Loop_Fire_Adventure_Camp` | `53d7e4a1-73ea-420a-ba9f-64a8c537a241` |
|  | `FNF_ME_sfx_fire_torch_whoosh_fire` — torche | `512aa8bf-0b46-4998-a8ca-ed1b0a305f73` |
|  | `KSHMR_sok5_fx_fire_match_strike` — allumer une lanterne | `64bf0110-3606-465e-9f20-ba939c4f6325` |
|  | `KSHMR_sok5_fx_fire_snuff` — éteindre | `17408e70-b90e-4d1b-8a07-f413f8cbc955` |
|  | `KSHMR_sok5_fx_fire_campfire` — feu de camp, repos | `5265eb11-6884-43f5-90e8-9734758944d4` |
|  | `MNT_WC_FX_Willow_Creek_One_Ambience_Fire_Crackle` — boucle | `a4b17285-1ab5-4c34-9832-6f06df9ad986` |

### portes

| | Son | Identifiant Splice |
|---|---|---|
|  | `ESM_FG2_FX_..._stone_door_slide_open_gritty_01` | `24fa85ad-a0bb-4527-974c-dcbb226f4f0f` |
|  | `ESM_FG2_FX_..._stone_door_slide_open_gritty_02` | `a33ee371-52cb-4e0d-80b0-edc8874900dc` |
| ★ | `ESM_MVG_fx_door_one_shot_giant_stone_interactive_object_stone_heavy_move_drag` | `315412ec-dab8-452c-92cf-20650f865a9f` |
|  | `ESM_Ancient_Game_Stone_Door_Slide_2_Gear_Open_Slide_Texture` | `968d9930-95bf-4393-ac96-815c651e19b3` |
|  | `StoneDoorClose_BW.13115` | `c3fc6724-ebef-44c2-a38a-e6855fccee56` |
|  | `DoorSecretPassage_S08HO.59` — passage secret | `a743ab2d-4b94-42a2-9002-51ef94ed8b5d` |
| ★ | `ESM_Empire_Game_Door_Stone_Slide_Grind_Long_1` — grande porte, 8,7 s | `23724ff7-188d-4334-af7d-1bc861a9621d` |
|  | `ESM_HG_Cinematic_FX_creak_door_wood_wooden_01` | `1721a6ab-29a0-4166-9468-9c198507af0e` |
|  | `ESM_HG_Cinematic_FX_creak_door_wood_wooden_02` | `2e56617c-7a50-4215-982c-1973dff795ed` |
|  | `BRS_Door_Wood_Worn_Creaks_Open_4` | `e7608e14-0132-44de-960f-d750118db047` |
|  | `BRS_Lock_Door_Old_Key_Moves_Various` — clé, à découper | `ab352af6-315f-4b1a-818c-cd1df83fd3d0` |
|  | `BRS_Lock_Door_Old_Turn_Clicks_Var` — serrure ancienne, à découper | `28736660-1264-4edd-8a86-1d2c8a61acb6` |
|  | `FF_TDVT_foley_doors_metal_latch_unlock_lock_hard` | `beed8c1e-7a28-404c-a71a-b811783398b3` |

### leviers

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_GT_cinematic_fx_mechanical_lever_pull_01` | `1a78aae7-a695-4b58-9c2c-c653b9785548` |
|  | `ESM_GT_cinematic_fx_mechanical_lever_pull_02` | `b23c733d-34e4-4816-a569-3d7cf00ad955` |
|  | `ESM_Fantasy_Game_Material_Wood_Lever_3_Switch` | `1bf65c0e-d84d-4e31-be17-f8c20bc17cad` |
|  | `ESM_SPG_fx_lever_cranks_steamwork_pull_hiss_steam_mechanism_01` — vapeur | `f3f134ac-1a9e-441e-bebc-369621e7b060` |

### mecanismes

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_Ancient_Game_Wood_Wheel_Turn_Loop_Gear_Open_Slide_Texture` — boucle | `143e65a5-2031-4f98-b4b1-ca762a82ad5f` |
|  | `PM_EN_90_Foley_Loop_Pulse_Old_Clocks` | `efb5154c-4fa8-4775-86d6-e1e3f50f9252` |
|  | `ESM_Explainer_Video_Clock_Loop_Antique_Wood_Tick_Tock_Mechanism_1` | `60e2581f-ee3e-4a3e-b22a-f4ced1441126` |
|  | `ESM_PG_fx_foley_ship_captain_wood_wheel_turn_creak_ratchet_01` — roue, manivelle | `eacf6b29-f133-4d8f-807d-ac61f0c608af` |
|  | `ESM_PG_fx_foley_ship_captain_wood_wheel_turn_creak_ratchet_02` | `1b73658a-d6ff-48f7-a580-40c2fa86f3ef` |
|  | `ESM_PG_fx_foley_ship_wood_wheel_turn_move_slide_creak_01` | `9e6e99d2-9c8d-4421-879f-56714f20ebb8` |
|  | `ESM_Empire_Game_Settlement_UI_Wood_Pulley_Rope_Creak_Squeak_Wheel` — poulie | `cec6f4ed-da7b-443d-9a8c-b6008006cd8a` |
| ★ | `ESM_HDLM_fx_foley_click_button_mechanism_latch_push_press_double_07` — bouton, dalle de pression | `3d5011a5-42cf-4553-9433-2b78a4ac4975` |

### ascenseurs

| | Son | Identifiant Splice |
|---|---|---|
|  | `BRS_Lift_Chains_Rattle_Short_1` | `c2b24384-197a-4797-a726-fac320e1604e` |
| ★ | `BRS_Lift_Chains_Rattle_Long` | `5e63fa31-0bff-4d75-9a9a-2100b4d3049b` |
|  | `BRS_Lift_Chain_Rattles_Mvs_Shrt_1` | `1a96ab70-76d4-4f87-a182-853574d27027` |
|  | `ESM_SPG_fx_machine_loop_mechanism_elevators_moving_rattle_02` | `1cfabf86-e9be-4ebc-a09f-b5c1eca635ba` |

### destructible

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_SPG_fx_breakable_stone_rock_hit_solid_fall_crumble_impact_01` | `59a4828b-a1ea-4e33-9486-abee5e35dcc6` |
|  | `ESM_SPG_fx_breakable_stone_rock_hit_solid_fall_crumble_impact_03` | `1907a90a-c4fe-42ba-832c-8b7b3e8cf2e7` |
|  | `ESM_SPG_fx_breakable_stone_rock_hit_solid_fall_crumble_impact_05` | `bb333a94-fe45-45c6-9d2a-a062da36b508` |
|  | `WallImpactDebris_ZA02.552` | `37fefa49-171e-4f78-acbb-91a0ad87442d` |
|  | `SPLC-1419_FX_Oneshot_Impact_Dirt_Crumble` | `2aba2576-0a97-46d1-9c48-18ae800f4ee3` |
|  | `ESM_SPG_fx_breakable_wood_break_metal_drop_smash_01` — caisse | `20853ef6-50d1-4b7a-90ba-c5bfd7672bcb` |
|  | `ESM_SPG_fx_breakable_wood_break_metal_drop_smash_02` | `ea43ee0b-8dca-49c9-9a58-dbac0aba5d8a` |
|  | `ESM_SPG_fx_breakable_wood_break_metal_drop_smash_04` | `a909da65-8dea-4ebf-a510-a9e44a3c17cb` |
|  | `ESM_Ambient_Game_Break_Old_Clay_Pot_1` — jarre | `f8884d14-5eda-481d-9a88-ac09f250dbfa` |
|  | `ESM_Ambient_Game_Break_Old_Clay_Pot_2` | `c278361f-6125-4e56-995c-05aa0176b51e` |
|  | `ESM_FG2_FX_actione_shot_smash_ceramic_shatter_break_01` | `41f9267a-fd76-4b88-a99e-fbd208ef7d25` |
|  | `ESM_QG_Cinematic_FX_magic_shatter_ceramic_break_reward_01` — jarre à trésor | `4ff8d4d7-f0d0-4769-8530-9d03df7b7bab` |
| ★ | `ESM_MG3_fx_foley_pots_smash_ceramic_01a` — jarre brisée | `117fad26-7a05-4f30-9aed-591af7824ce7` |
|  | `ESM_MG3_fx_foley_pots_smash_ceramic_02a` | `f71032ef-b8cb-4bcf-b8e8-c0edba7e1850` |
|  | `ESM_MG3_fx_foley_pots_smash_ceramic_03a` | `93e5cb9a-cd58-4c9b-810b-3a2897b87f2e` |
|  | `ESM_MG3_fx_foley_pots_smash_ceramic_03b` | `5a619153-560a-4c1a-8169-bd797fa6ee6b` |
| ★ | `ESM_Ambient_Game_Break_Wooden_Loot_Crate_1` — caisse | `355db983-e809-4764-a648-5d35a93ffbf1` |
|  | `ESM_Ambient_Game_Break_Wooden_Loot_Crate_2` | `7fb2abc9-519d-43ba-a786-e1fce26bbeed` |
|  | `ESM_Ambient_Game_Break_Wooden_Loot_Crate_3` | `c8e03dfd-8caf-447d-ad35-fb023ddaa18d` |
| ★ | `ESM_GT_cinematic_fx_glass_break_shatter_01_foley` — verre, lanterne brisée | `79e77aff-ad80-4831-8e69-f44711003ef8` |
|  | `ESM_GT_cinematic_fx_glass_break_shatter_03_foley` | `f3423b27-1f87-4fdc-85c6-23bf7cc2591c` |
|  | `ESM_MVG_fx_glass_one_shot_break_element_break_derbris_shattering` | `5fc20687-8ce6-48ae-a96b-03328a85b2a9` |
|  | `ESM_ICAL_FX_impact_ice_break_smash_crate_particles_debris_09` — cristal qui éclate | `f37d85b5-f31f-446e-b472-b1bcec2e5c35` |
|  | `ESM_ICAL_FX_impact_ice_break_smash_crate_particles_debris_11` | `7b87ac06-2c5c-4024-97d9-d7dfb1a6a7d8` |
|  | `CrashWoodDebris_S011IM.117` — débris de bois | `83874767-d3c2-4f30-9e44-05dc13a30bb6` |
|  | `CrashRockDebris_S011IM.72` — débris de roche | `e3370228-0cd7-4a54-a49d-831649e91447` |
|  | `ESM_SPG_fx_breakable_crash_clatter_impact_explosion_metal_07` — objet de métal qui éclate | `4652fb75-2197-4dff-86c1-e2e0ea882b57` |

### pieges

| | Son | Identifiant Splice |
|---|---|---|
|  | `ESM_EMWI_FX_impact_acid_poison_burn_splash_fizzle_sizzle_06` — bassin acide | `c5050de2-936c-420d-9302-c4bfdbb4e393` |
|  | `ESM_EMWI_FX_impact_acid_immediate_bubble_splash_hiss_liquid_sizzle_06` | `aa95ce90-5dc8-424e-b677-915d94ea3e0c` |
| ★ | `ESM_MVG_fx_object_one_shot_interactive_spike_trap_metal_trap_sharp_mechanical` — pointes qui sortent | `41ef4b1b-dcf1-4967-9672-48f779357322` |
| ★ | `ESM_MVG_fx_object_one_shot_interactive_spike_trap_2_metal_trap_sharp_mechanical` | `07c4ef6a-cffe-4c7a-8137-ec3873983074` |

### eboulement

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_EMDP1_fx_foley_loop_earthquake_stone_rumbling_debris_04` | `abf417af-aa1b-4592-9ceb-7eb5afb24da3` |
|  | `ESM_SGAL3_Cinematic_FX_environmental_loop_earthquake_isolated_stone_rubble_rumble` | `01e1453d-c60d-48be-ad31-922e0829523d` |
|  | `ESM_EMWI_FX_impact_earth_immediate_dark_rumble_crash_02` | `3880c9ae-d405-4e46-9f35-9856404399e5` |
|  | `ESM_Empire_Game_..._Earthquake_Nature_Landslide_Ground_Rumble_Destruction` | `e9c43466-f2b5-4f3f-a77e-4da81394a227` |
|  | `SCP_CV_perc_sandstone_glitch_rock_distant_crash` — chute lointaine | `9bb782d2-a8fb-435e-ac83-54769dff048e` |
| ★ | `ESM_AMT_fx_stone_drop_hit_designed_sky_is_falling_rocks_slam_pebbles_rubble_collapse` — effondrement | `0f8be7ea-c402-4d6f-81cd-8845d19fc1d2` |
|  | `ESM_AMT_fx_stone_drop_hit_designed_throwing_stones_quick_rock` | `226b2cac-acfc-4657-9133-cec4e504a516` |
| ★ | `ESM_EMWI_FX_impact_stone_immediate_slate_crash_crumble_tumble_boom_14` — plateforme qui s'effondre | `74022a3f-7e1e-400c-9635-3cfe23d548dc` |

### carillons

| | Son | Identifiant Splice |
|---|---|---|
|  | `MNT_DD_wind_chimes_gentle_dry` | `c66acf34-1cd0-4ddb-9f0a-40b2fc3d93dc` |
|  | `DS_VP_percussion_acoustic_chimes_one_shot_soup` | `47e9052f-e255-4c0c-bbbe-a57c74953eac` |

### cloches

| | Son | Identifiant Splice |
|---|---|---|
|  | `ESM_Empire_Game_Settlement_Alert_Large_Tolling_Bell_Church_Tower_Impact` | `a0aafbeb-2637-4e5e-a115-cf5f325855e5` |
|  | `BULLYFINGER_bell_one_shot_clean_large_brass_bell` | `52176f19-ecfb-492b-8e4c-fb25171061eb` |

### bois

| | Son | Identifiant Splice |
|---|---|---|
|  | `WoodCreak_BW.60472` — plateforme qui craque | `53af027f-7913-447f-8c6c-a71088e1433e` |
|  | `ESM_PG_cinematic_fx_foley_ship_wood_creak_groan_lean_friction_09` — pont suspendu | `4c795457-f2c6-4543-ab6e-f32164b192cb` |
|  | `ESM_PG_cinematic_fx_ship_loop_wood_creak_friction_squeak_spaced_03` — boucle, structure qui grince | `cf118dd9-da53-4a2d-80db-f3e224b4eadb` |
|  | `ESM_PG_cinematic_fx_ship_loop_wood_ambience_creaking_squeak_muffled` — boucle | `4f271658-de95-4bb5-b148-d5e12add0151` |
|  | `ESM_HDS2_Cinematic_FX_pit_cover_lean_creak_crack_116` — plancher qui va céder | `365f87af-d462-44b3-b8ba-d8f46531ba47` |
|  | `RopeStretchSnap_HV.700` — corde qui casse | `65771c4c-370e-4f3d-9f26-4ed03936d3f0` |
|  | `ESM_SPG_fx_scrape_wood_scratch_groan_18` | `db6fd2b4-11a1-4b6c-b49b-75b42e2e803c` |

### acide

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_EMWI_FX_impact_acid_immediate_bubble_splash_hiss_liquid_sizzle_13` — tomber dans l'acide | `170a4356-35fa-49ff-a36e-e2cc9ec9fe7e` |
|  | `ESM_EMWI_FX_whoosh_acid_liquid_bubbling_water_thin_glassy_pops_pitched_06` — bassin qui bouillonne | `05c0aa2c-826b-40b6-a83d-e9ffed98f85c` |
|  | `ESM_EM2_FX_whoosh_toxic_magic_bubbling_ooze_hissing_sludgy_01` | `322d781f-bb8d-48c4-a034-a63bdb4905e1` |
|  | `ESM_EM2_FX_impact_toxic_magic_hissing_rotting_poison_sludge_02` — contamination | `8712d157-5414-452a-9c86-38795e138430` |
|  | `ESM_EM2_FX_impact_toxic_magic_hissing_rotting_poison_sludge_03` | `a0faa03b-6936-4663-8364-6bd070a37e64` |

### chaines

| | Son | Identifiant Splice |
|---|---|---|
|  | `EX_CP_perc_chain_rattle` | `c6a7fccd-2487-463f-b50b-bc5aeecca2c4` |
|  | `EX_CP_perc_chain_rattle_longer` | `7b70915f-4e8e-4d7f-acf1-f64590163c24` |
| ★ | `shs_eerie_fx_metal_rattle_Chains_chime` — chaînes qui tintent, inquiétant | `8b441853-f8bc-462e-90dc-20b5ee985ecb` |
|  | `SPLC-3432_FX_Oneshot_Small_Metal_Chain_Rattle` | `2ccc6692-9d73-4771-b345-783e0206d1c0` |
|  | `perc_metal_chain_wet` — chaîne mouillée | `41df2382-8f9e-430e-916b-9b002a983bcc` |

### vapeur

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `BRS_Steam_Release_Iron_Chuff_Hiss_1` | `c1f2ca7e-daf0-4de1-8300-49d5ad45acae` |
|  | `BRS_Steam_Release_Iron_Chuff_Hard_Hiss` | `f8843261-4293-4697-ae7c-151124b5b941` |
|  | `RKU_ALEPH_TEXTURE_STEAM_VALVE_RELEASE` | `e44c0762-efc3-47e3-acdc-2dbb530e2b52` |
|  | `ESM_MU_FX_mechanical_whoosh_hydrolic_steam_hiss_slide_valve_01` — piston, porte à vapeur | `b2c644de-8656-4d65-9ced-cf5c471c11e3` |
|  | `ESM_MU_FX_mechanical_whoosh_hydrolic_steam_hiss_slide_valve_05` | `03c00d92-a217-4c41-b91f-b0b04e6f2da7` |
|  | `ESM_Liquid_Pipe_Burst_Release_Pressure_Spray_Squirt_Hiss` — conduite qui éclate, à découper | `89cc5699-7b10-4788-ad96-e137a289ca39` |

### cristaux

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `Soundiron_Crystal_Glass_48` — cristal touché | `028919e7-ad6d-4fe8-9d2b-493e8d3c17dc` |
|  | `Soundiron_Crystal_Glass_50` | `a8e9fded-b710-41d1-b671-ddeed3fd4887` |
|  | `FX_unglasses_G3_01_01_01` — verre résonant | `9f932252-a8a8-45d1-bf49-bb8b928dd282` |
|  | `FX_unglasses_G1_01_04_06` | `156056ea-6008-4f3b-a50e-1f4ab0b85bc9` |
|  | `Granular_Glass_Session_2` — cristal qui scintille | `bed71ba2-4c81-4ef8-a586-48ca83192242` |
|  | `SC_BM_marimba_glass_mid_bow_A` — cristal frotté, résonance | `2de5cee5-9480-4fc6-8004-25af65916e5a` |
|  | `PSE_EFV1_FX_One_Shot_Foley_Crystal_Glass_Clink_02` — à découper | `80aff707-cd24-47c2-acc4-8c06b34637ef` |

### wagonnets

| | Son | Identifiant Splice |
|---|---|---|
|  | `MetalCartRoll_BW.60320` — wagonnet de mine | `0b0cc948-98a8-47d6-a348-8292d709c2bb` |
|  | `MetalCartRoll_BW.60319` | `2a893cdb-b9fc-4983-8475-8ed9a0bda1fd` |
|  | `CartRollBy_S08FO.433` | `c8a6ceb0-a535-4471-a3b5-7d3d465dd2ab` |
|  | `WoodCartRoll_S08FO.2866` — charrette du peuple | `e5ce2fc1-64e4-45d2-8bf8-11807d0431c2` |

### passages secrets

| | Son | Identifiant Splice |
|---|---|---|
|  | `ESM_Horror_Game_Door_Stone_Sliding_Open_2_Short_Close_Dry` | `0b64c63a-a652-41d3-8476-b1b86ef301cb` |
| ★ | `ESM_Ambient_Game_Puzzle_Stone_Slide_and_Click_3Tile` — énigme, bloc poussé | `90300a36-3eb7-421a-af24-ff8b87aef4bb` |
|  | `ESM_Wooden_Push_or_Slide_2_Scrape_Heavy_Stone_Large_Ancient` | `d3197c22-ec01-4921-82cf-8ec938a84391` |
|  | `ESM_Wooden_Machine_Slide_Scrape_Heavy_Stone_Large_Ancient` | `c91f8523-ba15-49a7-a48c-fc1fd5426ee2` |
|  | `ESM_EMS_fx_foley_loop_stone_concrete_sliding_05` — boucle, bloc qu'on pousse | `7b2fbadc-082b-4264-9e1d-3c2887cbe39b` |
|  | `ESM_Metal_Grind_Slab_Slide_1_Heavy` — grille de métal | `badabbbb-cf67-4935-88ef-6b465b7b78a3` |

### portes petites

| | Son | Identifiant Splice |
|---|---|---|
|  | `ESM_HG_Cinematic_FX_creak_door_wood_cabinet_03` — petite porte, trappe | `be38f513-168c-4496-a277-74adb2186822` |
|  | `ESM_HG_Cinematic_FX_creak_door_wood_cabinet_crisp_02` | `41acdd7a-4b96-4eb0-b50a-4e39b6173548` |
|  | `ESM_Empire_Game_Door_Open_Apothercery_Cabinet_Movement_1` — porte d'échoppe | `f935a942-163c-4f24-8c6b-94a4a2a24450` |
|  | `ESM_Empire_Game_Door_Open_Apothercery_Cabinet_Movement_5` | `7443f046-d6ad-4212-a2c2-0f54637bdad5` |
| ★ | `FNF_NE_foley_door_small_open_swing_pan_creak_haunted` — petite porte qui grince | `60f71d6d-20fa-409c-8710-0cee4c1a1bf0` |
|  | `DoorOpenHardWood_S011FO.327` — porte de maison | `1831b0f0-254e-4946-ae5a-b7866427a8b5` |
|  | `BRS_Door_Wood_Worn_Creaky_Open_Lite_2` | `1c6667be-e745-4a80-a86b-bc5f4740ab62` |
| ★ | `WoodGateOpen_S08FO.2885` — portillon en bois | `2ccade90-886e-4b26-8ba1-2ea7d573afa8` |
|  | `FF_TDVT_foley_doors_wood_bathroom_close_slam` — fermeture | `dc3c4c29-aa7f-4ff4-a21c-68be894b64c7` |
|  | `BRS_Door_Wood_Worn_Creaky_Close_Slam_2` | `449cd84f-c46f-4dcf-b068-8ee2cc35e1b9` |
|  | `FNF_WW_foley_doors_wood_cellar_creak_hinge_open` — trappe de cave | `f93d54c1-7735-478a-9398-ee5db03f058e` |
|  | `FNF_NE_foley_door_small_open_squeak_quick` | `3e6d76ee-91cf-459f-b555-c30dc70751b3` |
|  | `BRS_Door_Wood_Solid_Op_Med_1` | `eaa3228d-b641-4866-884a-e7cab8ca594d` |

### portes grandes

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `SPLC-0116_FX_Oneshot_Doors_Medieval_Open` — grande porte de temple | `227fa6e5-c343-4276-b726-563ec658013c` |
|  | `FNF_WW_foley_doors_wood_slow_creepy_creak_open_cinematic` — lente, 7 s | `f137aed8-5f47-4630-a4ff-1510b7aca6e3` |
|  | `ESM_Creepy_Game_One_Shot_Door_Wood_Long_Creaky_Squeak_Muffled_Close_Cinematic_1` | `835193ae-2bc5-45b5-8dd0-737d3f45273e` |
| ★ | `ESM_Giant_Metal_Door_Object_or_Gate_Force_Push_Open` — porte géante poussée, 9 s | `3dfb1801-1088-442c-97c1-129ad13b9a32` |
|  | `FF_DDD_foley_doors_wood_castle_shut_hall` — fermeture dans une grande salle | `a91501ba-b7cf-43a1-a48d-97790b72d175` |
| ★ | `BRS_Door_Wood_Heavy_Close_Verb_x2` — deux battants qui se ferment, réverbération | `5d375478-cf85-406a-a9c0-c33865e50031` |
|  | `FNF_WW_foley_doors_wood_creaky_dungeon_close_slam` — porte de cachot | `1f2f7aa7-2ed3-4725-872b-02dd808d33aa` |
|  | `rust2_bunker_door_far_v02_r01` — porte lointaine qui résonne | `c58f7adc-be3a-4dea-9e95-d5adeeab1fa6` |
|  | `rust2_bunker_door_slam_far_v01_r02` — porte qui claque au loin, piège d'arène | `75665e50-d599-4ea8-8d56-a05348f961aa` |
|  | `door_slams_inside_roomfar` — à découper | `3648ca30-fa6f-40c8-99d8-15c7c98b1667` |
|  | `FNF_NE_foley_door_large_push_open_creak` — grande porte poussée | `383e2a06-d911-4703-898f-0daf268f0ff2` |
|  | `FNF_WW_foley_doors_wood_slow_creaky_open_close` | `8b4cd7b4-ecd5-478e-b021-e5bf82b5ff69` |
|  | `FNF_WW_foley_doors_wood_creaky_dungeon_lock_open` — déverrouillage puis ouverture | `d7d94f94-b314-47ef-a31e-7e8dca27b950` |
|  | `FNF_WW_foley_doors_gate_moat_chain_open_close_slam` — pont-levis à chaînes, à découper | `3b1da592-e636-4139-bf3e-1aa0afa547b3` |

### grilles

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_Iron_Gate_Slide_Open_1_Scrape_Screech_Drag_Metal_Heavy` — herse | `4ff5f13c-7d88-4cb3-8516-351987dd7c8d` |
|  | `ESM_Iron_Gate_Metal_Movement_Lock_1_Scrape_Screech_Drag_Heavy` | `224f4a80-5f1e-4139-8ba5-f5aa88743740` |
|  | `shs_eerie_fx_metal_rattle_Courtyard_Door_Gates_open` — grille de cour | `8626f0c5-a159-4643-847c-10c3c0db575c` |
|  | `ESM_SPG_fx_doorwooden_gate_open_geared_metal_spin_01` — porte à engrenages | `3baf4b08-f02f-4c3b-9578-6a82cdb286ea` |
|  | `ESM_SPG_fx_doorwooden_gate_open_geared_metal_spin_04` | `bec6f5ef-bef2-4393-ac2e-6f99d4cb5465` |
|  | `ESM_Ancient_Game_Iron_Metal_Rickety_Slide_Open_2_Organic_Raw` | `c3a2f447-347f-497a-9ebe-c0daa1db59a8` |
|  | `MetalGateOpen_S08FO.1575` — portail métallique, à découper | `eb8f1981-3f4f-4df5-99d4-cf1253229441` |
|  | `GateOpenSlow_S08FO.1122` | `a090a226-3a23-4f3d-b36b-a41a30bc3ed2` |
|  | `FNF_ME_foley_village_cart_gate_open_squeak_grind` — portail de village | `074f1c45-5131-4182-84b9-35a3546b457c` |

### spores

| | Son | Identifiant Splice |
|---|---|---|
|  | `ESM_HG_Cinematic_FX_alert_chest_gas_04` — bouffée de spores | `992972eb-9d54-4759-b77f-02b6f3a8ffab` |
|  | `ESM_Spray_Paint_Pressure_Release_4` — nuage qui s'échappe | `58a1b66a-9918-467a-af26-183427f21d50` |
|  | `ESM_Water_Pump_Canister_Pressure_Pump_1` — champignon qui se gonfle | `c0965fe5-2a47-441a-a6e1-3e8154c8ef04` |

### cailloux

| | Son | Identifiant Splice |
|---|---|---|
|  | `ESM_Fantasy_Game_Crafting_Select_Stone_Rock_Pebble_Hit_Drop` — caillou qui tombe | `1d27ed7d-0204-40d6-ae47-cfe3bf64c477` |
|  | `ESM_Fantasy_Game_Inventory_Material_Stone_Touch_2_Rock_Pebble` | `193a94a2-d0b6-4cd3-9ea4-87d493d19a8b` |
|  | `ESM_Fantasy_Game_Inventory_Material_Stone_Touch_3_Rock_Pebble` | `dd8a6269-a0ec-421d-9fe4-23d9f4d4875b` |
|  | `ESM_Fantasy_Game_Inventory_Material_Stone_Touch_6_Rock_Pebble` | `00245c70-f3ea-4381-8f96-d3588b62b860` |

### vent

| | Son | Identifiant Splice |
|---|---|---|
|  | `ESM_PG_cinematic_fx_ship_loop_cloth_flag_shake_flap` — bannières, tentures, boucle | `cd5ebb09-f1b1-4c5b-b79c-76b262ac13b5` |

### rebonds

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `SpringBoing_S011TX.514` — champignon rebondissant, ressort réaliste | `b2069c09-b214-426f-a0ee-7456e28f3727` |
|  | `FF_CRT_sfx_boing_one_low` — rebond grave | `480282b8-b903-4482-8451-93ccc179c68d` |
|  | `ESM_Mobile_Game_One_Shot_Action_Pogo_Jump_2` — rebond sur un ennemi | `20708268-c833-4800-aabe-7bdf531b4e80` |
|  | `ESM_Springs_3_Mobile_App_Game_FX_Magic_Touch_Movement_Whoosh` | `2d339fac-5292-46a0-96da-b56200c9df2a` |

### lave

| | Son | Identifiant Splice |
|---|---|---|
|  | `ESM_FW_fx_liquid_loop_lava_bubbles_undulating_squelches` — zone chaude, boucle | `d5c5c118-f253-4dc8-a83d-d563234a811b` |
|  | `ESM_EMDP1_fx_foley_loop_lava_bubble_hot_steam_03` | `94c5b7b7-e260-48d4-ac0e-3a41f7b7e6e2` |
|  | `ESM_EM_fx_foley_loop_liquid_lava_stone_rocks_bubbling` | `f39f8b85-4924-4541-a7c2-0ed3d62efa0a` |
|  | `VolcanoLava_BW.59781` — à découper | `b03abfc5-8253-44e2-9dcc-c03c7980a15c` |

## Interface — priorité 1

### navigation

| | Son | Identifiant Splice |
|---|---|---|
|  | `ESM_Ancient_Game_Menu_UI_Click_Accent_Press_Fantasy` | `d2fe8346-cc2f-4c64-9bc4-bc447f3f396f` |
|  | `ESM_Ancient_Game_Menu_UI_Click_2_Metal_Accent_Press_Fantasy` | `d9e95968-10ce-4753-8e8a-2621c7777ece` |
|  | `ESM_Ancient_Game_Menu_UI_Click_3_Metal_Accent_Press_Fantasy` | `4de1a1cc-e640-447c-a1ae-37cb7c2e6fa1` |
|  | `ESM_Kids_Game_Menu_UI_Disappear_02_Selection_Button_Click_Tap` — retour | `351480ff-8ede-4617-a20b-6830ab961698` |
| ★ | `ESM_HCGUI_fx_negative_bass_whoosh` — retour, fermer un menu | `cb123ce4-bed3-4ef7-b785-9eff67d2364c` |
|  | `ESM_HCGUI_fx_negative_back_bass_sweep_quick_whoosh` | `d0015849-8d21-4694-bfb0-815559889d77` |
| ★ | `ESM_Fantasy_Game_Crafting_UI_Tab_Button_4_Click_Switch_Lever_Latch` — changer d'onglet | `433e96a2-5d57-426c-b978-fa1d7af4e8f3` |
| ★ | `ESM_Empire_Game_Menu_User_Interface_UI_Tab_Click_Switch_Wooden_1` — clic bois, remplace 244 | `98f8c28e-9dd4-4b10-81bc-c807b726c1cd` |
| ★ | `ESM_Empire_Game_Menu_User_Interface_UI_Tab_Click_Switch_Wooden_2` — remplace 245 | `174f0333-903d-4c6a-9ffa-e9f809d814a0` |
| ★ | `ESM_Empire_Game_Menu_User_Interface_UI_Select_1_Stone_Rock_Hit_Click` — choix confirmé, pierre | `572df561-8e15-41ff-a73b-3b4fb000f7bb` |

### validation

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_Ambient_Game_Menu_Soft_Wood_Confirm_1` | `664fe932-f212-4a12-9443-6328edc755d2` |
|  | `ESM_Ambient_Game_Menu_Soft_Wood_Confirm_2` | `32c16cde-9493-4b84-939f-12489aeb197e` |
| ★ | `ESM_Ambient_Game_Menu_Percussive_Confirm_1_Wood` | `5176f330-18bc-4927-90fd-08f3c2ab28bb` |
|  | `ESM_Ambient_Game_Menu_Percussive_Confirm_2_Wood_Pause` | `5eadab65-f43d-4d07-86f8-b967264edc81` |

### carte

| | Son | Identifiant Splice |
|---|---|---|
|  | `ESM_Christmas_Present_Open_7_Crumple_Paper` — carte, à adoucir | `ba6d919f-879b-4ac1-84e7-a13d322d3272` |
|  | `ESM_Christmas_Present_Open_2_Crumple_Paper` | `a78d4c50-9917-428f-81c4-8e9f7fe40c49` |
| ★ | `ESM_PG_fx_ui_button_paper_tap_swipe_marker_pen_scratch_01` — marqueur posé sur la carte | `0a16bd4a-4c4e-4d64-a105-09a6aa13fcb6` |
|  | `ESM_PG_fx_ui_button_paper_tap_swipe_marker_pen_scratch_02` | `e1860e26-a63d-452c-a77e-6dfafacb4cfd` |
| ★ | `ESM_MVG_fx_item_one_shot_map_paper_book_scroll_open` — ouvrir la carte, remplace 252 | `94e5fc99-f574-4c87-98e9-4b9370e0a3a1` |
| ★ | `ESM_Empire_Game_Settlement_UI_Open_Paper_Quest_Log_1_UI_Crinkle_Map_Menu` | `08d384a5-32c3-4f7c-a196-3ed1f03c7d06` |

### journal

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_Fantasy_Game_Book_Page_Turn_1_Paper_Library_Ancient` — journal, bestiaire | `21dde5cc-2bab-46df-a9ca-8847902ed6e9` |
|  | `ESM_Fantasy_Game_Book_Page_Turn_2_Paper_Library_Ancient` | `4124c4ef-992f-4bff-88d0-7bd1283b704d` |
|  | `ESM_MVG_fx_item_one_shot_turning_page_paper_book_scroll_open` | `d5590806-d53b-408c-b9a2-1e4e8fc6a90b` |
|  | `ESM_GT_cinematic_fx_paper_turns_page_turn_foley` | `3762659c-231e-44c7-be86-7fe615907c37` |
| ★ | `FNF_ASMR_foley_paper_journal_pages_var` — à découper | `d86d77dd-c95e-40bc-b418-f6d98642ea38` |
| ★ | `ESM_Empire_Game_Profession_Inscription_1_Paper_Writing_Quill` — nouvelle entrée notée | `db5dd456-f854-4291-9b5c-4052313994c7` |
|  | `ESM_Empire_Game_Profession_Inscription_2_Paper_Writing_Quill` | `4c6391c8-b136-4d2e-924c-251d9a9ff423` |

### pause

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_Explainer_Video_One_Shot_Motion_Whoosh_Low_Short_2` — pause | `50a44d64-af10-4a77-b8e9-ab61383c116e` |
|  | `PE-Whoosh_BW.43075` | `ffab8fb5-644a-4d33-91a9-2aa6ae75e051` |

## Objets — priorité 1

### ramassage

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_Magic_Game_Phantom_Wisp_Item_Hit_Fantasy_Pickup` | `58441dd4-2af7-480c-8d62-a26cf8dc49fd` |
|  | `ESM_Fantasy_Game_Item_Pickup_Sword_Spell_Cast_Instant_Hit_Wizard` | `787831aa-6b2a-4083-97d7-ef8a71add1bf` |
|  | `ESM_Fantasy_Game_Item_Pickup_Mace_Spell_Cast_Instant_Hit_Wizard` | `c85d0b37-dbe9-4728-9eb7-0acb3bf4baab` |

### monnaie

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_PG_fx_foley_..._collect_treasure_coins_jingle_ground_grab_01` | `60635891-ede1-454c-8fbb-949f7a0d6712` |
|  | `ESM_PG_fx_foley_..._collect_treasure_coins_jingle_ground_grab_04` | `4eb49692-86f2-4ad8-94e8-a92ee33c21fd` |
|  | `ESM_PG_fx_foley_..._collect_treasure_coins_jingle_ground_grab_06` | `ce121a93-7f1e-47b6-8407-4d0c8fce5124` |
| ★ | `CoinHandJingle_S08FO.690` | `74678fa7-6430-40f3-87aa-390735e58350` |

### coffres

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_Empire_Game_Chest_Open_Wooden_Unlock_Box_Crate_Loot_1` — coffre en bois | `5956e411-8f7f-4d48-92c0-56f08d5f2c0e` |
| ★ | `ESM_SPG_fx_chest_open_treasure_metal_foley_06` | `cdd05f42-c9f5-416e-9a3f-8384ef425c8c` |
|  | `ESM_SPG_fx_chest_open_treasure_metal_foley_08` | `3e5d13ce-7427-449e-8e0f-71a842ab8c28` |
|  | `ESM_SPG_fx_chest_open_treasure_metal_foley_16` | `e0061e7f-1270-4bd0-b8a5-0daadc411e5c` |

### fioles

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_SG_fx_object_interactions_bottle_cork_pop_open_consumable_01` — fiole de remède du père | `189efa91-a9e1-4958-87e7-d56223e0a90e` |
|  | `ESM_Fantasy_Game_Potion_Bottle_Cork_Pop_Accent_Medieval` | `6d28b103-18ee-453f-96a9-c33f8e18b3b8` |
|  | `SPLC-0906_FX_Oneshot_Glass_Bottle_Clink` | `1b385ca5-622e-402a-94d7-bd0601d9a274` |
| ★ | `ESM_PG_fx_glass_clink_bottle_knock_clang_ring_cheers_05` — fioles qui s'entrechoquent, cabinet médical | `5f7e2834-fc62-41a9-b518-e036866ac7de` |
|  | `ESM_SPG_fx_ui_notification_store_potion_purchase_cork_glass_bottle_04` — achat chez un marchand | `b7e83cea-98c0-4099-8843-29a02564b9f2` |

### repos

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_FG2_FX_magic_one_shot_shimmer_legendary_item_found_swell_01` — point de repos, objet rare trouvé | `0f8c524b-7fff-4c89-bbc8-cfa65e418c84` |
| ★ | `ESM_FG2_FX_magic_one_shot_shimmer_weapon_unlock_swell_03` — amélioration du Sépale | `19325e38-a6a2-4699-8c4e-b1faacf5ecbf` |

## Lumière et virus — priorité 1

### ombrelle

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_EM2_FX_whoosh_magic_illuminate_pure_flash_05` — renvoi de lumière | `3636121c-0dbc-4bc2-a093-f53f69e1b402` |
|  | `ESM_EM2_FX_impact_magic_illuminate_pure_flash_03` — éblouissement | `6fb2a979-bb98-4df8-8ad3-4f908ab02817` |
| ★ | `RU_MF_fx_one_shot_anime_glint` — reflet | `c62197a5-c433-4a3c-9687-114b04c50eb1` |
| ★ | `PE-Shimmer_BW.39158` — reflet | `6367104e-9112-4454-934b-8ea13f9b36eb` |
|  | `PE-Shimmer_BW.39117` | `bbdedd4b-7d6f-4974-bd9b-af2fa3be45dd` |

### mystere

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_Fantasy_Game_Organic_Magic_Poof_Buff_Hit_5` — spores, champignon | `f0f22d50-ed79-430d-829c-2334cdec38f3` |
|  | `ESM_HSBK_fx_texture_one_shot_particles_granular_sand_heal_magic_airy_whoosh_f#m` | `c9bdd423-2ade-4bc4-ab27-7b08e98c7807` |
|  | `Cm_Ghost_Choir` — révélation, souvenir du père ; 20 s | `6bce7304-dc02-44ae-b80b-dec1b60fb653` |
| ★ | `ESM_GB_fx_foley_one_shot_magpoof_magic_star_dust_light_sparkles_airy_burst` — lucioles, poussière de lumière | `5d15bdd2-c0a2-4177-adf7-dff2359d2ece` |
|  | `ESM_GB_fx_foley_one_shot_magspel_magic_light_release_02_spark_aura` | `baec0566-ff43-4b3b-a264-68250c9b146c` |

### brulure

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `AcidBurn_BW.11614` — lumière qui brûle une créature | `a2a33922-ab78-4157-9ad9-7dad310b8fa2` |
|  | `AcidBurn_BW.11615` | `c3349037-1b3e-4cb8-9373-b8399a4e45ae` |
| ★ | `AcidBurnVampire_S011HO.2` — créature de l'ombre brûlée | `6312a9ed-388a-4da5-81fc-9ada4a51deed` |
| ★ | `AcidBurnSizzle_S011SF.4` | `7c94f7a5-9501-46e4-bfda-1b213d4adbaf` |
|  | `AcidBurn_BW.11613` | `bf7fd3c9-9da9-4ec8-9841-a776d2b619af` |
|  | `ESM_Horror_Game_Fire_Burn_Sizzle_Flame_Hit_Accent_2_Impact` | `85c31a53-9a87-4e32-82fc-8857c0d1f2de` |

### rayon

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_SGAL3_Cinematic_FX_shimmer_loop_bright_resonance_steady` — rayon de soleil, boucle | `127d8dfa-c978-41f2-82c4-41334a4b8a93` |
| ★ | `PE-Swell_BW.41485` — la lumière monte | `6d25c7f1-2aa3-4a77-aab9-607b9485105f` |

## Capacités futures — priorité 3

### futures

| | Son | Identifiant Splice |
|---|---|---|
|  | `ESM_Card_Game_Action_Push_Wind_02_Magic_Air_Elemental_Spells` — bourrasque | `235b8c30-1695-40e1-ba15-a30648475782` |
|  | `ESM_GB_fx_foley_one_shot_magspel_magic_energy_burst_02_smash_airy_portal` | `1877432b-b636-4196-9d25-f778f1738402` |
|  | `ESM_Fantasy_Airy_Power_Up_2` | `4c9afc39-685d-4117-b048-5cc476d1ec6c` |
|  | `ESM_MMO_Game_Magic_Designed_Air_Projectile_15` | `9e9b9c00-31ce-4eb9-be7a-0ce9102ab388` |

### obtention

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_One_Shot_Apocalyptic_Game_Achievement_Gained_Skill_2` — nouvelle capacité | `a53c237e-76ea-4f8f-9cc9-160fd4dcdb89` |
|  | `ESM_One_Shot_Apocalyptic_Game_Achievement_Achievement_Completed_2` | `cc0f3e90-6997-4abc-9d74-5f1c9ccd0f84` |

## Transitions de zone — priorité 3

### zones

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_Film_Ambient_One_Shot_Deep_Dark_Bass_Transition_Reveal_Whoosh_Hollow_Airy` | `5bf38572-e80e-4298-ad7e-e42a481c2cf0` |
|  | `ESM_MU_FX_metal_whoosh_cinematic_long_reveal_ambient_10_fm` | `a2210247-9a76-443c-af48-03b322ef8e8b` |
|  | `PE-Whoosh_BW.43099` | `f0f7bbc1-78c2-479f-abf7-8cdd74b71d00` |
|  | `ESM_HG_Cinematic_FX_jumpscare_reveal_dark_air_03` — apparition d'un boss | `b71a6362-b5b0-4ee2-9550-c9b2d8397785` |

## Peuple (foules, bafouillage, métiers) — priorité 2

### foule

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_PSCWEA_ambience_people_group_talking_indoor_generic_walla_casual_01` — boucle, salle commune | `65a05aa4-4e73-4e97-9e02-f34546c21aa8` |
|  | `ESM_PSCWEA_ambience_hospital_corridor_walla_muted_voices_01` — étouffé, quartier des malades | `17976d15-606a-4e99-919a-2cc05eed9cc1` |
|  | `ESM_PSCWEA_ambience_hall_waiting_room_vaccination_center_walla` — lien avec le virus | `37e6cef1-96b2-472e-ab15-c395fc02bede` |
|  | `BRS_Crowd_Sickkids_Open_Atrium_Busy` — atrium, enfants | `7e77244a-2562-469f-b56d-4b861329b98f` |
|  | `BRS_Crowd_Women_s_Conf_Lobby_Far_2` — lointain, réverbéré | `3d562ff9-8a1b-4cbc-93bf-15932f8cfa44` |
|  | `BRS_Crowd_Airport_Hallway_1` — couloir, à découper | `59f167b2-281a-4e3e-b792-a11835c4f698` |
|  | `BRS_Crowd_HSchool_Grad_Idle_BG_Band_1` — grande salle, à découper | `653ba09f-5ad6-4509-a770-1917c0906827` |
| ★ | `ItalyMuseumCrowd_SFXB.94` — grande salle de pierre | `388f8916-3d76-43e4-a576-c65d9dfed5c1` |
|  | `CrowdFootsteps_BW.15951` — pas de foule | `652d9a86-6946-410f-8baa-200d1e27f5d4` |
|  | `HumanCrowdMove_S08HU.139` — foule qui se déplace | `5b9932a4-8888-4981-8fe5-a13327ae2e0d` |
|  | `SPLC-6719_FX_Oneshot_Footsteps_Reverberant_Hall` — pas d'un habitant | `16f2643b-2123-40a5-a0c4-1d0dc8500495` |

### marche

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_FX_ambience_loop_medieval_village_kingdom_02` — village souterrain | `6de284ff-c578-4a1d-a02d-976dc488b60a` |
|  | `BRS_Crowd_INT_Market_UK_1` — marché couvert | `984c7936-befa-489b-aea5-92fdd6f17b29` |
|  | `BRS_Crowd_Market_Costa_Rica_Busy_Activity` — marché animé, à découper | `cc3d2f12-6f85-47e8-8686-e3aa8d03d9fe` |
|  | `FranceMarket_SFXB.82` | `a73fa7f1-b4ea-4317-8fa2-f11fe4c815d2` |
|  | `FF_CL_ambience_brick_lane_markets_green` — à découper | `53bc5856-8fbd-487a-bd45-06afa532df13` |

### sanctuaire

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `FF_CL_ambience_inside_st_pauls_blue` — murmures sous voûte | `d5e6c7e3-ed62-4b3f-a56a-34d7d5342d93` |
|  | `FF_CL_ambience_inside_st_pauls_top_gallery` | `7960738b-b0a0-4d06-9b80-d22696cd82f8` |
|  | `FF_EFX_ambience_france_cathedral_interior` | `df7861ba-ca2c-41be-8670-98b5d0acba12` |
|  | `shs_oat_ambience_church_Notre_Damme_inside_Paris_1` — à découper | `ef43d5fc-4f3c-45c3-8cc1-28a8dd7fd9d4` |

### reactions

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `CrowdGasp_BW.61631` — foule surprise | `4173f6a9-5ab0-4065-b212-b86f3ee1aae3` |
|  | `CrowdGasp_BW.61632` | `f25e9311-5afe-4dcf-a39c-bd6501e4bc7b` |
|  | `FF_HN_foley_theatre_crowd_gasp` | `ad08bc7a-7f26-46ef-abfa-d12c09e18556` |
|  | `ESM_TDG_notification_defeated_crowd_walla_disappointed_01` — foule déçue | `07b2851e-3706-49a2-9184-4809ae136beb` |

### bafouillage

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `BRS_Creature_BF_Oodle_Bird_Speak_Phrase_Long_1` — langue non humaine, base du bafouillage | `94587e40-96ac-4fdf-88ff-a571d8fc4e1b` |
|  | `BRS_Creature_BF_Oodle_Bird_Speak_Phrase_Long_2` | `9e52d3ad-1e5b-417f-afbd-b518332da83f` |
|  | `BRS_Creature_BF_Oodle_Bird_Speak_Phrase_Long_3` | `b8a23157-29a9-4eb0-8bd8-7f3bc66212bb` |
| ★ | `BRS_Creature_BF_Oodle_Bird_Speak_Phrase_Short_1` | `d68c3fad-14fe-4e87-9c90-46bd334bd864` |
|  | `BRS_Creature_BF_Oodle_Bird_Speak_Phrase_Short_2` | `3865ce48-d4e9-4e75-8232-1c373c613dae` |
|  | `BRS_Creature_BF_Oodle_Bird_Speak_Phrase_Short_3` | `ede3a3d8-648c-4206-9381-48f27ab429bf` |
|  | `ESM_FG_animal_one_shot_llama_cartoon_chatter_trill_vocalize_chirp_1` — trille courte | `0f4d0861-43e0-437e-a626-030f2dd6be54` |
|  | `BRS_Data_Beep_Fuzzy_Blip` — syllabe synthétique | `f6d766bd-f037-43ab-ad1f-2097a1c6e373` |
|  | `MNT_YTK_ui_chip` — syllabe synthétique | `088c3058-bd1e-44a6-a77f-0fc5b774841c` |
|  | `ESM_HG_Cinematic_FX_ui_retro_muffled_old_tech_05` — syllabe étouffée | `6d3c0308-7d4c-4741-9705-6b0ef8484f3c` |
|  | `GIO_HEAL_kalimba_single_note_C#` — syllabe instrumentale, à transposer | `711755f6-17ac-4b72-a49e-0a62c0f8d564` |
|  | `GIO_HEAL_kalimba_single_note_low_E` | `67162a57-3d5e-4781-b9b6-db0b44d7a788` |
|  | `GIO_HEAL_kalimba_single_note_high_A` | `a782994e-05d8-4f65-8e33-fab1b539b5a3` |
|  | `GIO_HEAL_kalimba_single_note_F#` | `2e44183b-5697-4c88-af03-bd23a303d23b` |
|  | `SC_KTK_strings_kobyz_single_note_short` — syllabe grave, vieillard | `de1ededc-cba3-43d1-ad0c-64ce80f5b9f8` |

### metiers

| | Son | Identifiant Splice |
|---|---|---|
| ★ | `ESM_PG_ambience_loop_island_fort_forging_hits_fire_anvil_blacksmith` — boucle forge | `a816e646-63a3-4f20-ae0f-926ebde58189` |
|  | `ESM_QG_FX_game_actions_anvil_hammer_forge_hit_01` | `17ae6e35-1e58-4317-95e5-eb3c554a5f29` |
|  | `ESM_QG_FX_game_actions_anvil_hammer_forge_hit_03` | `abc4eeae-f218-47ce-a8fe-7353c712835b` |
|  | `ESM_QG_FX_game_actions_anvil_hammer_forge_hit_05` | `2e709c3e-eac8-4d2f-b6ad-3004f65012ac` |
|  | `ESM_Ancient_Game_Blacksmith_Forge_Hammer_Fantasy` — amélioration de l'arme | `c3e47a60-41a2-452d-90af-77271def4dce` |
| ★ | `FF_CA_foley_shop_bell_short_lower` — clochette d'échoppe, marchand | `3e259313-5d74-4e60-b916-3d391fbb736c` |

### masques

| | Son | Identifiant Splice |
|---|---|---|
|  | `GasMaskBreathe_ZA01.315` — souffle derrière un masque, habitants protégés du virus | `7abf63a7-ffc4-48ed-9526-a075cecbd965` |
|  | `GasMaskBreathePanic_ZA01.31` — panique | `1e712f8c-b4f9-4c64-bf63-d3fa63526aeb` |

