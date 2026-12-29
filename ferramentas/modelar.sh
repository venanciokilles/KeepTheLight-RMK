#!/bin/bash
# Regera os modelos em paralelo. Uso: ferramentas/modelar.sh [nome ...]   (sem nomes = todos)
cd "$(dirname "$0")/.."
m(){ blender -b --factory-startup --python arte/blender/objetos.py -- "$@" 2>&1 | grep -E 'MODELO|Error|line [0-9]+, in'; }
if [ $# -gt 0 ]; then for n in "$@"; do m "$n" & done; wait; exit; fi
m farol & m casa & m casa_barcos & m casa_sirene & m galpao gerador cais & 
m porta_farol porta_casa porta_galpao porta_sirene cadeado painel_farol interruptor alavanca lente poste antena &
wait
m pedra_a pedra_b pedra_c pedra_d pedra_e pedra_f pedra_chata & m arvore_a arvore_b arvore_c arbusto_a arbusto_b relva_a relva_b relva_seca junco &
m cerca_velha cerca_quebrada cerca_branca cruz lapide_a lapide_b barril caixa covo ancora rolo_corda boia boia_mar &
m barco lenha balde galao lata_june toca_fitas lampiao_solto bolsa pipa capa capa_aberta capa_dobrada figura mao_direita mao_lampiao mao_lanterna lanterna_velha papel postal jornal garrafa mala remo barco_remo radio_mao chave machado barquinho conchas luvinha marcas desenho_june &
wait
# gente e criatura, do zero: rosto por pontos anatômicos, corpo esculpido, roupa costurada em volta (demora uns 60 s cada)
for n in june harlan pell ellis; do blender -b --factory-startup -t 4 --python arte/blender/pessoas.py -- $n 2>&1 | grep -E 'MODELO|Error' & done; wait
blender -b --factory-startup --python arte/blender/bicho.py -- criatura 2>&1 | grep -E 'MODELO|Error'
