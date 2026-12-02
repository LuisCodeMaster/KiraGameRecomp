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

### Em inglês ou em português (ROM traduzida)

O patch de tradução (o inglês da AGT Team, ou a sua tradução PT-BR feita com a mesma ferramenta) muda um pouco o código
do jogo, para a fonte de largura variável. Por isso o recomp é gerado a partir da ROM traduzida, usando a japonesa
original como referência de onde começa e termina cada função:

```
python scripts/preparar.py rom_traduzida.nds --original rom_japonesa.nds --checar
cmake --build build
build/KiraGameRecomp rom_traduzida.nds
```

O `scripts/patch_codigo.py` compara as duas ROMs e acha sozinho o código novo que o patch colocou (no patch da AGT
são duas funções, em 0x0208827c e 0x020882b4). Para trocar de idioma, rode o `preparar.py` de novo com a outra ROM
e compile.

Para aplicar o patch em inglês: baixe o patch em agtteam.net/kiragame e aplique na sua ROM japonesa (com o patcher do
site ou o xdelta). Nada do patch nem da ROM vai para este repositório.

### Mudou o texto do bin.txt? Rode o preparar.py de novo

O código gerado guarda os endereços dos textos e tabelas do ARM9. Quando o painel gera uma ROM com textos do
`bin.txt` mudados, o ARM9 muda junto: rode `python scripts/preparar.py <nova ROM> --original <ROM japonesa>` e
compile de novo. Se esquecer, o recomp avisa ao abrir ("o código do jogo foi gerado de outra ROM") em vez de
mostrar textos trocados. Mudanças só no `scenario.txt`, nas imagens ou nos capítulos não precisam disso.

## Gráficos melhores

**Resolução do 3D.** Os retratos e fundos do jogo são 3D (texturas em retângulos). Em *System Settings > Internal
resolution*, o 3D passa a ser desenhado até 4x maior (Auto acompanha o tamanho da janela). O texto e os menus 2D
continuam na resolução original por cima. A variável `EGG_3D_SCALE=1..4` força um valor.

**Texturas suaves.** Em *3D textures*, `Smooth` (padrão) amplia cada textura 4x com interpolação bicúbica quando o 3D
está acima de 1x: os retratos deixam de ficar pixelados. `Original` mantém os pixels do DS.

**Pacote de texturas HD.** Para trocar uma textura por uma versão sua:
1. Crie a pasta `mods/textures/dump` ao lado do executável e jogue. Cada textura nova vira `dump/<código>.png`
   (o código é o mesmo em qualquer PC e qualquer cena em que ela apareça).
2. Gere as versões HD em `mods/textures/` com `python scripts/texturas_hd.py caminho/mods/textures`
   (Lanczos; com `--metodo realesrgan --exe realesrgan-ncnn-vulkan.exe` usa IA, melhor para desenho de anime),
   ou edite/pinte você mesmo no GIMP.
3. Uma textura em `mods/textures/<código>.png` com 1 a 8 vezes o tamanho original substitui a do jogo. Mesmo tamanho
   serve para mudar roupa, cor, etc.; maior é HD. O log mostra `gx: texture ... replaced (4x)`.

Cenas paradas (a maior parte do jogo) não são redesenhadas a cada quadro, e o 3D é desenhado em faixas, uma por núcleo
do processador. Num PC fraco, se ficar lento, baixe a *Internal resolution*.

No Windows, o caminho é o mesmo do Egg of Time (llvm-mingw e SDL3); um guia próprio vem nas próximas etapas.

## Situação

| Etapa | Situação |
| --- | --- |
| Mapear as funções do jogo (ds-decomp) | Feito: 2.325 funções, sem overlays |
| Traduzir pra C | Feito: 114 mil instruções, nenhuma sem tradução |
| Inicializar e chegar na tela de título | **Feito**: logos, abertura, título e menu de modos |
| Toque na tela | Funciona (o jogo inteiro e o menu do sistema F1) |
| 3D com texturas (os retratos) | **Feito**: os sete formatos de textura do DS; retratos, menus e abertura aparecem |
| Iluminação 3D | Aproximada (cor do material, sem direção da luz) |
| ROM traduzida (inglês AGT, PT-BR) | **Feito**: `preparar.py --original`; testado com o patch v1.3 da AGT e com a tradução PT-BR até a história |
| 3D em alta resolução | **Feito**: até 4x, texturas suaves e pacote de texturas HD |
| Windows | **Compila** com MinGW (`cmake -DCMAKE_TOOLCHAIN_FILE=...`); ainda não testado num Windows |
| Som | Música e efeitos tocam (sequências do jogo pelo driver de som do Egg of Time). A captura de áudio do jogo (comando 17) é emulada: o som passa pelo efeito do jogo e sai pelos canais 1 e 3, como no DS (veja docs/ESTUDO.md) |
| Jogo do começo ao fim | Testado em partes: modo história, Kira Game completo, finais por resultado, modo solo |
| Modo VS (rede local) | Abre e mostra o aviso de erro de comunicação do próprio jogo, sem travar; jogar em rede está estudado em [docs/ONLINE.md](docs/ONLINE.md) |
| Android | **APK pronto** na página de Releases (versão "android", montado pelo GitHub, sem nada do jogo): pede a ROM e o código do jogo gerado com `scripts/jogo_android.py`. Veja [android/LEIA-ME.md](android/LEIA-ME.md) |

Detalhes do estudo em [docs/ESTUDO.md](docs/ESTUDO.md).

## Depuração

Variáveis de ambiente herdadas do Egg of Time, úteis pra testar sem janela (`SDL_VIDEO_DRIVER=dummy`):
`EGG_SHOTS=pasta` (prints das telas), `EGG_SHOT_MS`, `EGG_SHOT_FROM`, `EGG_AUTOKEYS="ms:TECLA:ms,..."` (teclas e toques automáticos), `EGG_TOUCH_POS`. Novo: `EGG_LOG_GX=1` registra os polígonos 3D de cada quadro, `EGG_3D_SCALE` força a escala do 3D, `EGG_LOAD_STATE=arquivo.state` começa de um save state. `EGG_AUTOKEYS` aceita até 512 entradas, `A`, `FF` (acelerar) e `SAVESTATE`.

## Créditos

- **[Egg of Time](https://github.com/power-pudu/egg-of-time)**, de Power Pudu: o recompilador (`tools/recomp/`), o runtime (`runtime/`), o `CMakeLists.txt` e `res/` vêm dele. Licença MIT. Mudanças pro Kira Game até aqui: endereços do sistema de threads (`runtime/thread.c`); texturas, lado da frente dos polígonos e cor dos materiais no 3D (`runtime/gx.c`, `runtime/video.c`); conquistas do Chrono Trigger só ligadas com a ROM dele (`runtime/main.c`); FFmpeg e RetroAchievements opcionais (`runtime/kira_stubs.c`); ROM padrão, hash da ROM e nomes das janelas.
- **[ds-decomp](https://github.com/AetiasHax/ds-decomp)**, de AetiasHax: análise do código do DS.
- Recomp do Kira Game: [LuisCodeMaster](https://github.com/LuisCodeMaster).

Projeto de fã, sem fins lucrativos e sem ligação com os donos de Death Note ou com a Konami.
