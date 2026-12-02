# Plano

## Etapa 1: tela de título (feita)
- Runtime do Egg of Time trazido inteiro, com os endereços do sistema de threads do Kira Game:
  `OSi_ThreadInfo` em `0x020a3d64`, salvar/restaurar o divisor em `0x0200a66c` e `0x0200a6ac`.
- Resultado: logos da Konami, abertura do caderno, tela de título e, tocando na tela, o menu de modos.

## Etapa 1b: limpeza do runtime (parte feita)
- Feito: FFmpeg e RetroAchievements (libcurl) viraram opcionais (`KIRA_EXTRAS`), com `runtime/kira_stubs.c` no
  lugar; nomes das janelas e mensagens; hash da ROM do Kira Game no lugar das do Chrono Trigger.
- Falta: tirar o código do Chrono que continua compilado mas parado (widescreen do mapa, minimapa, Steam,
  conquistas, patches do jogo).

## Etapa 2: retratos (3D com texturas) (feita)
- Texturas nos sete formatos do DS (A3I5, 4, 16 e 256 cores, 4x4 comprimido, A5I3, cor direta), repetição e
  espelhamento, cor 0 transparente, matriz de textura, modulate e decal, com perspectiva correta.
- Mapeamento dos slots de textura e de paleta na VRAM (`runtime/video.c`).
- Lado da frente dos polígonos corrigido (o Egg of Time tinha invertido, sem efeito no Chrono).
- Cor dos materiais (DIF_AMB, SPE_EMI) usada como iluminação aproximada.
- Resultado: a abertura com o Ryuk, as telas de cima dos menus e os retratos do modo história.

## Etapa 3: som
- Ver se o Kira Game usa o mesmo driver de som (SDAT) que o runtime do Egg of Time reimplementa.

## Etapa 4: jogo completo
- Toque, saves, menus, partidas do Kira Game. Testes do começo ao fim.

## Etapa 5: Android
- Compilar o mesmo C para ARM64 com SDL3, com a tela de toque mapeada pro celular.

## Depois
- Resolução maior, retratos em HD, layout das telas, tradução sem limite de espaço, mods.
