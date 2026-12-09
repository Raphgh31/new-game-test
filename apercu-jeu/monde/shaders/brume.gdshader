shader_type canvas_item;
// Nappe de brume au sol : la texture (bruit tramé, sans raccord) glisse lentement ; décalage entier en pixels.
uniform float vitesse = 6.0;        // pixels par seconde
uniform vec4 teinte : source_color = vec4(1.0, 1.0, 1.0, 0.25);
uniform float largeur_tex = 256.0;

void fragment() {
	vec2 uv = UV;
	uv.x += floor(TIME * vitesse) / largeur_tex;
	vec4 c = texture(TEXTURE, fract(uv));
	COLOR = vec4(teinte.rgb, c.a * teinte.a);
}
