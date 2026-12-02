# Kira Game Recomp no Android

Há dois jeitos de ter o app. Os dois precisam da **sua** ROM com o patch PT-BR.

## 1. APK pronto (o mais fácil)

O GitHub monta o APK a cada mudança: página de Releases, versão **android**, arquivo
`KiraGameRecomp-android.apk`. Esse APK só tem o runtime, nada do jogo. Por isso, na primeira abertura, o app
pede dois arquivos e guarda os dois dentro dele:

1. **A ROM** (`.nds`, já com o patch PT-BR).
2. **O código do jogo**, `libeggoftime_game.so` para Android. Ele é gerado da sua ROM, então é só seu: não
   publique. Para gerar, no PC, com a ROM preparada (`scripts/preparar.py`) e o NDK do Android Studio instalado:

   ```
   python scripts/jogo_android.py
   ```

   O arquivo sai na raiz do repositório. Copie para o celular e escolha ele quando o app pedir.

Rodou o `preparar.py` de novo (ROM nova, `bin.txt` mudado)? Gere o `.so` de novo e troque no app em
*Informações do app > Armazenamento > Limpar armazenamento*. Isso apaga também os saves.

## 2. APK completo montado no seu PC

Com `extract/` e `config/` na raiz (`preparar.py` rodado), o build local já põe o código do jogo dentro do APK,
e o app só pede a ROM. Esse APK é só seu.

- Instale o Android Studio. No SDK Manager, aba *SDK Tools*, marque **NDK (Side by side)** 28.2.13676358,
  **CMake** 3.31.6 e Android SDK Platform 35.
- Deixe o Python 3 no PATH.
- *File > Open* na pasta `android/` e use *Build > Build App Bundle(s) / APK(s) > Build APK(s)*. Ou, dentro de
  `android/`, rode `gradlew.bat assembleRelease`. O APK sai em `android/app/build/outputs/apk/release/`.

Os dois APKs usam a mesma assinatura (`android/kiragame.keystore`, chave pública do projeto). Assim um instala
por cima do outro sem perder os saves.

## Controles

- O toque na tela de baixo é a tela de toque do DS. O Kira Game inteiro se joga assim.
- **Voltar** abre e fecha as *Configurações do sistema*. No menu:
  - toque na linha para escolher;
  - toque no valor para mudar (o terço esquerdo volta, o resto avança);
  - as setas do topo rolam a lista;
  - o rodapé fecha.
- Controle Bluetooth ou USB funciona como no PC.
- O app fica em retrato, com as duas telas empilhadas.

## Onde ficam os arquivos

A ROM, o código do jogo, os saves, os estados salvos, as configurações e a pasta `mods/` ficam no
armazenamento interno do app (`/data/data/io.github.luiscodemaster.kiragame/files`).
