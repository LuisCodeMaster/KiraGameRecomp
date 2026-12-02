# Roteiros do Kira Game: como um capítulo é montado

Estudo feito com o KiraGameRecomp (dezembro de 2026). Nenhum arquivo do jogo está aqui; os números e nomes abaixo
foram lidos da ROM de quem estuda.

## Arquivos de cada capítulo

| Arquivo | O que tem |
| --- | --- |
| `data/script/storyNN.bin` | o roteiro: cenas, quem joga o Kira Game, regras, o que acontece depois |
| `data/scenario/deathnoteNN_YY.bin` | as falas (o que o painel de tradução edita) |
| `data/model/bg`, `char`, `face`, `name` | fundos, retratos, rostos e nomes dos personagens |

O código do jogo escolhe o roteiro por uma tabela de 13 nomes no ARM9 (0x020a0d68, ROM japonesa):
capítulos 1 a 10 = story01..story10, 11 = story11a e story11b (as duas rotas) e o 13º é `test.bin`,
um roteiro de teste que ficou no jogo.

## O formato do roteiro (`storyNN.bin`)

Bytecode de uma máquina de pilha, compilado de uma linguagem parecida com C (o arquivo guarda os nomes das
funções). `tools/roteiro/kira_script.py` desmonta para texto e monta de volta; os 13 roteiros do jogo voltam
idênticos byte a byte.

```
python tools/roteiro/kira_script.py dis story02.bin story02.txt
python tools/roteiro/kira_script.py asm story02.txt story02.bin
```

O cabeçalho do script explica cada instrução. Resumo: `push N`, `pushs "texto"`, `arg K`, `call função`, `drop`,
`jz`/`jmp` para rótulos, `eq`, `add`, `mul`, `neg`, `ret`.

Cada roteiro declara as funções nativas que usa (o número é o da função no motor do jogo), entre elas:
`set_player_num`, `set_player_char`, `set_player_role`, `set_counter`/`get_counter`, `set_flag`/`get_flag`,
`load_scenario`, `open_bustup`, `change_bustup_face`, `open_balloon`, `open_text`, `add_text`, `open_bg`,
`start_bgm`, `fade_bgm`, `black_in/out`, `white_in/out`, `start_touhyo`/`end_touhyo` (votação), `rand` e
`system` (passa o controle para o jogo: Kira Game, fim de capítulo).

## Fluxo de um capítulo (story02, por exemplo)

```
main:
  load_scenario "deathnote02_06.bin"
  se contador 2 == 0:            # primeira parte
      set_part_a_param()          # quem joga e as regras
      se contador 4 == 0: part_a(); contador 4 = 1   # cena da história (só uma vez)
      system(3)                   # começa o Kira Game
  senão:
      set_part_b_param()
      se contador 4 == 0: part_b(); contador 4 = 1   # cena depois do jogo
      system(4)                   # fim do capítulo
```

Capítulos com dois Kira Games têm part_a, part_b e part_c.

## Quem joga e as regras

```
set_player_num(N)            # 4 a 8 jogadores
set_player_char(lugar, id)   # lugar 0 = você; 8 lugares (os além de N não jogam)
set_player_role(L, Kira, ?)  # o lugar de quem é L e de quem é Kira; -1 = sorteado; o terceiro é sempre -1
set_counter(0, capítulo)     # índice do capítulo (0-10): escolhe o texto de condição de vitória e bônus
set_counter(2, parte)        # 0 = primeira parte, 1 = segunda...
set_counter(3, regra)        # 0 normal; 1, 2, 3 em capítulos especiais (7, 8 e 9)
set_counter(5, N)            # 10 a 14 (ritmo das rodadas: com 12, "Until vote 24")
set_counter(6, 3 ou 4)       # 3 antes do Kira Game, 4 depois
```

Ids dos personagens (rosto e nome em `model/face/faceNNa` e `model/name/nameNNNa`):

| id | personagem | id | personagem |
| --- | --- | --- | --- |
| 0 | Light | 10 | Watari |
| 1 | L (Ryuzaki) | 11 | Higuchi |
| 2 | Misa | 12 | Namikawa |
| 3 | Soichiro Yagami | 13 | Ooi |
| 4 | Matsuda | 14 | Light (fase do Near) |
| 5 | Mogi | 15 | Near |
| 6 | Naomi Misora | 16 | Mello |
| 7 | Sayu | 17 | Mikami |
| 8 | Aizawa | 18 | Takada |
| 9 | Raye Penber | | |

Exemplos do jogo: capítulo 1 você é o Light e Kira (`set_player_role(-1, 0, -1)`); capítulo 4 você é a Naomi;
capítulo 8 parte A tem só 4 jogadores (Matsuda e três da Yotsuba, com o Higuchi como Kira).

## Prova de que funciona

Trocando o `set_part_a_param` do story02 por 8 jogadores (L, Light, Misa, Naomi, Near, Mello, Takada, Mikami) e
pulando a cena, o jogo abriu um Kira Game com esses oito: cada um com as falas próprias dele (o Mikami defende
"Deus" contra a Misa). Isso nunca acontece no jogo original.

## Os textos

Um texto no roteiro é um número: parte * 1000 + linha do arquivo de cenário (8200004 = parte 8200, linha 4).
O arquivo de cenário tem, por parte, (quantidade, número da parte, offset) e depois as falas com o número de
quem fala.

## Falta estudar

- A tabela de condições de vitória e bônus (vem do contador 0; um capítulo novo hoje reaproveita a de outro).
- O que exatamente os contadores 3 e 5 mudam nas regras.
- Como as rotas (11a/11b) decidem pelo resultado do Kira Game (flags).
- Um capítulo além dos 11 no menu (hoje: substituir um capítulo ou o `test.bin`).
