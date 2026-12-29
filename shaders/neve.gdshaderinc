// Neve de Carrow Rock: `neve` 0..1 é o quanto já assentou. Fica no que olha para o céu, começa em manchas e fecha com a tempestade.
global uniform float neve;
global uniform sampler2D neve_tex : filter_linear_mipmap_anisotropic, repeat_enable;
const vec3 NEVE_COR = vec3(0.56, 0.62, 0.69);
float neve_mancha(float n) { return smoothstep(0.93 - neve, 1.10 - neve, n); }
// xy: inclinação do relevo; z: claridade. Duas escalas, para não repetir.
vec3 neve_mat(vec2 p) { vec3 a = texture(neve_tex, p * 0.62).rgb; vec3 b = texture(neve_tex, p.yx * 0.17 + 0.4).rgb; return vec3((a.xy * 2.0 - 1.0) * 0.9 + (b.yx * 2.0 - 1.0) * 0.8, a.z * 0.55 + b.z * 0.45); }
// grão que faísca perto da lanterna
float neve_brilho(vec2 p, float dist) { vec2 c = floor(p * 210.0); return step(0.995, fract(sin(dot(c, vec2(12.9898, 78.233))) * 43758.5453)) * smoothstep(5.0, 1.5, dist); }
