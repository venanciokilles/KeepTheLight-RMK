// As mesmas ondas estão em scripts/ilha.gd (altura_mar): se mudar aqui, mude lá.
const int N_ONDAS = 8;
const vec4 ONDAS[8] = { // direção xz, comprimento, amplitude
	vec4(0.50, -0.866, 62.0, 1.00), vec4(0.75, -0.661, 41.0, 0.62), vec4(0.20, -0.980, 29.0, 0.42), vec4(0.94, -0.341, 19.0, 0.27),
	vec4(-0.24, -0.971, 13.0, 0.17), vec4(0.60, -0.800, 8.3, 0.10), vec4(0.98, 0.199, 5.1, 0.055), vec4(0.0, -1.0, 3.3, 0.032) };
