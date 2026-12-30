#!/usr/bin/env bash
# Monta tudo do zero. Os dois ambientes dividem o mesmo PyTorch no disco (o uv liga os arquivos em vez de copiar).
set -euo pipefail
cd "$(dirname "$0")"
export HSA_OVERRIDE_GFX_VERSION=11.0.0 ROCR_VISIBLE_DEVICES=0
ROCM=https://download.pytorch.org/whl/rocm7.2
TORCH="torch==2.11.0+rocm7.2 torchaudio==2.11.0+rocm7.2"
printf 'torch==2.11.0+rocm7.2\ntorchaudio==2.11.0+rocm7.2\n' > .torch.txt

for v in .venv .venv-chatterbox; do
	[ -d "$v" ] || uv venv --python 3.11 "$v"
	uv pip install --python "$v" numpy $TORCH --index-url "$ROCM" # o PyTorch da AMD antes de tudo, senão vem o da NVIDIA
	"$v/bin/python" -c "import comum; comum.placa()"               # sem placa funcionando, para aqui
done

# --override: nenhuma dependência troca o PyTorch já instalado
uv pip install --python .venv --override .torch.txt --extra-index-url "$ROCM" --index-strategy unsafe-best-match \
	qwen-tts soundfile soxr datasets pyyaml "diffusers==0.35.2" sentencepiece protobuf # os três últimos são do TangoFlux
uv pip install --python .venv --no-deps "tangoflux @ git+https://github.com/declare-lab/TangoFlux@164420faa2b3f8a28bb013ccde7006422a616fc7"
uv pip install --python .venv-chatterbox --override .torch.txt --extra-index-url "$ROCM" --index-strategy unsafe-best-match \
	chatterbox-tts soundfile soxr "setuptools<81"
for v in .venv .venv-chatterbox; do "$v/bin/python" -c "import comum; comum.placa()"; done
