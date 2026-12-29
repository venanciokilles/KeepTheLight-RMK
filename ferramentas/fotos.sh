#!/bin/bash
# Fotografa os lugares do jogo. Uso: ferramentas/fotos.sh <pasta> [nome ...]
cd "$(dirname "$0")/.."; mkdir -p "$1"
timeout 60 godot --headless --path . --import >/dev/null 2>&1
timeout 100 godot --disable-vsync --path . -- foto "$@" 2>&1 | grep -E 'FOTO|ERROR|WARNING|at:|SCRIPT' | grep -vE 'leaked|resources still|resource.cpp|object.cpp'
