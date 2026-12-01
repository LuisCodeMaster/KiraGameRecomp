# Plano

## Etapa 1: tela de título
- Trazer o runtime do Egg of Time (SDL3), tirando o que é específico do Chrono Trigger: widescreen do mapa, minimapa, conquistas, Steam, patches do jogo.
- Trocar as constantes do Chrono pelas do Kira Game (endereços do divisor em `thread.c`, código do jogo, tipo de save).
- Inicializar: carregar o ARM9, copiar o cabeçalho pra `0x027FFE00` e chamar a entrada `0x02000800`.
- Meta: o logo e a tela de título em 2D, sem 3D e sem som.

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
