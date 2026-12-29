# Keep the Light

Um conto de Carrow Rock: terror e luto em primeira pessoa, numa ilha com um farol apagado. A história tem 12 cenas e três finais.
Falas em português, com textos e legendas em português e inglês.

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
- `ferramentas/`: testes automáticos e o robô que joga por roteiro (veja `ferramentas/COMO_TESTAR.md`)

## Créditos

Texturas de base: Poly Haven e ambientCG, licença CC0 (lista em `texturas/CREDITOS.txt`).

Os modelos de June, Ellis, Harlan e Pell foram gerados com o [Meshy](https://www.meshy.ai/) e ajustados no Blender. As vozes e parte dos sons foram feitas com o [ElevenLabs](https://elevenlabs.io/).
