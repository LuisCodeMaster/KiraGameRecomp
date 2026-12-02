# Kira Game Recomp no Android

O APK é montado no **seu** computador, a partir da **sua** ROM, igual à versão de PC. Ele leva dentro o código
recompilado do jogo, então é só para os seus aparelhos: não publique o APK.

## O que precisa

- Os passos do PC já feitos: `preparar.py` rodado com a sua ROM (a que tem o patch PT-BR). As pastas
  `extract/` e `config/` precisam existir na raiz do repositório.
- Python 3 no PATH (o CMake chama o recompilador durante o build).
- Android Studio. No SDK Manager, aba *SDK Tools*, marque:
  - **NDK (Side by side)** 28.2.13676358
  - **CMake** 3.31.6
  - Android SDK Platform 35

## Montar o APK

Pelo Android Studio: *File > Open* na pasta `android/`, espere o Gradle sincronizar e use
*Build > Build App Bundle(s) / APK(s) > Build APK(s)*.

Pelo terminal, dentro de `android/`:

```
gradlew.bat assembleRelease        (Windows)
./gradlew assembleRelease          (Linux/macOS)
```

O APK sai em `android/app/build/outputs/apk/release/app-release.apk`. Ele vem assinado com a chave de
depuração do seu Android Studio, que é o que basta para instalar no seu próprio celular.

## No celular

1. Instale o APK. Permita a instalação de fontes desconhecidas, se o Android pedir.
2. Abra o **Kira Game** e toque em *Escolher ROM (.nds)*. Escolha a ROM já com o patch PT-BR. Ela é copiada
   para dentro do app uma vez só; depois disso o app abre direto no jogo.
3. Para trocar de ROM: *Informações do app > Armazenamento > Limpar armazenamento*. Isso apaga também os saves.

## Controles

- O toque na tela de baixo é a tela de toque do DS. O Kira Game inteiro se joga assim.
- **Voltar** abre e fecha as *Configurações do sistema*. No menu, toque na linha para escolher, toque no valor
  para mudar (o terço esquerdo volta, o resto avança), use as setas do topo para rolar e o rodapé para fechar.
- Controle Bluetooth ou USB funciona como no PC.
- O app fica em retrato, com as duas telas empilhadas.

## Onde ficam os arquivos

Saves, estados salvos, configurações e a pasta `mods/` ficam no armazenamento interno do app
(`/data/data/io.github.luiscodemaster.kiragame/files`).
