#!/bin/bash
# Um robô anda pela ilha e confere caminhos, portas e a trava da história (vários processos ao mesmo tempo, sem janela).
cd "$(dirname "$0")/.."; t=$(mktemp -d); godot --headless --path . --import >/dev/null 2>&1
for n in inicio subida farol leste oeste achados_1 achados_2 textos larga escolha fim_1 fim_2 fim_3; do timeout 75 godot --headless --fixed-fps 60 --path . -- trajeto $n >$t/$n 2>&1 & done; wait
for n in inicio subida farol leste oeste achados_1 achados_2 textos larga escolha fim_1 fim_2 fim_3; do echo "== $n"; grep -vE '^\s*$|Godot Engine|leaked|resources still|resource.cpp|object.cpp' $t/$n | head -40; done; rm -r $t
