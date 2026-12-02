# Plano

## Etapa 1: tela de título (feita)
- Runtime do Egg of Time trazido inteiro, com os endereços do sistema de threads do Kira Game:
  `OSi_ThreadInfo` em `0x020a3d64`, salvar/restaurar o divisor em `0x0200a66c` e `0x0200a6ac`.
- Resultado: logos da Konami, abertura do caderno, tela de título e, tocando na tela, o menu de modos.

## Etapa 1b: limpeza do runtime
- Tirar o que é só do Chrono Trigger: widescreen do mapa, minimapa, conquistas, Steam, cutscenes em vídeo
  (FFmpeg) e RetroAchievements (libcurl), pra compilar no Windows com menos dependências.
- Trocar os nomes e textos "Egg of Time" das janelas e mensagens.

## Etapa 2: retratos (3D com texturas)
- Completar o motor 3D: texturas, paletas de textura, transparência.
- Meta: uma cena da história com o retrato do personagem certo.

## Etapa 3: som
- Ver se o Kira Game usa o mesmo driver de som (SDAT) que o runtime do Egg of Time reimplementa.

## Etapa 4: jogo completo
- Toque, saves, menus, partidas do Kira Game. Testes do começo ao fim.

## Etapa 5: Android
- Compilar o mesmo C para ARM64 com SDL3, com a tela de toque mapeada pro celular.

## Depois
- Resolução maior, retratos em HD, layout das telas, tradução sem limite de espaço, mods.
