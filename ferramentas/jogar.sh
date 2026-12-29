#!/bin/bash
# Joga de verdade numa tela virtual escondida, seguindo um roteiro. Uso: ferramentas/jogar.sh <pasta de saída> <roteiro.txt>
p=$(realpath -m "$1"); r=$(realpath "$2"); mkdir -p "$p"; cd "$(dirname "$0")/.."; x=$(mktemp /tmp/ktl-XXXXXX.sh)
printf '#!/bin/bash\ncd %q\nmkdir -p .godot/teste_dados; export XDG_DATA_HOME="$PWD/.godot/teste_dados"\nexec godot --display-driver wayland --audio-driver Dummy --path . -- jogar %q %q >%q 2>&1\n' "$PWD" "$p" "$r" "$p/jogo.log" >"$x"; chmod +x "$x"
timeout -k 3 "${TEMPO:-100}" dbus-run-session kwin_wayland --virtual --width 1600 --height 900 --no-lockscreen --no-global-shortcuts --socket "$(basename "$x" .sh)" --exit-with-session "$x" >"$p/kwin.log" 2>&1
rm -f "$x"; grep -vE 'leaked|still in use|resource.cpp|object.cpp|^\s*$|^Godot|^Vulkan' "$p/jogo.log"
