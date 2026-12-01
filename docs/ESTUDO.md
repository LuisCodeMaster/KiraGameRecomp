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
