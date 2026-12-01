# Kira Game Recomp

Recompilação estática de **Death Note: Kira Game** (Nintendo DS, Japão, `A6DJ`) para rodar nativo no PC e, depois, no Android.

O código de máquina ARM do jogo é traduzido para C antes de rodar, e um runtime faz o papel do hardware do DS. Não é um emulador.

> **Em desenvolvimento, ainda não roda.** Hoje o projeto transforma o código do jogo em C que compila sem erros. O runtime (vídeo, 3D, som, toque) é a próxima etapa. Veja [docs/PLANO.md](docs/PLANO.md).

## Este repositório não tem nada do jogo

Aqui só ficam as ferramentas e o runtime. O código traduzido, as imagens e os textos são gerados no seu PC a partir da **sua** ROM, tirada do seu cartucho. Não peça nem compartilhe ROMs.

## Como usar (por enquanto)

Precisa de: Python 3, o [ds-decomp](https://github.com/AetiasHax/ds-decomp/releases) (`dsd`, testado com a versão 0.12.1) e, para conferir o resultado, o clang ou o gcc.

1. Coloque o `dsd` em `tools/dsd/` (ou no PATH).
2. Rode:
   ```
   python scripts/preparar.py caminho/da/sua/rom.nds --checar
   ```
3. O C gerado aparece em `gen/` (fica só no seu PC).

Use a ROM original, sem patch de tradução: os patches mudam o código do jogo.

## Situação

| Etapa | Situação |
| --- | --- |
| Mapear as funções do jogo (ds-decomp) | Feito: 2.325 funções, sem overlays |
| Traduzir pra C | Feito: 114 mil instruções, nenhuma sem tradução |
| O C gerado compila | Feito |
| Runtime: inicializar e chegar na tela de título | Próximo passo |
| 3D com texturas (os retratos) | A fazer |
| Som | A fazer |
| Modo VS (rede local) | Fora do escopo por enquanto |
| Android | Depois do PC |

Detalhes do estudo em [docs/ESTUDO.md](docs/ESTUDO.md).

## Créditos

- **[Egg of Time](https://github.com/power-pudu/egg-of-time)**, de Power Pudu: o recompilador (`tools/recomp/`) e os cabeçalhos do runtime (`runtime/`) vêm dele, com adaptações. Licença MIT.
- **[ds-decomp](https://github.com/AetiasHax/ds-decomp)**, de AetiasHax: análise do código do DS.
- Recomp do Kira Game: [LuisCodeMaster](https://github.com/LuisCodeMaster).

Projeto de fã, sem fins lucrativos e sem ligação com os donos de Death Note ou com a Konami.
