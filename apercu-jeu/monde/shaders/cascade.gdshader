shader_type canvas_item;
// Cascade : des filets verticaux qui défilent par paliers de pixels, bords plus clairs, transparente (on devine
// ce qui est derrière : le passage caché).
uniform vec4 eau : source_color = vec4(0.6, 0.76, 0.76, 0.55);
uniform vec4 ecume : source_color = vec4(0.9, 0.95, 0.93, 0.85);
uniform vec2 taille = vec2(48.0, 200.0);

void fragment() {
	vec2 p = floor(UV * taille);
	float col = p.x;
	float vit = 70.0 + mod(col * 37.0, 23.0);
	float y = p.y - floor(TIME * vit);
	float filet = step(0.55, fract(sin(col * 7.13) * 91.7)) ;
	float trait_ = step(0.6, fract(y / (9.0 + mod(col, 5.0)) + fract(sin(col) * 13.0)));
	vec4 c = eau;
	if (filet > 0.5 && trait_ > 0.5) { c = mix(eau, ecume, 0.7); }
	if (col < 1.0 || col > taille.x - 2.0) { c = mix(c, ecume, 0.5); }
	if (p.y > taille.y - 6.0) { c = ecume; c.a = 0.7 * step(0.4, fract(sin(col * 3.1 + floor(TIME * 8.0)) * 17.0)); }
	COLOR = c;
}
