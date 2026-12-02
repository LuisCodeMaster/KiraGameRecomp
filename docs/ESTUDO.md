# Estudo de viabilidade (dezembro de 2026)

Feito com o código do jogo (arm9.bin, arm7.bin, cabeçalho) extraído de um cartucho.

## O código

- Código principal (ARM9): 656 KB, carregado em `0x02000000`, entrada em `0x02000800`.
- **Sem overlays**: o jogo inteiro fica num bloco só. Mais simples que o Chrono Trigger DS, que troca pedaços de código por cena.
- Não é comprimido.
- NitroSDK 3.2 (versão `0x03027531` nos parâmetros do módulo).
- ds-decomp 0.12.1 encontrou **2.325 funções** (quase todas ARM, poucas Thumb), cobrindo cerca de 99% da seção de código.

## A tradução pra C

Recompilador do Egg of Time, adaptado:

- **114 mil instruções** traduzidas em menos de 2 segundos.
- Antes das adaptações, 3 instruções ficavam sem tradução (`ldm ... ^`). Eram a troca de contexto de threads do NitroSDK, a mesma que o Egg of Time substitui por corrotinas. Endereços no Kira Game:
  - `OS_SaveContext`: `0x020053ac`
  - `OS_LoadContext`: `0x020053f8`
  - troca de thread na interrupção (ITCM): `0x01ff8058` (o mesmo endereço do Chrono Trigger DS)
  - salvar e restaurar o divisor/raiz: `0x0200a66c` e `0x0200a6ac`
- Com essas três trocas em `tools/recomp/overrides.txt`, **nenhuma instrução fica sem tradução**.
- Os arquivos C gerados **compilam sem erro** com o clang.

## O que o jogo usa do DS

Contando os acessos a registradores de hardware no código traduzido:

| Parte | Acessos | Observação |
| --- | --- | --- |
| Motor 3D (geometria) | 106 | Retratos NSBMD. Precisa de **texturas**, que o runtime do Egg of Time ainda não tem. |
| Bancos de VRAM | 104 | |
| Motores 2D A e B | 72 | O Egg of Time já tem. |
| Divisor e raiz | 43 | O Egg of Time já tem. |
| Cartão, DMA, timers, IPC | 32 | O Egg of Time já tem. |
| Rede local (biblioteca WM) | 48 menções | Modo VS. Fica de fora no começo. |

## Conclusão

A parte mais arriscada, transformar o código em C, funciona. O trabalho que sobra está no runtime, principalmente o 3D com texturas dos retratos.


## Som (dezembro de 2026)

**Resolvido.** As notas paravam no primeiro quadro porque o substituto de `sound_mod_sample` em
`runtime/kira_stubs.c` (usado quando o recomp é compilado sem FFmpeg, o padrão) devolvia -1. O `snd.c` guarda
ali o id do mod + 1 e trata 0 como "sem substituição"; com -1, cada nota tocava um "mod" sem dados e o mixer
(`mix_mod` em `spu.c`) desligava o canal. Agora devolve 0 e a música e os efeitos tocam (testado na abertura, em
diálogos da história e no Kira Game: de 7 a 16 canais, pico entre 0,25 e 0,82).

O resto que parecia suspeito é normal:
- o comando 4 (pausar) com 1 logo depois de preparar o player 0 é do próprio jogo: ele prepara duas sequências,
  deixa a primeira pausada e a solta depois com outro comando 4 (valor 0);
- comandos 22, 25 e 26 com o 14 e o 17 nos canais 1 e 3: o jogo liga a captura de áudio (`SND_SetupCapture`)
  e manda a saída final pelos canais 1 e 3, que tocam o que foi capturado (o esquema de efeito/amostragem do
  NNS). Agora é emulada (spu.c): a mistura sem os canais 1 e 3 é gravada nos buffers da RAM (0x020a86e0 e
  0x020a8ee0, 1024 amostras PCM16 cada, no ritmo do canal), o alarme 0 avisa o ARM9 a cada meia volta para ele
  mexer no buffer, e o que sai nos alto-falantes é o que os canais 1 e 3 tocam de volta, como no aparelho
  (uns 30 ms de atraso, também como no aparelho). Na abertura o efeito do jogo deixa o som igual (correlação
  0,995 com a mistura direta); se alguma cena aplicar filtro ou eco, agora ele aparece. Estados salvos antes
  disso não têm o bloco `spu_capture` e voltam a tocar a mistura direta.

Para conferir: `EGG_LOG_SPU=1` mostra os canais e o pico a cada segundo; `EGG_WAV=arquivo.wav` grava a saída.
