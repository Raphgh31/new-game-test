shader_type canvas_item;
// Eau peu profonde : couleur du bassin, reflet inversé de ce qui est au-dessus (l'écran), rides au pixel près,
// liseré clair en surface. Le reflet lit la texture de l'écran (rendu de compatibilité : hint_screen_texture).
uniform sampler2D ecran : hint_screen_texture, filter_nearest;
uniform vec4 couleur : source_color = vec4(0.2, 0.35, 0.37, 0.72);
uniform vec4 surface : source_color = vec4(0.82, 0.89, 0.87, 1.0);
uniform float hauteur_px = 64.0;     // hauteur du rectangle d'eau, en pixels
uniform float reflet = 0.35;
uniform vec2 taille_ecran = vec2(960.0, 540.0);

void fragment() {
	float y = UV.y * hauteur_px;               // profondeur en pixels sous la surface
	float x = SCREEN_UV.x * taille_ecran.x;
	float ride = floor(sin(x * 0.21 + TIME * 1.6 + y * 0.5) * 1.2 + sin(x * 0.07 - TIME * 0.9) * 0.8 + 0.5);
	// reflet : le point symétrique au-dessus de la surface
	float haut_ecran = SCREEN_UV.y - y / taille_ecran.y;
	vec2 suv = vec2(SCREEN_UV.x + ride / taille_ecran.x, haut_ecran - (y + 1.0) / taille_ecran.y);
	vec3 r = texture(ecran, suv).rgb;
	float k = reflet * clamp(1.0 - y / 48.0, 0.0, 1.0);
	vec3 c = mix(couleur.rgb, r, k);
	float a = couleur.a;
	// liseré de surface, et quelques reflets qui scintillent
	if (y < 1.0) { c = surface.rgb; a = 0.9; }
	else if (y < 3.0 && fract(sin(floor(x / 3.0) * 12.9898 + floor(TIME * 2.0)) * 43758.5) > 0.86) { c = mix(c, surface.rgb, 0.6); }
	COLOR = vec4(c, a);
}
