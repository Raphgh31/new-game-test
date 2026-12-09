shader_type canvas_item;
// La sève des arbres de verre : des pulsations qui montent dans le tronc, par paliers (pas de dégradé lisse).
uniform float vitesse = 0.18;
varying float phase;

void vertex() {
	vec2 o = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xy;
	phase = fract(o.x * 0.0131);
}

void fragment() {
	vec4 c = texture(TEXTURE, UV);
	float rang = floor(UV.y / TEXTURE_PIXEL_SIZE.y / 3.0) * 3.0 * TEXTURE_PIXEL_SIZE.y;
	float b = fract(rang * 2.6 + TIME * vitesse + phase);
	float k = step(0.82, b) * 0.22 + step(0.93, b) * 0.18 - step(b, 0.3) * 0.08;
	COLOR = vec4(c.rgb * (1.0 + k), c.a) * COLOR;
}
