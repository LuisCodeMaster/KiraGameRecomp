# Kira Game Recomp

Recompilação estática de **Death Note: Kira Game** (Nintendo DS, Japão, `A6DJ`) para rodar nativo no PC e, depois, no Android.

O código de máquina ARM do jogo é traduzido para C antes de rodar, e um runtime faz o papel do hardware do DS. Não é um emulador.

> **Em desenvolvimento.** O jogo já inicializa nativo, mostra a abertura, a tela de título e o menu de modos. Os retratos (3D com texturas) ainda não aparecem. Veja [docs/PLANO.md](docs/PLANO.md).

## Este repositório não tem nada do jogo

Aqui só ficam as ferramentas e o runtime. O código traduzido, as imagens e os textos são gerados no seu PC a partir da **sua** ROM, tirada do seu cartucho. Não peça nem compartilhe ROMs.

## Como compilar

Precisa de: Python 3 com `capstone` (`pip install capstone`), o [ds-decomp](https://github.com/AetiasHax/ds-decomp/releases) (`dsd`, testado com a versão 0.12.1), CMake 3.25 ou mais novo, clang, e os pacotes de desenvolvimento do FFmpeg e do libcurl (o SDL3 é baixado e compilado sozinho, se não estiver instalado).

1. Coloque o `dsd` em `tools/dsd/` (ou no PATH) e rode:
   ```
   python scripts/preparar.py caminho/da/sua/rom.nds --checar
   ```
   Isso gera `extract/`, `config/` e `gen/`, que ficam só no seu PC.
2. Compile:
   ```
   cmake -S . -B build -G Ninja -DCMAKE_C_COMPILER=clang -DEGG_SINGLE_SCREEN=OFF
   cmake --build build
   ```
3. Rode, passando a ROM:
   ```
   build/KiraGameRecomp caminho/da/sua/rom.nds
   ```

Use a ROM original, sem patch de tradução: os patches mudam o código do jogo.

No Windows, o caminho é o mesmo do Egg of Time (llvm-mingw, SDL3, FFmpeg e curl); um guia próprio vem nas próximas etapas.

## Situação

| Etapa | Situação |
| --- | --- |
| Mapear as funções do jogo (ds-decomp) | Feito: 2.325 funções, sem overlays |
| Traduzir pra C | Feito: 114 mil instruções, nenhuma sem tradução |
| Inicializar e chegar na tela de título | **Feito**: logos, abertura, título e menu de modos |
| Toque na tela | Funciona (o toque abre o menu) |
| Som | O driver de som do Egg of Time carrega o áudio do jogo (53 sequências); falta ouvir e conferir |
| 3D com texturas (os retratos) | A fazer: hoje a tela de cima fica preta onde há 3D |
| Modo VS (rede local) | Fora do escopo por enquanto |
| Android | Depois do PC |

Detalhes do estudo em [docs/ESTUDO.md](docs/ESTUDO.md).

## Créditos

- **[Egg of Time](https://github.com/power-pudu/egg-of-time)**, de Power Pudu: o recompilador (`tools/recomp/`), o runtime (`runtime/`), o `CMakeLists.txt` e `res/` vêm dele. Licença MIT. Mudanças pro Kira Game até aqui: endereços do sistema de threads em `runtime/thread.c`, conquistas do Chrono Trigger só ligadas com a ROM dele (`runtime/main.c`), ROM padrão `rom/dn1.nds` e nome do executável.
- **[ds-decomp](https://github.com/AetiasHax/ds-decomp)**, de AetiasHax: análise do código do DS.
- Recomp do Kira Game: [LuisCodeMaster](https://github.com/LuisCodeMaster).

Projeto de fã, sem fins lucrativos e sem ligação com os donos de Death Note ou com a Konami.
