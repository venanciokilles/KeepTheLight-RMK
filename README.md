# Keep the Light

Um conto de Carrow Rock: terror e luto em primeira pessoa, numa ilha com um farol apagado. A história tem 12 cenas e três finais.
Vozes em inglês, com textos e legendas em português e inglês.

## Como abrir

1. Instale o [Godot 4.8](https://godotengine.org/) (versão padrão, renderizador Forward+).
2. No gerenciador de projetos, importe o arquivo `project.godot`. Na primeira vez, a importação das texturas e modelos demora um pouco.
3. Aperte F5.

## Controles

| Tecla | Ação |
|---|---|
| W A S D | andar |
| Mouse | olhar |
| Shift | correr |
| E | interagir |
| F | acender e apagar a luz |
| Q | trocar de luz, quando houver outra |
| Esc | pausar e ver o que falta fazer |

## Pastas

- `scripts/` e `shaders/`: o jogo
- `mundo/`: o terreno, os textos e as falas
- `modelos/`, `texturas/`, `materiais/`, `sons/`, `interface/`: o que aparece e o que se ouve
- `arte/`: os programas em Python e Blender que geram os modelos, as texturas e os sons
- `tools/audio-gen/`: o gerador local de vozes e efeitos (veja o `README.md` de lá)
- `ferramentas/`: testes automáticos e o robô que joga por roteiro (veja `ferramentas/COMO_TESTAR.md`)

## Créditos

Texturas de base: Poly Haven e ambientCG, licença CC0 (lista em `texturas/CREDITOS.txt`).

Os modelos de June, Ellis, Harlan e Pell foram gerados com o [Meshy](https://www.meshy.ai/) e ajustados no Blender. As vozes são geradas por computador: Ellis, Nora, Harlan e a criatura com vozes da biblioteca do [ElevenLabs](https://elevenlabs.io/); June e Pell com o [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS), criadas do zero e rodando no próprio computador (veja `tools/audio-gen/`). Parte dos sons também foi feita com o ElevenLabs.
