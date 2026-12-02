# Modo VS (sem fio) e jogo online: estudo

## Como o jogo conversa

O Modo VS usa a biblioteca **WM** da Nintendo: o rádio local do DS, o mesmo protocolo do *DS Download Play* e
das partidas com vários cartuchos. O ARM9 manda cada pedido pelo FIFO do PXI com a tag 10 (WM). O pedido é o
endereço de `{u16 id da função, u16 nº de argumentos, argumentos...}`. O ARM7 responde pela mesma tag com o
endereço de um `WMCallback` (`apiid`, `errcode`, `wlCmdID`, `wlResult`, `state`...). Esse `WMCallback` fica no
buffer de respostas que o `WM_Initialize` passou.

## O que o recomp faz hoje (runtime/pxi.c, `wm_request`)

O recomp responde como um DS sozinho na sala:
- cada pedido é marcado como aceito (bit 15 do id);
- o estado no buffer de status anda como no aparelho (IDLE, PARENT, SCAN);
- toda resposta é de sucesso;
- uma busca nunca acha anfitrião.

Na prática, *Modo VS > Criar partida* ou *Entrar na partida* mostra o aviso do próprio jogo, "Ocorreu um erro
de comunicação. Toque na tela", e o toque volta à Seleção de Modo. Antes disso, o jogo travava numa tela preta
esperando o rádio.

## O que falta para jogar em rede de verdade

1. **Emular a WM entre duas cópias do recomp.** Seria preciso tratar as funções que o jogo chama:
   - anfitrião: `SetParentParameter`, `StartParent`, `StartMP`, `SetMPData`;
   - convidado: `StartScan(Ex)`, `StartConnect`, `StartMP`, `SetMPData`.

   Além disso, entregar os quadros MP com o tempo do DS: um ciclo pai→filhos→pai a cada quadro de vídeo. O
   melonDS faz isso no modo LAN dele, com um "hub" que passa os pacotes entre as instâncias.
2. **Transporte.**
   - Em rede local, UDP direto: um recomp vira anfitrião e os outros acham ele por broadcast.
   - Pela internet, um servidor de retransmissão pequeno, já que os jogadores ficam atrás de NAT.
   - A WM aguenta alguns milissegundos de atraso por quadro, então a internet funciona com ping baixo (mesma
     cidade ou país) e falha com ping alto.
3. **Quantidade de jogadores.** No DS cada jogador tem o próprio cartucho e o próprio aparelho. Aqui cada um
   roda o próprio recomp com a própria ROM, que é o mesmo modelo.

**Estimativa:**
- a WM com MP em rede local é o grosso do trabalho (semanas);
- o servidor de retransmissão vem depois;
- o código do jogo não precisa mudar: tudo fica no runtime, no lugar do ARM7.

## Alternativa mais barata

Um "VS no mesmo aparelho", com os jogadores passando o celular, não usa rede. Mas o Kira Game esconde o papel de
cada jogador, então isso exigiria telas de "passe para o próximo jogador" que o jogo não tem. Ficaria como mod
de capítulo, não como recurso do recomp.
