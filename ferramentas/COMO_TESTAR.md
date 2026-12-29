# Como jogar por roteiro

`TEMPO=90 ferramentas/jogar.sh <pasta de saída> <roteiro.txt>` abre o jogo numa tela virtual escondida (1600×900, sem som na caixa),
segue os comandos, salva fotos/sons na pasta e imprime o que aconteceu. Um comando por linha, `#` é comentário. Mantenha cada roteiro abaixo de ~80 s.

| Comando | O que faz |
|---|---|
| `abertura_junto` | começa a abertura e já segue o roteiro, para fotografar o título |
| `abertura` | toca a abertura real do jogo (título, começo no cais) |
| `cap N` | pula para a cena N (2 a 12); muda também a tempestade (1 = calma, 11 = trégua, 12 = auge) |
| `marcar nome` | marca um acontecimento (`galao_na_mao`, `procurar_figura`, `viu_figura`, `casa_sirene_aberta`...) |
| `luz` / `lampada` | liga gerador e postes / acende o farol |
| `em x z` | põe o jogador no chão naquele ponto; `pos x y z` põe na altura exata (andares, telhado) |
| `ir x z [corre]` | vai a pé desviando dos obstáculos; `reto x z [corre]` vai em linha reta. Diz TRAVOU se ficar preso |
| `anda frente\|tras\|esquerda\|direita seg [corre]` | aperta a tecla de verdade |
| `olhar x y z` | vira a câmera para o ponto; `mouse dx dy [seg]` mexe o mouse de verdade (pixels) |
| `tecla ação [seg]` | `interagir`, `lanterna`, `trocar_luz`, `pausar`, `correr`... segurando por seg |
| `clicar texto` | aperta o botão visível que contém o texto |
| `troca_mao` / `dedos i m a mi p` | passa o lampião para a outra mão; fixa a abertura dos cinco dedos (-0.1 aperta, 1 abre), `dedos` sozinho solta |
| `pilha 0..1` | carga da lanterna velha |
| `espera seg`, `raio [distância] [ângulo]` | espera; faz cair um raio |
| `foto nome`, `filme nome quadros intervalo` | uma foto; sequência de fotos (intervalo em quadros) |
| `camera seg nome` | grava posição/giro da câmera por quadro em `camera_nome.csv`, enquanto os comandos seguintes rodam |
| `fps seg`, `estado`, `sons` | velocidade; onde está/o que mira/história; tudo que está tocando, com volume e distância |
| `gravar` … `parar nome` | grava a saída de som do jogo em `nome.wav` |

**Lugares (x, altura do piso, z):** cais 0,1.7,118 (vai de z 113 a 143) · casa de barcos -21,2.4,108 (porta em -18.95,104) · casa 19,9.5,62 (porta em 16.6,65) ·
galpão -17,14.6,33 (porta em -14.7,33) · farol 4,21.5,-8 (porta em 4,-3.7; sala da lâmpada em y 43.9; galeria do lado oeste, ex.: `pos 0.3 44.0 -7.2`) ·
cemitério 58,14.5,8 · antena 84,12.5,-16 · casa da sirene -2,10.5,-88 (trancada) · cerca -60,11,4 · praia -101,0.9,14.
A altura do olho é 1,54 m acima do piso. Achados escondidos: `mundo/achados.json`.

`ferramentas/testar.sh` roda as rotas automáticas e a trava da história.

- `vitrine <modelo> <altura> <distância>`: fotografa um modelo sozinho, com luz neutra (salva `<modelo>.jpg`).
- `livre`: solta o limite de quadros, para o `fps` medir a folga real.

## Jogar a fase inteira gravando a 20 quadros por segundo

Regra do projeto: toda fase pronta é jogada do começo ao fim gravando, e o que aparecer é corrigido antes da próxima.

- `filmar nome` ... `cortar`: grava 20 quadros por segundo de jogo em `<saída>/nome/`, com o som em `nome.wav`, e lista cada engasgo com hora e causa.
- `mirar Texto`: vira a vista até o objeto usável mais perto cujo texto começa assim.
- `escada [corre]`, `galeria`, `figura [segundos]`: sobe o farol, sai na galeria, segue a figura até ela sumir.
- `ir` procura o caminho e trava um quadro por uns 0,2 s: é do robô, não do jogo. Dentro das casas e no cais, use `reto x z`.

## A história inteira

- `cena n`: começa a noite na cena n (1 a 12), com o roteiro de verdade. `ponto <nome>` antes de `cena` pula para o meio dela:
  `perseguicao` (7), `abraco` (10), `janela` e `fuga` (11), `escolha`, `final1`, `final2`, `final3`, `queima1` (sem as lembranças), `covas1`, `cais3` (12).
- `quando Texto`: espera a coisa existir na história e então usa. `usar Texto`: anda até ela, mira e aperta E.
- `capitulo n [seg]`, `objetivo Texto`, `ate marco [seg]`: esperam a história andar, e dizem quantas vezes ele morreu até ali.
- `ritmo n`: falas e pausas n vezes mais rápidas. `calado [seg]`: espera ninguém estar falando.
- `boneco modelo altura distância giro`: retrato de um personagem na luz do jogo. `bicho ...`: a criatura sozinha.
- `ferramentas/testar.sh`: rotas, portas, a trava da história, a tradução, a escolha e os três finais, em uns 60 segundos.

Textos em inglês: `mundo/textos.json` (tela) e `mundo/falas.json` (legendas). As vozes são em português nos dois idiomas.
Nada que os testes fazem mexe na noite guardada de quem joga.
