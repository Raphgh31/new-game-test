shader_type canvas_item;
// Animation végétale au pixel près (docs/hameau-des-ronces.md, « Animations ») : on décale la LECTURE de la
// texture d'un nombre ENTIER de pixels, rangée par rangée ou colonne par colonne. Rien n'est flouté, le dessin
// reste net ; chaque plante a sa phase (tirée de sa position dans le monde), donc rien ne bouge à l'unisson.
//   mode 0 : balancement (arbres, herbes) : le haut bouge, le pied est fixe ; de longs temps calmes.
//   mode 1 : vague (voiles) : ondulation qui court le long de la feuille, comme un tissu sous l'eau.
//   mode 2 : pendule (capsules, coques suspendues) : le haut est fixe, le bas oscille.
uniform int mode = 0;
uniform float amplitude = 2.0;      // en pixels, au plus 3 (marge transparente des images)
uniform float vitesse = 0.32;
varying float phase;

void vertex() {
	vec2 o = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xy;
	phase = fract(o.x * 0.00731 + o.y * 0.00377);
}

void fragment() {
	vec2 px = TEXTURE_PIXEL_SIZE;
	vec2 uv = UV;
	float t = TIME * vitesse + phase * 6.2831;
	if (mode == 0) {
		float h = 1.0 - uv.y;
		// une houle lente modulée par une enveloppe : des moments de repos (pas un métronome)
		float env = 0.5 + 0.5 * sin(t * 0.23 + phase * 9.0);
		float s = (sin(t) * 0.75 + sin(t * 0.41 + 1.3) * 0.25) * env;
		uv.x -= floor(amplitude * s * h * h + 0.5) * px.x;
	} else if (mode == 1) {
		float col = uv.x / px.x;
		float s = sin(col * 0.11 - t * 2.4) * smoothstep(0.0, 18.0, col);
		uv.y -= floor(amplitude * s + 0.5) * px.y;
	} else if (mode == 2) {
		float env = 0.6 + 0.4 * sin(t * 0.3 + phase * 5.0);
		uv.x -= floor(amplitude * sin(t * 1.4) * env * uv.y + 0.5) * px.x;
	}
	COLOR = texture(TEXTURE, uv) * COLOR;
}
