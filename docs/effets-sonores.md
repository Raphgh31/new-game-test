# Effets sonores (sélection Splice)

Sélection faite le 7 décembre 2026 dans la bibliothèque Splice, à partir du jeu tel qu'il est sur `main` (locomotion, Sépale mécanique, univers) et de ce qu'il aura sans doute plus tard (créatures, eau, boss, décors). **331 sons**, choisis sur leur description seulement : ils n'ont pas encore été écoutés.

## Avant de télécharger
- **Rien n'est téléchargé.** Chaque téléchargement consomme des crédits Splice ; on attend que Raph ait activé l'essai gratuit.
- Une fois acquis, un son Splice peut servir dans le jeu (licence Splice).
- Ordre de téléchargement si les crédits ne suffisent pas : **priorité 1** (ce qui sert dès maintenant dans l'aperçu jouable), puis **2** (monde et créatures), puis **3** (contenu plus lointain).
- Ranger les fichiers dans `audio/sfx/<famille>/<sous-famille>/`, nom Splice d'origine conservé.
- Écouter ensuite chaque famille et ne garder que le meilleur ; les variantes en surnombre sont voulues (« trop plutôt que pas assez »).

## Contraintes d'univers suivies
- **Le peuple n'a pas de bouche** : aucune voix humaine, aucun brouhaha de foule. Le héros se signale par le souffle, l'étoffe et le corps, pas par des cris.
- Surface végétale et déserte : vent, feuillage, insectes, oiseaux rares. Sous terre : pierre, eau qui goutte, mécanismes, résonance.
- L'ombrelle du père et le Sépale : sons d'étoffe tendue, de baleines, de ressorts et de cliquets, pas de métal d'épée.
- La lumière brûle le virus : grésillements et sifflements plutôt que « magie » brillante.
- Pas de musique déguisée (chœurs, boîtes à musique, montées de synthé).

## Branchement prévu
Le jeu n'a pas encore de système de son. Les signaux existent déjà : `heros.gd` émet `evenement(nom, ou, force)` (« saut », « reception », « reception_lourde », « mur », « saut_mural », « ruee ») et `sepale.gd` émet `son(nom)` (« fermoir », « verrou », « prise_d_air », « estoc », « impact », « touche »). Les pas se déclencheront sur les images de l'animation de marche et de course, en tirant au hasard parmi les variantes de la matière du sol.

Légende : *à découper* = enregistrement long dont on tirera plusieurs sons ; *boucle* = à jouer en continu.

## Sommaire

| Famille | Priorité | Sons |
|---|---|---|
| Héros (locomotion, vie) | 1 | 73 |
| Sépale mécanique (arme, ombrelle) | 1 | 46 |
| Créatures et animaux | 2 | 60 |
| Boss | 3 | 12 |
| Ambiances (boucles) | 2 | 32 |
| Eau | 2 | 18 |
| Décor et mécanismes | 2 | 55 |
| Interface | 1 | 10 |
| Objets | 1 | 7 |
| Lumière et virus | 1 | 10 |
| Capacités futures | 3 | 4 |
| Transitions de zone | 3 | 4 |

## Héros (locomotion, vie) — priorité 1

### pas pierre

| Son | Identifiant Splice |
|---|---|
| `ESM_Fantasy_Game_Footstep_Stone_Light_A` | `4e209599-b589-4784-af25-92f5f40dce34` |
| `ESM_Fantasy_Game_Footstep_Stone_Light_B` | `0d8eb541-1579-4a85-bcfa-e37326179405` |
| `ESM_Fantasy_Game_Footstep_Stone_Light_C` | `87733346-d5ae-41a8-bbb4-228858be0a1a` |
| `ESM_Fantasy_Game_Footstep_Stone_Light_D` | `19c025d6-c5f6-44f2-aa25-6a88dd116527` |
| `ESM_Fantasy_Game_Footstep_Stone_Light_E` | `e7d019fc-c00a-47ba-aae8-42ed2f07e2c5` |
| `ESM_Fantasy_Game_Footstep_Stone_Light_F` | `4a6d3fb2-0229-498e-a8a2-89fcbcde354c` |
| `ESM_Fantasy_Game_Footstep_Stone_Light_G` | `47a8c18b-82fd-497c-92dc-d3df52db7b59` |
| `ESM_Fantasy_Game_Footstep_Stone_Light_H` | `c747d9ad-3e5b-4a06-a0aa-406c34ee4e1f` |
| `ESM_Fantasy_Game_Footstep_Stone_Light_I` | `7d6aeda1-70c8-44c5-a87a-d4dd914f54fd` |
| `ESM_Fantasy_Game_Footstep_Stone_Light_J` | `02bbefb8-b812-4ecd-84dd-d9d4ee3ea535` |

### pas herbe

| Son | Identifiant Splice |
|---|---|
| `FF_SFXT_foley_footsteps_grass_leaves` — 18 s, à découper | `05d9edfc-8d56-4af1-bc66-4e49a6a49c6c` |
| `BRS_Footsteps_Walk_Grass_Leaves_Wet` — 36 s, à découper | `d157f38c-103a-4eb3-af46-a3f52e9a8cce` |

### pas terre

| Son | Identifiant Splice |
|---|---|
| `ESM_SG_fx_footsteps_dirt_boot_gravel_01` | `eddd289f-ebc2-45b2-929d-b1f04bd552c3` |
| `ESM_SG_fx_footsteps_dirt_boot_gravel_02` | `b000f20e-1a23-4ee6-854f-afd198affb58` |
| `ESM_SG_fx_footsteps_dirt_boot_gravel_03` | `adeec7d9-778f-425b-887c-42b5f8715358` |
| `ESM_SG_fx_footsteps_dirt_boot_gravel_04` | `06c781b8-782a-4b5d-bcc3-775c5a04a221` |
| `ESM_SG_fx_footsteps_dirt_boot_gravel_05` | `b2606c95-08c9-417a-bd02-31922fcdb2f2` |
| `ESM_SG_fx_footsteps_dirt_run_boot_gravel_01` | `a0f003df-f893-4cc5-a5fa-ae78406f4609` |
| `ESM_SG_fx_footsteps_dirt_run_boot_gravel_04` | `5bf0db32-b5d2-4d2e-baa6-abb780f0dbf2` |

### pas eau

| Son | Identifiant Splice |
|---|---|
| `ESM_DGF_..._puddle_walk_light_impact_splash_small_07` | `6b66591d-be11-4a66-9021-163080cb75a9` |
| `ESM_DGF_..._puddle_walk_light_impact_splash_small_08` | `ea8a514f-7c00-4f0c-aeb6-a0ca6fe67112` |
| `ESM_DGF_..._puddle_walk_light_impact_splash_small_09` | `e6856fb2-c346-4fa5-948b-abff6b8e1cfd` |
| `ESM_DGF_..._puddle_run_light_impact_splash_small_08` | `2944e291-2b04-4efb-84dc-55c49dee61d0` |
| `ESM_DGF_..._puddle_run_light_impact_splash_small_13` | `c78b2504-eb4b-4f2d-948a-4e4668de6451` |
| `ESM_DGF_..._shallow_walk_puddle_splash_surface_wet_01` | `a3ee8a8b-9780-4501-8685-9a2ac68118f8` |
| `ESM_DGF_..._shallow_walk_puddle_splash_surface_wet_09` | `dae1957b-74cb-4505-b5d9-30fe290600a2` |

### pas bois

| Son | Identifiant Splice |
|---|---|
| `FootstepsWood_BW.8245` | `090649a4-258b-4089-bcc6-1d562299a873` |
| `FootstepsBoardwalk_BW.7344` | `b5241396-fa98-4275-9f37-7361496870f7` |
| `FootstepsBridge_BW.8284` — pont, 5,6 s | `ad94a282-efae-408a-92f3-b50537e551f7` |
| `FootstepsWood_BW.8374` — 4,7 s, à découper | `edccac51-073e-4472-85d1-d9adb2666992` |

### cape

| Son | Identifiant Splice |
|---|---|
| `ESM_MU_FX_foley_cloth_whoosh_organic_basic_small_quick_swoosh_13` | `8f888f87-188c-4069-9306-4838850aecb4` |
| `ESM_SG_fx_foley_cloth_flap_thump_slide_swing_air_fast_02` | `27d5ddf6-b12d-4dd0-8b9b-7216562de6a9` |
| `ESM_MU_FX_foley_cloth_whoosh_dash_medium_movement_rustling_jump_01` | `31b86748-f1a8-49e3-981d-913ac91c888f` |
| `ESM_MU_FX_foley_cloth_whoosh_dash_medium_movement_rustling_jump_07` | `67b43f69-54bf-47fd-8edf-2082b7a5b59c` |
| `ESM_CH_fx_hit_cloth_leather_canvas_tail_rustle_02` | `5cdcd636-8030-441b-bb43-5bdf8a295c61` |

### ruee — `evenement("ruee")`

| Son | Identifiant Splice |
|---|---|
| `ESM_MVG_fx_movement_one_shot_quick_dash_cloak_armed_whoosh_hard_quick` | `01307091-c57e-4158-bbd0-7725ee8067cf` |
| `ESM_MU_FX_foley_cloth_whoosh_dash_long_movement_rustling_flapping_05` | `8f00c17d-2aa4-4c28-a916-e2b7c7e24751` |
| `ESM_MVG_fx_movement_one_shot_medium_dash_cloak_armed_whoosh_hard` | `de672191-dd8f-4f8a-99e5-fa6f47ff5b07` |
| `WhipMovementFast_BWFX.4758` | `b5c86a91-6ebd-48c1-9f10-4e8624ee4d72` |
| `ESM_Fast_Airy_Whoosh` | `838c31cc-1c7a-4f6d-88ed-8206d82e592e` |
| `ESM_AG_Cinematic_FX_movement_one_shot_fast_dash_leaves_shuffling_07` | `378fe827-1de0-48a0-8a57-d2eed46245f7` |

### saut — `evenement("saut")`

| Son | Identifiant Splice |
|---|---|
| `ESM_Subtle_Jump_Airy_Whoosh_Pass_By` | `e2addfe3-831c-4d0b-b99f-25598e08a8af` |
| `ESM_Light_Airy_Whoosh_1` | `e4309395-64f8-4dff-a876-1d046eb6aa64` |
| `ESM_FG2_FX_footsteps_one_shot_jump_designed_character_playful_04` | `36d205ac-0a19-436a-b997-d4b7034b7f3d` |
| `ESM_Jump_and_Land_2` | `3cf00c19-dc38-4329-868d-9c08fea3256e` |

### reception — `evenement("reception")`

| Son | Identifiant Splice |
|---|---|
| `ESM_ICAL_FX_movement_footstep_ice_jump_impact_land_debris_01` — glace/éboulis | `1dd8e5b5-3d0b-46a3-892b-84d6bcdbda70` |
| `ESM_ICAL_FX_movement_footstep_ice_jump_impact_land_debris_03` | `cfc8018b-6fa8-47f9-9a74-54f1249cda5e` |
| `ESM_ICAL_FX_movement_footstep_ice_jump_impact_land_crunch_02` | `daed3e2a-fe5d-49ce-8893-817d16cba534` |

### reception lourde — `evenement("reception_lourde")`

| Son | Identifiant Splice |
|---|---|
| `DirtHitHeavy_SFXB.2316` | `867ce228-53ec-45be-b326-9bbbb99f408a` |
| `BodyFallDirt_BW.11725` | `40e21c38-d60e-4633-b6bf-f263784b1f68` |
| `ESM_PG_cinematic_fx_weapons_warefare_bodyfall_crunch_hit_drop_07` | `4b66441a-bf79-4425-a228-a259753f7166` |
| `ESM_Fighting_Game_..._Body_Fall_Land_Knockdown_Impact_Downed_Drop_Quick_01` | `ce55cc6a-320a-4a22-a46d-6e31c4238640` |

### glissade murale — `evenement("mur")` (boucle tant que la glissade dure)

| Son | Identifiant Splice |
|---|---|
| `RockSlateMovement_S08FO.2_3` | `8d208e79-b8a3-44c4-9d2c-f6e273cd135b` |
| `RockSlateMovement_S08FO.2_4` | `49900413-f96b-4c18-954c-6d8ea83a72fc` |
| `ESM_TDG_FX_tower_one_shot_deploy_friction_slide_shale_clatter_drag_impact_02` | `b15cb947-7996-4e80-93cf-eff944306113` |

### derapage

| Son | Identifiant Splice |
|---|---|
| `FF_EFX_foley_running_track_skid` | `b2ca65bc-7a52-433d-8db6-5e1ea409fdcd` |
| `FF_EFX_foley_running_track_slide` | `1f3b8150-2be7-46b6-8671-2e963cb6e8b5` |
| `BRS_Feet_Runners_Concrete_Slide_Fast` | `7f9f95b4-a752-4891-abc8-a989bc60702a` |
| `FF_HN_foley_footsteps_skid_concrete` | `a54d72ae-2c16-4f6e-85be-e47391a4f340` |

### mort

| Son | Identifiant Splice |
|---|---|
| `ESM_Ambient_Game_Negative_Electro_Death_1_Bad_GameOver_Enemy_Ghost` | `ccbc1894-05eb-4647-9f0c-81f1abe52318` |
| `ESM_Ambient_Game_Negative_Bad_Ghost_Touch_1_Death` | `3b06f45b-30a3-452d-a3e6-b543806c1db7` |
| `FNF_MTT_fx_hit_downer_filtered_low_slow_down` — ralenti, 5 s | `2b991b3e-f46b-4189-9a75-a5e7ee319cea` |
| `FNF_MTT_fx_hit_washed_deep_double_tail` | `8fe97bb6-cebb-420e-8c24-4808b7efb52d` |

### soin

| Son | Identifiant Splice |
|---|---|
| `ESM_AG_Cinematic_FX_magic_one_shot_spell_shimmer_cast_heal_health_swell_rise_02` | `e4515df7-02ec-47e3-b06f-f0951439e2e9` |
| `ESM_AG_Cinematic_FX_magic_one_shot_spell_shimmer_cast_heal_health_swell_rise_04` | `803190d7-85c8-4c8a-a06c-8c95d9cf2e73` |
| `ESM_GB_fx_foley_one_shot_magspel_magic_light_release_01_anime_spark_aura` | `b0ab235c-27de-467e-abc6-f63d326b3da1` |
| `ESM_Ancient_Game_Soft_Magic_Poof_Shing_1` | `6ac37f51-f19c-49a7-b51d-1d0f58d6009a` |

### degats

| Son | Identifiant Splice |
|---|---|
| `ESM_Fighting_Game_..._Combat_Hits_Punch_Bone_Break_Impact_01` | `ffa12597-39ff-4640-92a2-397ca6349c15` |
| `ESM_Fighting_Game_..._Combat_Hits_Punch_Bone_Break_Impact_03` | `91771711-933d-4cc0-b602-2905f3088b13` |
| `ESM_Fighting_Game_..._Attack_Punch_Impact_Wood_Body_Death_Body_Hit_Die` | `4f36047c-38be-414c-b5b6-793b51a13537` |
| `FNF_MTT_fx_hit_hard_quick_hybrid_future` — coup grave, à couper court | `f2ca6174-5bff-4674-8f4c-73cf0c211238` |

### vie basse

| Son | Identifiant Splice |
|---|---|
| `MNT_HBT_Heartbeat_Slow_Down_Event` | `28a998e4-656c-4fb3-ac24-4295d9db5365` |
| `FNF_ISD_fx_bathroom_door_heartbeat` | `3e241892-c79b-49dc-9817-4942d01c749d` |

## Sépale mécanique (arme, ombrelle) — priorité 1

### ouverture

| Son | Identifiant Splice |
|---|---|
| `BRS_Umbrella_Sml_Open_1` | `f11d7fad-de56-4be4-8db5-733e0f2c2ca9` |
| `BRS_Umbrella_Sml_Open_2` | `d0b24b97-7ad1-4fd6-802e-f912245b0627` |
| `BRS_Umbrella_Sml_Open_3` | `5c5397a0-96d9-4d76-b899-6e2e8c90e3b6` |
| `BRS_Umbrella_Sml_Open_4` | `24edc678-fddb-41dd-8e95-f401b401d249` |
| `BRS_Umbrella_Sml_Open_6` | `0cc06a3c-1864-40a6-8383-3f95e377d437` |
| `BRS_Umbrella_Med_Open_07` | `c2b5c7b3-6f14-404c-8c9e-b39d3f09b98f` |
| `BRS_Umbrella_Med_Open_10` | `594a9e12-ee64-46b1-a088-5d9f55c60c5c` |

### fermeture

| Son | Identifiant Splice |
|---|---|
| `UmbrellaClose_SFXB.1927` | `b1e4f21e-6cb2-4467-865f-8adbf2a974ef` |

### fermoir — `son("fermoir")`

| Son | Identifiant Splice |
|---|---|
| `ESM_Light_Metal_Latch_Click_Small_Metallic_Mechanism` | `20996e5b-f653-4b72-bec1-a757175b34ae` |
| `ESM_HDLM_fx_foley_click_basic_mechanism_latch_lock_light_motion_muted_04` | `01865715-c1df-4fcd-9896-1f43177de351` |
| `ESM_HDLM_fx_foley_click_basic_mechanism_latch_lock_light_motion_muted_07` | `c4e8b684-0d39-4888-b469-d07aba185dd4` |
| `ESM_HDLM_fx_foley_click_basic_mechanism_latch_lock_light_motion_press_12` | `3b7b1d91-c109-4c76-a905-517bce63ec10` |
| `ESM_HDLM_fx_foley_click_basic_mechanism_latch_lock_light_motion_release_15` | `07ae0c87-2af3-4ca7-8e52-52cce40f2d7c` |

### verrou — `son("verrou")`

| Son | Identifiant Splice |
|---|---|
| `ESM_QG_FX_secret_mechanisms_ring_latch_metal_click_01` | `201f725f-6653-43d4-b506-ff91a8870817` |
| `ESM_QG_FX_secret_mechanisms_ring_latch_metal_click_02` | `eadc79a8-8d20-4130-a11e-8d4fef30a89a` |
| `ESM_QG_FX_secret_mechanisms_lock_latch_metal_turn` | `a54aafdf-365d-41f7-8a30-7c3bd7ee3f54` |

### estoc — `son("estoc")`

| Son | Identifiant Splice |
|---|---|
| `ESM_FG2_FX_combat_one_shot_sword_whoosh_metal_swing_5` | `99f2fa6c-d22f-4a41-83e1-59b8564647a0` |
| `ESM_PG_cinematic_fx_weapons_warefare_melee_sword_cloth_combat_whoosh_01` | `35314ab6-5d32-4d99-b2b5-c7461b59a15d` |
| `ESM_Dry_Sword_Swing` | `1d4caee9-70ce-4f01-8d1d-cbca4023c146` |
| `ESM_MVG_fx_weapon_one_shot_bat_quick_swing_1_basic_short_light_swing` | `7abd4baa-2329-418d-bca4-b0d729fc35bd` |
| `SwordFightRapier_BW.59149` — rapière, 2,8 s, à découper | `b422e92d-78b1-4aa1-8369-b444416d5e5a` |

### touche chair — `son("touche")`

| Son | Identifiant Splice |
|---|---|
| `ESM_AG_Cinematic_FX_combat_one_shot_impact_sword_hit_clatter_weapon_stab_01` | `460f2827-b70a-47d5-b43a-40505e62d23b` |
| `ESM_AG_Cinematic_FX_combat_one_shot_impact_sword_hit_clatter_weapon_stab_02` | `fa44e397-115f-47c3-838a-c95f050f8dcf` |
| `ESM_AG_Cinematic_FX_combat_one_shot_impact_sword_hit_clatter_weapon_stab_03` | `0acf1fd7-3332-4ca5-a263-ee0900ac1092` |
| `ESM_Fighting_Game_..._Quick_Stab_Gore_Blood_Spear_Dagger_Sword_Impact` | `6ac2324f-526d-476e-b3cf-87e9170c185d` |
| `ESM_Blood_Spill__7_Hit_Wet_Juicy_Splatter_Sword_Impact` — créature molle | `570456dc-e7b3-43f8-8d3c-f7fb99828059` |

### touche pierre — `son("impact")`

| Son | Identifiant Splice |
|---|---|
| `SwordImpactRock_BW.59333` | `b0dacd04-5a81-47d5-8cdf-587cd96bf0ad` |
| `SwordImpactRock_BW.59334` | `5515e1f4-da20-453d-9d49-f70b490ff5c2` |
| `ESM_PG_..._sword_iron_slash_metal_strike_stone_impact_02` | `8b0c0e3d-791d-42aa-94de-e396e72efe76` |
| `ESM_PG_..._sword_iron_slash_metal_strike_stone_impact_05` | `06f4eee1-822a-42a1-86bf-080ae37de9d8` |

### parade

| Son | Identifiant Splice |
|---|---|
| `ESM_Ancient_Game_Metal_Sword_Parry_or_Block_Hit_11_Organic_Raw` | `0df65bcc-9d4c-4bb7-b664-dd3aac248ab2` |
| `ESM_TDG_FX_melee_one_shot_combat_sword_impact_hit_ring_parry_tap_01` | `bf5e23c2-489e-46e4-b247-020782ec76f8` |
| `ESM_PG_..._sword_blade_parry_strike_metal_impact_iron_03` | `2ad046e2-d126-4321-9cc4-81e4fe7ffa8f` |
| `ESM_MVG_fx_weapon_one_shot_heavy_parry_metal_parry_clicky_short_conflict_heavy` | `70fa87aa-a4e4-475f-ba22-01fdebeb4be7` |

### parade parfaite

| Son | Identifiant Splice |
|---|---|
| `ESM_Fighting_Game_..._Shield_Block_Short_Ringing_Impact_Metal_Magic_01` | `b8e38bae-29cb-47cc-a312-c9ede9ec3c51` |
| `ESM_Fighting_Game_..._Shield_Block_Short_Ringing_Impact_Metal_Magic_02` | `06742069-9905-4fb5-90bb-cde314ec7653` |
| `ESM_Fighting_Game_..._Shield_Block_Long_Ringing_Impact_Metal_Magic_01` | `7792990e-7c52-43fa-83cd-96d8ce31f113` |

### plongeante

| Son | Identifiant Splice |
|---|---|
| `ESM_Fighting_Game_..._Attack_Ground_Body_Slam_Hit_Fuzzy_Big_Smack_Drop_01` | `66ff86cf-7050-4725-9a1d-5194202782ee` |
| `ESM_MMO_Game_Magic_Designed_Earth_Impact_06` | `f2609cae-d7af-4a3d-a905-442d8d266eb1` |

### planage

| Son | Identifiant Splice |
|---|---|
| `ESM_PG_fx_foley_cloth_flag_shake_flap_fabric_01` — prise d'air | `1c82c0fb-b8eb-4877-a5aa-a2ec9350609f` |
| `ESM_PG_fx_foley_cloth_flag_shake_flap_fabric_02` | `8e66828e-9b7b-462a-b477-76f0b9e34be6` |
| `ESM_PG_fx_foley_cloth_whip_shake_flap_handling_fabric_04` | `7c6238d2-d6d5-41d6-beb8-a654a87af700` |
| `ESM_PG_fx_foley_cloth_whip_shake_flap_handling_fabric_06` | `a32f0bde-03d0-420c-86d8-afdb6b67798d` |

### planage boucle

| Son | Identifiant Splice |
|---|---|
| `ESM_SNLS_cinematic_fx_ambience_loop_wind_full_continuous_air_01` | `13d833c2-3086-487b-9cae-ef3295979968` |
| `ESM_FG_room_tone_loop_wind_steady_air_flow_ext_1` | `ab4edd6e-fff2-44c7-b5e4-90e047ee8df0` |

### courant air — `son("prise_d_air")`

| Son | Identifiant Splice |
|---|---|
| `ESM_SNLS_cinematic_fx_ambience_loop_wind_constricted_flow_turbulent_02` | `63001bc1-4a80-4ff5-991e-effbae1202c5` |

## Créatures et animaux — priorité 2

### petites

| Son | Identifiant Splice |
|---|---|
| `MonsterSmallFurry_SFXB.1444` | `00bdd21c-a285-4d4a-9a17-1b71f9dd8c1e` |
| `AlienChirpCritter_SFXB.3501` | `7bcbec51-9ace-469d-b3fd-b740fb1985fe` |
| `ESM_Ocean_Game_One_Shot_Creature_Small_Vocalization_07` | `4461cf81-9d92-4264-bf33-5df9eec1b692` |
| `ESM_Ocean_Game_One_Shot_Creature_Small_Vocalization_10` | `1ad2fe8d-61fa-498b-9ab1-f3f8867e2864` |
| `ESM_Ocean_Game_One_Shot_Creature_Small_Vocalization_15` | `ed1d4d4f-4658-4e11-ae14-b96dc866d74d` |
| `ESM_FG2_Vocals_creatures_one_shot_charming_01` — créature amicale | `d42641cf-0a30-44d1-9102-55ff10b06210` |
| `jh2_fx_nature_alarmed` — animal effrayé | `5a14f8af-8255-4137-80c3-9e7b3f380ea6` |

### chauves souris

| Son | Identifiant Splice |
|---|---|
| `ESM_HG_Cinematic_FX_creature_animal_bats_squeak_07` | `6715ed7c-4395-408d-8967-c340950b9a1d` |
| `ESM_HG_Cinematic_FX_creature_animal_bats_squeak_08` | `5ab9912e-f8b4-4ba1-bfb8-f33e111b0069` |
| `ESM_HG_Cinematic_FX_creature_animal_bats_wing_flapping_01` | `7c0c6e5b-96e7-473d-bfe9-35734a8e99a2` |
| `ESM_HG_Cinematic_FX_creature_animal_bats_wing_flapping_04` | `d5c20163-d795-434d-a926-c55d0e8a5741` |
| `ESM_HG_Cinematic_FX_creature_animal_bats_wing_flaps_04` | `3a858fca-dbb7-4208-8c3c-c37df30cfe3b` |
| `ESM_HG_Cinematic_FX_creature_animal_bats_wing_flutter_06` | `71ff548c-2e2a-4a9a-9885-63257ff0cc20` |

### moyennes

| Son | Identifiant Splice |
|---|---|
| `ESM_One_Shot_Vocal_Balor_Monster_Growl_Supernatural_Creature_Deep_Gurgle` | `a52bf3ef-1756-4835-81a9-a9d2304328e5` |
| `ESM_Deep_Cinematic_Monster_Growl_4_Creature_Gurgle_Groan` | `9b6add97-ec6c-4a76-9078-4da8fcf59705` |
| `ESM_FG2_Vocals_creatures_one_shot_magic_orc_growls_01` | `17ac48ed-9a92-4f56-922f-51e6a7975664` |
| `ESM_FG2_Vocals_creatures_one_shot_magic_orc_growls_02` | `b92c9830-53e0-44c9-a71d-3ef4df2f73f1` |
| `ESM_HC3_cinematic_fx_voice_sewer_dweller_pain_breathy_throaty_roar` — douleur | `4d0602e6-8e35-4900-80bc-4e25b118febb` |

### insectes

| Son | Identifiant Splice |
|---|---|
| `InsectBugMovement_S08AN.148` | `76613f7e-b843-44a0-a995-5059189f90cd` |
| `InsectWalkMove_BU01.461` | `cd583fa7-f73a-468f-8851-957f31e1b625` |
| `InsectMoveClick_BU01.274` | `af002e4d-688d-4780-ae62-1baa09d73ae0` |
| `InsectMoveClick_BU01.275` | `2dd0449b-7ef8-4b86-a0c4-be35b412f78e` |
| `InsectMoveClick_BU01.278` | `8dc2b9e9-b10c-4c58-a10f-861738ff279b` |
| `InsectMoveWet_BU01.325` | `a645b28a-f477-4231-8f09-868395d563ed` |
| `InsectMoveSlimy_BU01.308` | `9b5775c6-44eb-42b6-b566-b47cbd51b3ec` |
| `MillipedeWalk_BU01.547` — mille-pattes | `fa0e6f54-3f49-4198-8ac9-3929cf66b38d` |

### araignees

| Son | Identifiant Splice |
|---|---|
| `SpiderWalk_BU01.611` | `d3992710-51d2-41cc-950c-0b154e4a36fc` |
| `SpiderHiss_SFXB.329` | `cf20d7d2-a12e-40bc-a762-dafac1a9d5d1` |
| `SpiderBiteFang_BU01.593` | `469eed22-2951-4d51-9e4a-c4702295177a` |
| `SpiderWebShoot_BU01.618` — projectile de toile | `4640c455-39d2-43c9-b287-27e6c9c5ecb3` |
| `SpiderDaddyLong_BU01.598` | `745ae5af-4b12-4c3d-b40d-bfe52b0e6186` |

### limaces

| Son | Identifiant Splice |
|---|---|
| `SlugCrawlMove_BU01.585` | `7713aa69-24a7-4968-9c10-bac8ddeff136` |
| `WormCrawl_BU01.669` | `81c6b6bd-e72a-42cd-90a2-0dd7a3d08817` |
| `ESM_DGF_fx_foley_footstep_slime_small_run_bubbles_bounce_light_12` | `c3813638-d830-40b1-851c-f0cdaabd6f5d` |
| `ESM_DGF_fx_foley_footstep_slime_monster_walk_slow_rev_wet_goo_07` | `1c55e748-d7df-4f07-bfb7-c8ec355e4794` |
| `ESM_DGF_fx_foley_footstep_slime_monster_run_fast_goo_squeeze_13` | `63e24867-781a-47bc-896c-be3fa3ecd635` |

### volants

| Son | Identifiant Splice |
|---|---|
| `SPLC-3930_FX_Oneshot_Birds_Hawk_Wings_Flap_Flutter` | `167ffa09-b221-4dea-abe2-e30da7f84d25` |
| `ESM_One_Shot_Vocal_Roc_Monster_Wing_Flap_and_Shuffle` — grandes ailes | `ccd7271d-4a82-4e24-a9cb-67d8d1dcd5bb` |
| `ESM_One_Shot_Vocal_Harpy_Monster_Wings_2` | `312e5883-fc0e-4142-8ab3-62d75fedcce2` |

### morts

| Son | Identifiant Splice |
|---|---|
| `ESM_One_Shot_Vocal_Spider_Queen_Monster_Death_3_Insect_Bug_Screech` | `a0d91d19-665b-407c-afae-558628850e29` |
| `ESM_SFSG_cinematic_fx_science_fiction_creature_monster_death` | `5f381fb6-659d-42d9-a935-d1bc088c7428` |
| `ESM_HC3_cinematic_fx_voice_mutant_growth_death_throaty_and_squishy` | `0d37344f-0a70-4962-a528-ad778ebfe8f3` |
| `ESM_Oneshot_Alien_Game_Vocal_Alien_Insectoid_Death_3` | `ef2a19d6-95cb-4aa2-a81a-03a77879af30` |
| `ESM_HC4_Cinematic_FX_insectoid_creature_death_struggled_drop_02_2` | `745f6844-6b29-4df7-9138-72d699f25fd6` |
| `ESM_One_Shot_Vocal_Basilisk_Monster_Death_2_Lizard_Reptile` | `c55bc754-d5b5-44f2-ae5e-ce41bded3665` |

### grenouilles

| Son | Identifiant Splice |
|---|---|
| `ESM_GT_cinematic_fx_animals_frog_croak_01_foley` | `0d14cc96-6a60-43b3-b486-099ea953fd2c` |
| `ESM_GT_cinematic_fx_animals_frog_croak_02_foley` | `67468b9d-6c13-497f-8628-b327460779e7` |
| `ESM_GT_cinematic_fx_animals_frog_croak_05_foley` | `4113959e-c26a-40b0-a1f1-6854f57f73c7` |
| `SPLC-5106_FX_Oneshot_Animal_Frog_Croaks_Bangs_Hollow` | `472bda69-20cb-40ec-a2b8-6dd93094185b` |

### attaques

| Son | Identifiant Splice |
|---|---|
| `FNF_NE_foley_whoosh_swipe_fast_monster_hiss` | `773edf05-72e3-4a60-86fa-28928debe0fe` |
| `BRS_Flesh_Splat_Juicy_Squish_2` — éclatement | `7ec293e0-b281-4cd4-8a63-4b0479c55e9d` |
| `BRS_Flesh_Splat_Beefy_Hit` | `b478cf44-926d-4c66-8039-2d6cba01ee24` |

### projectiles

| Son | Identifiant Splice |
|---|---|
| `ESM_Ninja_Projectile_Throw_v5` — lancer | `6542fcc4-336d-458b-917f-0f48fe5d3a6b` |
| `ESM_EM2_FX_whoosh_airy_thin_bullet_flyby_05` — graine qui passe | `bbb3cbc0-b3d2-4701-a733-4a920a83e0e3` |
| `ESM_AG_Cinematic_FX_combat_one_shot_flyby_airy_whistle_whoosh_05` | `a8eba4ec-02a1-4478-8fe8-3a8c309d49f8` |

### oiseaux

| Son | Identifiant Splice |
|---|---|
| `BRS_Bird_Forest_Call_Fly_By` | `3a286cb4-9a2b-4fb8-a60f-692a8ccce519` |
| `SO_SN_field_bird_chirp_forest` — cri isolé | `b55ed079-0063-4c12-aad5-55e01d84d7aa` |
| `ESM_EMWI_FX_whoosh_wind_flap_wing_fluffy_motion_bird_double_06` — envol | `cf3b2f1c-9303-473d-b0a5-23c5a1690df7` |

### grandes

| Son | Identifiant Splice |
|---|---|
| `EX_SCP_field_rec_sea_lions_groaning` — gémissements de grande créature | `78c10a45-31c4-4db8-be70-802159b13352` |
| `EX_WS_tone_humpback_whale_hi_C` — chant de créature des profondeurs | `6575193f-61aa-4c1b-a49b-ee9f56a598a3` |

## Boss — priorité 3

### cris

| Son | Identifiant Splice |
|---|---|
| `BRS_Abominog_Roar_Long_Battle_Cry` | `d9d40351-6bd8-4878-a511-dddc243725ad` |
| `ESM_HC3_cinematic_fx_voice_lava_monster_attack_big_roar_heavy` | `84b5018b-c71f-4c8b-8f35-7ef8686edcd8` |
| `FNF_WW_foley_monster_graphorn_roar_growl_purr_giant` | `0ec59a7b-4765-42f8-95b1-9f9774ed4416` |
| `ESM_PG_cinematic_fx_creature_sea_monsters_leviathan_vocal_serpent_roar_03` | `7700b71e-9f72-4953-b209-03997a923293` |
| `FNF_WW_foley_monster_ogre_roar_growl_walking_giant` — 12,6 s | `b1f6c2be-7388-4889-8bc0-8e9f18c2fa79` |

### mort

| Son | Identifiant Splice |
|---|---|
| `ESM_HCREA_cinematic_FX_voice_one_shot_creahmn_giant_death_dying_collapse_05_Fm` | `ef37471d-f58d-4fb4-866f-7d0c34e45ab3` |
| `ESM_HC4_Cinematic_FX_draconid_creature_death_01` | `f9beffe6-df80-40d2-89e7-54f367c8762a` |
| `ESM_One_Shot_Vocal_Rock_Golem_Monster_Death_3` | `ea234f03-321b-4a49-90d6-73649ba1a891` |

### pas

| Son | Identifiant Splice |
|---|---|
| `BRS_Creature_Feet_Dirt-Grass_Heavy_Stomps` | `5d76731b-d2a2-4a13-8ab9-84c22415d52a` |
| `FF_HFFX_foley_footstep_creature_orange` | `baac1d0e-03e6-412b-a21d-b4beabee24ee` |
| `FF_HFFX_foley_footstep_creature_magenta` | `72822636-90ed-43de-be74-1126d17f951f` |
| `FF_HFFX_foley_footstep_creature_octogon` | `9c494bca-6ce9-4713-a70e-d6a15b9324c3` |

## Ambiances (boucles) — priorité 2

### surface

| Son | Identifiant Splice |
|---|---|
| `ESM_VCSFX_Cinematic_FX_ambience_forest_bird_chirping_breeze_calm_01` — boucle | `a8e58504-77d7-4250-a5e0-db00be47c89e` |
| `ForestBirdsChirp_SFXB.70` — 2 min | `7870267e-036a-41f2-934f-f10003f639ee` |
| `EX_ARC_ambience_morning_rising_birds` | `8880a081-ae42-496b-a1c7-2f28afb6e57e` |
| `ESM_FG_nature_loop_ambience_soft_breeze_1_wind_leaves_summer_air` — boucle 2 min | `09216b0c-7f13-4c3f-ad4b-2b6c71b409e8` |

### marais

| Son | Identifiant Splice |
|---|---|
| `EX_HC_ambience_tree_frogs_croaking_dry` | `097f8e46-f2a4-46ab-b5f7-7c21683b388c` |
| `jh2_90_fx_loop_ambience_marsh` | `e2723645-f73b-4ec0-8053-afed1c455d82` |

### insectes

| Son | Identifiant Splice |
|---|---|
| `FF_AS_bugs_ambience` | `f528351f-25c9-42c5-ad9e-f5ca466aeb37` |

### grottes

| Son | Identifiant Splice |
|---|---|
| `ESM_EMDP1_cinematic_fx_ambience_loop_cave_water_drop_hollow_dark_04` | `69f80564-11b9-4f9b-a70b-970cf56f1717` |
| `ESM_EMDP1_cinematic_fx_ambience_loop_bat_cave_water_drip_hollow_03` | `77dbc932-7fc3-4890-8625-017e32eb2430` |
| `ESM_PG_cinematic_fx_ambience_loop_cave_water_drips_waves_wind_reverb_01` — boucle | `8c4052a9-8dca-4b06-a77e-2297938a1d17` |
| `ESM_FW_fx_underground_loop_decrepit_cave_tunnel_damp_1` | `cb3221ba-2a19-4631-adae-2eeb129dd1fc` |
| `ESM_FX_ambience_loop_magical_cave_natural_forest_water_drips_01` — grotte végétale | `2ec5617a-921b-430e-be06-33bf0391fa44` |
| `CaveAmbienceDrips_HV.138` — 2 min | `1d1d79b8-c825-4ecf-beb6-c983eef9a7a3` |
| `Cave_BW.71` — 2,5 min | `614ec4bc-0e23-4d00-ab8e-a26d8ddd88da` |

### orage

| Son | Identifiant Splice |
|---|---|
| `FF_ES_fx_thunder_distant` | `e6aa1edb-9bb7-427a-ae9f-64058e9bbd8c` |
| `ESM_Horror_Game_Foley_Nature_Thunder_Deep_Rumble_1_Approaching_Distant` | `c3d69f45-16a9-4744-95ae-47f0f737ee64` |

### vent

| Son | Identifiant Splice |
|---|---|
| `FF_SFXT_foley_swirling_wind_mountain` | `bd75dd04-9cf8-4d36-babf-ab418e8c6922` |
| `ESM_ICAL_Cinematic_FX_ambience_loop_wind_smooth_calm_noise_noise_01` — calme | `3bb8286c-5fdc-4818-9241-8527bab5c3c5` |
| `ESM_ICAL_Cinematic_FX_ambience_loop_wind_wispy_whistle_howl_01` — sifflant | `5a427cf5-2705-438b-abbb-a2045afe24e9` |
| `ESM_ICAL_Cinematic_FX_ambience_loop_wind_noise_gusty_01` — rafales | `d6dfa4bc-3140-47cc-9ab3-5e44fdbfcb1e` |

### profondeurs

| Son | Identifiant Splice |
|---|---|
| `ESM_SGAL2_..._horror_industrial_deep_below_full_chasm_cave_underground_tunnel_d#m` | `f0584f5a-7cc0-44d0-8316-90f3423e4b97` |
| `ESM_SGAL2_..._horror_dark_poison_air_full_eerie_motion_wind_rumble_deep_gm` — zone du virus ? | `867771ca-d2dc-407e-951b-7d66178507b0` |
| `ESM_Ancient_Game_Dank_Crypt_Nature_Surreal_Background` — boucle | `2d3d12fb-1d32-4785-bbd4-1c6bca09baa0` |
| `Atmos_UndergroundHall_TL` | `c695febb-2f41-4deb-8f7c-1f2a7d8f0934` |
| `PlanetaryRumble_BW.95` | `232bab69-60b4-4e88-84cb-60e3aaea82ea` |

### cite

| Son | Identifiant Splice |
|---|---|
| `ESM_SPG_fx_ambience_loop_sewers_machinery_muffled_pulsing_01` — machines de la cité | `3410fd8c-c897-401d-a6b1-908f5db9af62` |
| `ESM_VCSFX_Cinematic_FX_ambience_factory_machine_hum_distance_worker_01` — boucle | `3dede316-5e8c-4631-9cd3-ec84f1c2f1fb` |
| `WaterPumpRun_SFXB.4907` — pompe à eau | `369efe22-2111-4691-be14-a150bc3cf1d5` |
| `AbandonedFactory_ZA01.7` — quartier abandonné | `2e7cc959-320e-4397-8c94-7a39816c1792` |

### nuit

| Son | Identifiant Splice |
|---|---|
| `ESM_FG_nature_loop_ambience_night_evening_crickets_calm_subtle` | `59eda255-ff2e-4804-b636-3a3905aaf87f` |
| `RU_OW_Environment_Summer_Night` | `a68562c2-8295-47ef-9af2-ab392425467d` |

### pluie

| Son | Identifiant Splice |
|---|---|
| `ESM_SNLS_cinematic_fx_ambience_loop_rain_night_crickets_tarp_muffled_01` — pluie sous l'ombrelle ? | `de82598f-ceb5-4b10-97a5-f054537b9752` |

## Eau — priorité 2

### gouttes

| Son | Identifiant Splice |
|---|---|
| `ESM_MVG_fx_water_one_shot_drop2_element_quick_short_reverb` | `6bbd2966-5701-44d4-aa97-9606e9a1fd4f` |
| `KSHMR_Water_Drop_03_-__B_` | `34bf4a97-b487-4824-9100-05b1ded3107e` |
| `CaveWaterDrips_SFXB.25` — 2 min, à découper | `bb309d19-64f4-4bed-ae37-6bdebfc4439e` |

### ruisseau

| Son | Identifiant Splice |
|---|---|
| `ESM_FG_nature_loop_ambience_creek_1_water_stream_soft_flow` | `64464eeb-f4b2-46c8-b53d-0dfecf86b615` |
| `ESM_FG_nature_loop_ambience_creek_2_water_stream_soft_flow` | `470c3f02-3b92-441e-a91c-e36841821fe4` |
| `EX_West_Yosemite_Cave_Water_Stream_Atmosphere` — rivière en grotte | `fb61e3f7-e55e-414e-a91a-551c16a8fb92` |
| `ESM_SNLS_cinematic_fx_ambience_loop_water_quick_flow_ripple_river_liquid_03` | `6bc2490d-d5ac-4b54-96ad-680cb96fc551` |

### cascade

| Son | Identifiant Splice |
|---|---|
| `FF_AW_ambience_waterfall` | `7c9d004a-5ee9-4f41-9db0-f1498e119cd9` |
| `FF_AW_ambience_waterfall_close` | `43436b67-268a-417a-9c29-235829af0ad5` |
| `FF_AW_field_rec_small_waterfall_cave` | `6eaf4266-056c-4aa8-be1a-23d19fe86791` |
| `FF_MN_ambience_waterfall_small` | `a115d6d8-e1de-4546-b579-b4abc9ce291c` |

### plongeon

| Son | Identifiant Splice |
|---|---|
| `ESM_PG_fx_water_splash_body_hit_human_impact_thunk_wave_drips_01` | `80d5b4f1-da9a-4ac8-a6ee-0659696e34ee` |
| `ESM_PG_fx_water_splash_body_hit_human_impact_thunk_wave_drips_02` | `356a4651-aa4e-4bd8-8b93-dfa6a504c70e` |
| `SplashDivePool_S08WR.96` | `f023bad4-1bbe-4186-8746-81d357903261` |
| `ESM_EMWI_FX_impact_water_splash_puddle_bright_slap_punch_06` | `90d8552f-b3b5-4ded-a82d-c6f9c15d41df` |

### sous eau

| Son | Identifiant Splice |
|---|---|
| `ESM_FG_nature_loop_ambience_underwater_1_below_water_bubbles_filtered` | `3553f4da-8635-491e-af8d-ee2bf60988d5` |
| `ESM_PG_cinematic_fx_ambience_loop_underwater_water_air_bubbles_rising_pop_rumble` | `0ae3c5f9-e734-4c6d-aee5-9b20d4680de3` |
| `ESM_Ancient_Game_Underwater_Loop_2_Nature_Surreal_Background` | `de15fb69-e83d-41ad-beff-133ede27fc5f` |

## Décor et mécanismes — priorité 2

### vegetation

| Son | Identifiant Splice |
|---|---|
| `FoliageMovement_S08FO.1028` | `59fce5bb-61bb-4472-8eb6-91f3e52294c3` |
| `FoliageMovement_S011TX.352` | `734207c5-e0fd-41fd-99cf-4083bb79d985` |
| `FoliageHitBush_SFXB.2331` — buisson frappé | `867b6dbb-194e-425e-87b4-114872cbb7c6` |
| `FoliageCrunchMove_SFXB.2329` | `0a03f74d-47de-4168-9279-8de2464c1113` |
| `Bushes_and_Brush_Accessories_13` | `a06a2ccb-13b0-4a19-b6bb-63b221b0b0eb` |
| `ESM_MU_FX_vegetation_whoosh_vine_growth_long_nature_creak_02_em` — ronces qui poussent | `6d9d3f64-9fb3-4766-9b87-399de042f7b6` |
| `SCP_MUSH_field_rec_polypores_fomitopsis` — champignon | `776ba9dc-f68a-448d-bfb5-2cc355084087` |
| `SCP_MUSH_field_rec_polypores_reishi_snap` | `d5032549-e651-4b07-94a6-235a334ffa17` |

### feu

| Son | Identifiant Splice |
|---|---|
| `ESM_PG_cinematic_fx_ambience_loop_cave_wall_torches_burning_flame_fire_crackle_01` | `90869f24-f4b2-4e73-8ef8-fe1e9ffafbd9` |
| `ESM_Builder_Game_Torch_Loop_Fire_Adventure_Camp` | `53d7e4a1-73ea-420a-ba9f-64a8c537a241` |

### portes

| Son | Identifiant Splice |
|---|---|
| `ESM_FG2_FX_..._stone_door_slide_open_gritty_01` | `24fa85ad-a0bb-4527-974c-dcbb226f4f0f` |
| `ESM_FG2_FX_..._stone_door_slide_open_gritty_02` | `a33ee371-52cb-4e0d-80b0-edc8874900dc` |
| `ESM_MVG_fx_door_one_shot_giant_stone_interactive_object_stone_heavy_move_drag` | `315412ec-dab8-452c-92cf-20650f865a9f` |
| `ESM_Ancient_Game_Stone_Door_Slide_2_Gear_Open_Slide_Texture` | `968d9930-95bf-4393-ac96-815c651e19b3` |
| `StoneDoorClose_BW.13115` | `c3fc6724-ebef-44c2-a38a-e6855fccee56` |
| `DoorSecretPassage_S08HO.59` — passage secret | `a743ab2d-4b94-42a2-9002-51ef94ed8b5d` |
| `ESM_Empire_Game_Door_Stone_Slide_Grind_Long_1` — grande porte, 8,7 s | `23724ff7-188d-4334-af7d-1bc861a9621d` |
| `ESM_HG_Cinematic_FX_creak_door_wood_wooden_01` | `1721a6ab-29a0-4166-9468-9c198507af0e` |
| `ESM_HG_Cinematic_FX_creak_door_wood_wooden_02` | `2e56617c-7a50-4215-982c-1973dff795ed` |
| `BRS_Door_Wood_Worn_Creaks_Open_4` | `e7608e14-0132-44de-960f-d750118db047` |

### leviers

| Son | Identifiant Splice |
|---|---|
| `ESM_GT_cinematic_fx_mechanical_lever_pull_01` | `1a78aae7-a695-4b58-9c2c-c653b9785548` |
| `ESM_GT_cinematic_fx_mechanical_lever_pull_02` | `b23c733d-34e4-4816-a569-3d7cf00ad955` |
| `ESM_Fantasy_Game_Material_Wood_Lever_3_Switch` | `1bf65c0e-d84d-4e31-be17-f8c20bc17cad` |
| `ESM_SPG_fx_lever_cranks_steamwork_pull_hiss_steam_mechanism_01` — vapeur | `f3f134ac-1a9e-441e-bebc-369621e7b060` |

### mecanismes

| Son | Identifiant Splice |
|---|---|
| `ESM_Ancient_Game_Wood_Wheel_Turn_Loop_Gear_Open_Slide_Texture` — boucle | `143e65a5-2031-4f98-b4b1-ca762a82ad5f` |
| `PM_EN_90_Foley_Loop_Pulse_Old_Clocks` | `efb5154c-4fa8-4775-86d6-e1e3f50f9252` |
| `ESM_Explainer_Video_Clock_Loop_Antique_Wood_Tick_Tock_Mechanism_1` | `60e2581f-ee3e-4a3e-b22a-f4ced1441126` |

### ascenseurs

| Son | Identifiant Splice |
|---|---|
| `BRS_Lift_Chains_Rattle_Short_1` | `c2b24384-197a-4797-a726-fac320e1604e` |
| `BRS_Lift_Chains_Rattle_Long` | `5e63fa31-0bff-4d75-9a9a-2100b4d3049b` |
| `BRS_Lift_Chain_Rattles_Mvs_Shrt_1` | `1a96ab70-76d4-4f87-a182-853574d27027` |
| `ESM_SPG_fx_machine_loop_mechanism_elevators_moving_rattle_02` | `1cfabf86-e9be-4ebc-a09f-b5c1eca635ba` |

### destructible

| Son | Identifiant Splice |
|---|---|
| `ESM_SPG_fx_breakable_stone_rock_hit_solid_fall_crumble_impact_01` | `59a4828b-a1ea-4e33-9486-abee5e35dcc6` |
| `ESM_SPG_fx_breakable_stone_rock_hit_solid_fall_crumble_impact_03` | `1907a90a-c4fe-42ba-832c-8b7b3e8cf2e7` |
| `ESM_SPG_fx_breakable_stone_rock_hit_solid_fall_crumble_impact_05` | `bb333a94-fe45-45c6-9d2a-a062da36b508` |
| `WallImpactDebris_ZA02.552` | `37fefa49-171e-4f78-acbb-91a0ad87442d` |
| `SPLC-1419_FX_Oneshot_Impact_Dirt_Crumble` | `2aba2576-0a97-46d1-9c48-18ae800f4ee3` |
| `ESM_SPG_fx_breakable_wood_break_metal_drop_smash_01` — caisse | `20853ef6-50d1-4b7a-90ba-c5bfd7672bcb` |
| `ESM_SPG_fx_breakable_wood_break_metal_drop_smash_02` | `ea43ee0b-8dca-49c9-9a58-dbac0aba5d8a` |
| `ESM_SPG_fx_breakable_wood_break_metal_drop_smash_04` | `a909da65-8dea-4ebf-a510-a9e44a3c17cb` |
| `ESM_Ambient_Game_Break_Old_Clay_Pot_1` — jarre | `f8884d14-5eda-481d-9a88-ac09f250dbfa` |
| `ESM_Ambient_Game_Break_Old_Clay_Pot_2` | `c278361f-6125-4e56-995c-05aa0176b51e` |
| `ESM_FG2_FX_actione_shot_smash_ceramic_shatter_break_01` | `41f9267a-fd76-4b88-a99e-fbd208ef7d25` |
| `ESM_QG_Cinematic_FX_magic_shatter_ceramic_break_reward_01` — jarre à trésor | `4ff8d4d7-f0d0-4769-8530-9d03df7b7bab` |

### pieges

| Son | Identifiant Splice |
|---|---|
| `ESM_EMWI_FX_impact_acid_poison_burn_splash_fizzle_sizzle_06` — bassin acide | `c5050de2-936c-420d-9302-c4bfdbb4e393` |
| `ESM_EMWI_FX_impact_acid_immediate_bubble_splash_hiss_liquid_sizzle_06` | `aa95ce90-5dc8-424e-b677-915d94ea3e0c` |

### eboulement

| Son | Identifiant Splice |
|---|---|
| `ESM_EMDP1_fx_foley_loop_earthquake_stone_rumbling_debris_04` | `abf417af-aa1b-4592-9ceb-7eb5afb24da3` |
| `ESM_SGAL3_Cinematic_FX_environmental_loop_earthquake_isolated_stone_rubble_rumble` | `01e1453d-c60d-48be-ad31-922e0829523d` |
| `ESM_EMWI_FX_impact_earth_immediate_dark_rumble_crash_02` | `3880c9ae-d405-4e46-9f35-9856404399e5` |
| `ESM_Empire_Game_..._Earthquake_Nature_Landslide_Ground_Rumble_Destruction` | `e9c43466-f2b5-4f3f-a77e-4da81394a227` |
| `SCP_CV_perc_sandstone_glitch_rock_distant_crash` — chute lointaine | `9bb782d2-a8fb-435e-ac83-54769dff048e` |

### carillons

| Son | Identifiant Splice |
|---|---|
| `MNT_DD_wind_chimes_gentle_dry` | `c66acf34-1cd0-4ddb-9f0a-40b2fc3d93dc` |
| `DS_VP_percussion_acoustic_chimes_one_shot_soup` | `47e9052f-e255-4c0c-bbbe-a57c74953eac` |

### cloches

| Son | Identifiant Splice |
|---|---|
| `ESM_Empire_Game_Settlement_Alert_Large_Tolling_Bell_Church_Tower_Impact` | `a0aafbeb-2637-4e5e-a115-cf5f325855e5` |
| `BULLYFINGER_bell_one_shot_clean_large_brass_bell` | `52176f19-ecfb-492b-8e4c-fb25171061eb` |

### bois

| Son | Identifiant Splice |
|---|---|
| `WoodCreak_BW.60472` — plateforme qui craque | `53af027f-7913-447f-8c6c-a71088e1433e` |

## Interface — priorité 1

### navigation

| Son | Identifiant Splice |
|---|---|
| `ESM_Ancient_Game_Menu_UI_Click_Accent_Press_Fantasy` | `d2fe8346-cc2f-4c64-9bc4-bc447f3f396f` |
| `ESM_Ancient_Game_Menu_UI_Click_2_Metal_Accent_Press_Fantasy` | `d9e95968-10ce-4753-8e8a-2621c7777ece` |
| `ESM_Ancient_Game_Menu_UI_Click_3_Metal_Accent_Press_Fantasy` | `4de1a1cc-e640-447c-a1ae-37cb7c2e6fa1` |
| `ESM_Kids_Game_Menu_UI_Disappear_02_Selection_Button_Click_Tap` — retour | `351480ff-8ede-4617-a20b-6830ab961698` |

### validation

| Son | Identifiant Splice |
|---|---|
| `ESM_Ambient_Game_Menu_Soft_Wood_Confirm_1` | `664fe932-f212-4a12-9443-6328edc755d2` |
| `ESM_Ambient_Game_Menu_Soft_Wood_Confirm_2` | `32c16cde-9493-4b84-939f-12489aeb197e` |
| `ESM_Ambient_Game_Menu_Percussive_Confirm_1_Wood` | `5176f330-18bc-4927-90fd-08f3c2ab28bb` |
| `ESM_Ambient_Game_Menu_Percussive_Confirm_2_Wood_Pause` | `5eadab65-f43d-4d07-86f8-b967264edc81` |

### carte

| Son | Identifiant Splice |
|---|---|
| `ESM_Christmas_Present_Open_7_Crumple_Paper` — carte, à adoucir | `ba6d919f-879b-4ac1-84e7-a13d322d3272` |
| `ESM_Christmas_Present_Open_2_Crumple_Paper` | `a78d4c50-9917-428f-81c4-8e9f7fe40c49` |

## Objets — priorité 1

### ramassage

| Son | Identifiant Splice |
|---|---|
| `ESM_Magic_Game_Phantom_Wisp_Item_Hit_Fantasy_Pickup` | `58441dd4-2af7-480c-8d62-a26cf8dc49fd` |
| `ESM_Fantasy_Game_Item_Pickup_Sword_Spell_Cast_Instant_Hit_Wizard` | `787831aa-6b2a-4083-97d7-ef8a71add1bf` |
| `ESM_Fantasy_Game_Item_Pickup_Mace_Spell_Cast_Instant_Hit_Wizard` | `c85d0b37-dbe9-4728-9eb7-0acb3bf4baab` |

### monnaie

| Son | Identifiant Splice |
|---|---|
| `ESM_PG_fx_foley_..._collect_treasure_coins_jingle_ground_grab_01` | `60635891-ede1-454c-8fbb-949f7a0d6712` |
| `ESM_PG_fx_foley_..._collect_treasure_coins_jingle_ground_grab_04` | `4eb49692-86f2-4ad8-94e8-a92ee33c21fd` |
| `ESM_PG_fx_foley_..._collect_treasure_coins_jingle_ground_grab_06` | `ce121a93-7f1e-47b6-8407-4d0c8fce5124` |
| `CoinHandJingle_S08FO.690` | `74678fa7-6430-40f3-87aa-390735e58350` |

## Lumière et virus — priorité 1

### ombrelle

| Son | Identifiant Splice |
|---|---|
| `ESM_EM2_FX_whoosh_magic_illuminate_pure_flash_05` — renvoi de lumière | `3636121c-0dbc-4bc2-a093-f53f69e1b402` |
| `ESM_EM2_FX_impact_magic_illuminate_pure_flash_03` — éblouissement | `6fb2a979-bb98-4df8-8ad3-4f908ab02817` |
| `RU_MF_fx_one_shot_anime_glint` — reflet | `c62197a5-c433-4a3c-9687-114b04c50eb1` |

### mystere

| Son | Identifiant Splice |
|---|---|
| `ESM_Fantasy_Game_Organic_Magic_Poof_Buff_Hit_5` — spores, champignon | `f0f22d50-ed79-430d-829c-2334cdec38f3` |
| `ESM_HSBK_fx_texture_one_shot_particles_granular_sand_heal_magic_airy_whoosh_f#m` | `c9bdd423-2ade-4bc4-ab27-7b08e98c7807` |
| `Cm_Ghost_Choir` — révélation, souvenir du père ; 20 s | `6bce7304-dc02-44ae-b80b-dec1b60fb653` |

### brulure

| Son | Identifiant Splice |
|---|---|
| `AcidBurn_BW.11614` — lumière qui brûle une créature | `a2a33922-ab78-4157-9ad9-7dad310b8fa2` |
| `AcidBurn_BW.11615` | `c3349037-1b3e-4cb8-9373-b8399a4e45ae` |
| `AcidBurnVampire_S011HO.2` — créature de l'ombre brûlée | `6312a9ed-388a-4da5-81fc-9ada4a51deed` |
| `AcidBurnSizzle_S011SF.4` | `7c94f7a5-9501-46e4-bfda-1b213d4adbaf` |

## Capacités futures — priorité 3

### futures

| Son | Identifiant Splice |
|---|---|
| `ESM_Card_Game_Action_Push_Wind_02_Magic_Air_Elemental_Spells` — bourrasque | `235b8c30-1695-40e1-ba15-a30648475782` |
| `ESM_GB_fx_foley_one_shot_magspel_magic_energy_burst_02_smash_airy_portal` | `1877432b-b636-4196-9d25-f778f1738402` |
| `ESM_Fantasy_Airy_Power_Up_2` | `4c9afc39-685d-4117-b048-5cc476d1ec6c` |
| `ESM_MMO_Game_Magic_Designed_Air_Projectile_15` | `9e9b9c00-31ce-4eb9-be7a-0ce9102ab388` |

## Transitions de zone — priorité 3

### zones

| Son | Identifiant Splice |
|---|---|
| `ESM_Film_Ambient_One_Shot_Deep_Dark_Bass_Transition_Reveal_Whoosh_Hollow_Airy` | `5bf38572-e80e-4298-ad7e-e42a481c2cf0` |
| `ESM_MU_FX_metal_whoosh_cinematic_long_reveal_ambient_10_fm` | `a2210247-9a76-443c-af48-03b322ef8e8b` |
| `PE-Whoosh_BW.43099` | `f0f7bbc1-78c2-479f-abf7-8cdd74b71d00` |
| `ESM_HG_Cinematic_FX_jumpscare_reveal_dark_air_03` — apparition d'un boss | `b71a6362-b5b0-4ee2-9550-c9b2d8397785` |

