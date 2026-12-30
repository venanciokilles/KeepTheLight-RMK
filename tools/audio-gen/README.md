# Gerador local de vozes e efeitos

Tudo roda nesta máquina, na RX 7600 (8 GB, `gfx1102`), sem mandar nada para a internet depois de baixados os modelos.

| | Modelo | Ambiente | Licença do modelo |
|---|---|---|---|
| Vozes (padrão) | [Qwen3-TTS 1.7B](https://github.com/QwenLM/Qwen3-TTS), VoiceDesign e Base | `.venv` | Apache 2.0, uso comercial liberado |
| Vozes (alternativa) | [Chatterbox](https://github.com/resemble-ai/chatterbox) | `.venv-chatterbox` | MIT, uso comercial liberado |
| Efeitos | [TangoFlux](https://github.com/declare-lab/TangoFlux) | `.venv` | **só pesquisa, sem uso comercial** |

**Cuidado com os efeitos:** a [licença do TangoFlux](https://huggingface.co/declare-lab/TangoFlux/blob/main/LICENSE.md) proíbe uso comercial. Sirva-se dele para rascunho, e não venda um jogo com esses sons. Nenhum som deste jogo saiu dele.

## Instalar

Precisa do [`uv`](https://docs.astral.sh/uv/). Na pasta `tools/audio-gen/`:

```bash
./setup.sh
```

O script cria os dois ambientes com Python 3.11, instala primeiro o PyTorch da AMD, confere se a conta roda mesmo na RX 7600 e só então instala o resto. Os pesos dos modelos descem sozinhos no primeiro uso, para `.modelos/` (uns 18 GB com todos). Nada disso vai para o git.

## Vozes

Criar uma voz a partir de uma descrição:

```bash
./generate_voice.py --text "Don't turn around." --voice "Old man, hoarse, terrified, whispering close to the microphone" --out test_output/teste.wav
```

Usar sempre a mesma voz, a partir de um áudio de referência:

```bash
./generate_voice.py --text "It's standing right behind you." --ref test_output/voz_qwen.wav --ref-text "Don't turn around. It learned my voice... and it's standing right behind you." --exaggeration 0.8 --out test_output/teste2.wav
```

A mesma fala no Chatterbox:

```bash
./generate_voice.py --engine chatterbox --text "It's standing right behind you." --ref test_output/voz_qwen.wav --exaggeration 0.9 --cfg 0.35 --out test_output/teste3.wav
```

| Opção | O que faz |
|---|---|
| `--text` | a fala, em inglês |
| `--ref` | WAV com a voz a imitar: 5 a 15 s, sem ruído. Use só vozes suas, criadas aqui, ou de quem autorizou |
| `--ref-text` | o que é dito no `--ref`. No Qwen, melhora bastante a imitação |
| `--voice` | (Qwen) a voz e a atuação, descritas em inglês |
| `--exaggeration` | emoção, padrão 0.7. No Chatterbox é um controle direto; no Qwen vira direção de cena e liberdade de interpretação |
| `--cfg` | (Chatterbox) padrão 0.5. Mais baixo, a fala fica mais lenta e solta |
| `--seed` | outra semente, outra interpretação |
| `--batch` | um JSON com várias falas, para carregar o modelo uma vez só. Pula as que já existem, então dá para interromper e retomar |

Para sussurro e respiração pesada, peça isso no `--voice`, ou use um `--ref` que já esteja sussurrando: a imitação leva junto o jeito de falar.

## Efeitos

```bash
./generate_sfx.py --prompt "Old wooden door slowly creaking open in an empty stone lighthouse, long eerie squeak, reverb" --duration 5.0 --out test_output/sfx_porta.wav
```

`--steps` (padrão 50) troca tempo por qualidade, `--guidance` (4.5) diz quanto obedecer ao texto, e `--seed` dá outra versão. A duração vai de 1 a 30 segundos.

## O que sai

WAV PCM de 16 bits, 44100 Hz, com o pico em −1 dB, sem estourar.

## O que mudou em relação ao plano original

- **ROCm 7.2 no lugar do 6.2.4.** Com o 6.2.4 a placa aparece, mas nenhuma conta roda (`HIP error: invalid device function`), com ou sem o override. Com o 7.2 funciona.
- **`HSA_OVERRIDE_GFX_VERSION=11.0.0` e `ROCR_VISIBLE_DEVICES=0`** já estão dentro dos scripts. O segundo esconde a placa integrada do Ryzen 5600GT.
- **Qwen3-TTS como motor padrão de voz.** O Chatterbox continua disponível com `--engine chatterbox`.
- **O decodificador do Qwen roda no processador.** Na placa, o ROCm passa minutos compilando antes da primeira fala.
- **A última etapa do TangoFlux também.** Na placa ela pede mais que os 8 GB.

## Se der errado

- `A placa 0 só tem ... GB`: a integrada passou na frente. Rode com `ROCR_VISIBLE_DEVICES=1`.
- Falta de memória na placa: feche o jogo ou o editor antes de gerar.
- Aviso de `SoX could not be found` ou de `flash-attn`: pode ignorar.
