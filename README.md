# Kira Game Recomp

Recompilação estática de **Death Note: Kira Game** (Nintendo DS, Japão, `A6DJ`) para rodar nativo no PC e, depois, no Android.

O código de máquina ARM do jogo é traduzido para C antes de rodar, e um runtime faz o papel do hardware do DS. Não é um emulador.

> **Em desenvolvimento.** O jogo já roda nativo: abertura, tela de título, menus e o modo história com os retratos dos personagens (3D com texturas). Ainda não foi testado do começo ao fim. Veja [docs/PLANO.md](docs/PLANO.md).

## Este repositório não tem nada do jogo

Aqui só ficam as ferramentas e o runtime. O código traduzido, as imagens e os textos são gerados no seu PC a partir da **sua** ROM, tirada do seu cartucho. Não peça nem compartilhe ROMs.

## Como compilar

Precisa de: Python 3 com `capstone` (`pip install capstone`), o [ds-decomp](https://github.com/AetiasHax/ds-decomp/releases) (`dsd`, testado com a versão 0.12.1), CMake 3.25 ou mais novo e clang. O SDL3 é baixado e compilado sozinho, se não estiver instalado. FFmpeg e libcurl só são necessários com `-DKIRA_EXTRAS=ON` (cutscenes em vídeo, músicas substituídas por arquivos e RetroAchievements, herdados do Egg of Time).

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

No Windows, o caminho é o mesmo do Egg of Time (llvm-mingw e SDL3); um guia próprio vem nas próximas etapas.

## Situação

| Etapa | Situação |
| --- | --- |
| Mapear as funções do jogo (ds-decomp) | Feito: 2.325 funções, sem overlays |
| Traduzir pra C | Feito: 114 mil instruções, nenhuma sem tradução |
| Inicializar e chegar na tela de título | **Feito**: logos, abertura, título e menu de modos |
| Toque na tela | Funciona (menus e avanço das falas) |
| 3D com texturas (os retratos) | **Feito**: os sete formatos de textura do DS; retratos, menus e abertura aparecem |
| Iluminação 3D | Aproximada (cor do material, sem direção da luz) |
| Som | O driver de som do Egg of Time carrega o áudio do jogo (53 sequências); falta ouvir e conferir |
| Jogo do começo ao fim | A testar |
| Modo VS (rede local) | Fora do escopo por enquanto |
| Android | Depois do PC |

Detalhes do estudo em [docs/ESTUDO.md](docs/ESTUDO.md).

## Depuração

Variáveis de ambiente herdadas do Egg of Time, úteis pra testar sem janela (`SDL_VIDEO_DRIVER=dummy`):
`EGG_SHOTS=pasta` (prints das telas), `EGG_SHOT_MS`, `EGG_SHOT_FROM`, `EGG_AUTOKEYS="ms:TECLA:ms,..."` (teclas e toques automáticos), `EGG_TOUCH_POS`. Novo: `EGG_LOG_GX=1` registra os polígonos 3D de cada quadro.

## Créditos

- **[Egg of Time](https://github.com/power-pudu/egg-of-time)**, de Power Pudu: o recompilador (`tools/recomp/`), o runtime (`runtime/`), o `CMakeLists.txt` e `res/` vêm dele. Licença MIT. Mudanças pro Kira Game até aqui: endereços do sistema de threads (`runtime/thread.c`); texturas, lado da frente dos polígonos e cor dos materiais no 3D (`runtime/gx.c`, `runtime/video.c`); conquistas do Chrono Trigger só ligadas com a ROM dele (`runtime/main.c`); FFmpeg e RetroAchievements opcionais (`runtime/kira_stubs.c`); ROM padrão, hash da ROM e nomes das janelas.
- **[ds-decomp](https://github.com/AetiasHax/ds-decomp)**, de AetiasHax: análise do código do DS.
- Recomp do Kira Game: [LuisCodeMaster](https://github.com/LuisCodeMaster).

Projeto de fã, sem fins lucrativos e sem ligação com os donos de Death Note ou com a Konami.
