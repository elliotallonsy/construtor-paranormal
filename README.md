# Construtor de mapas paranormais

Editor 3D de mapas para mesas de RPG de Ordem Paranormal, direto no navegador. Projeto de fã, sem ligação oficial.

**Abrir:** https://elliotallonsy.github.io/construtor-paranormal/

## O que faz

- Grade infinita, em que cada quadrado vale 1,5 m
- Até quatro andares, com escadas e painel para ocultar andares e telhados. **Subir casa** repete as paredes de fora no andar seguinte
- Fachadas americanas (tábua horizontal, ripa e junta, telha de madeira, pedra), papéis de parede, azulejo, carpete, vinil xadrez e deque
- Pisos: liso, concreto e madeira clássica ou moderna em quatro padrões
- Paredes: pintada, concreto, tijolo, bloco cerâmico, bloco de concreto e madeira clássica ou moderna, com um material de cada lado se quiser
- Rua: asfalto novo, gasto, trincado, remendado e com faixas pintadas; seis tipos de calçada, com meio-fio automático
- Pincel de terra: pinta livre, sem seguir a grade, com terra batida, pedras ou lama; traço cheio, falhado ou rastro de carro; tamanho de 0,4 a 8 m
- Externo: grama, seis cercas e três muros, todos com portão. Dois portões seguidos viram um portão duplo
- Telhados: shingle, metal, varanda com colunas automáticas, reto e de barro. Um clique cobre a casa inteira
- Objetos: poste com fiação automática, placas, hidrante, caixa de correio, lata de lixo, sedã antigo, letreiro de motel, bomba de gasolina, pinheiro, árvores, arbusto, lápide e cruz
- Céu: dia, nublado, fim de tarde, noite, neblina e tabuleiro (fundo preto). O desgaste das superfícies é ajustável
- Mapa de exemplo com motel, posto, casa de dois andares e cemitério, em **Mapas**
- Transição quebrada quando pintura, concreto e tijolo se encontram na mesma linha
- Cores próprias para cada material, porta e janela
- Construção por clique, linha, área ou sala fechada
- Cinco portas e cinco janelas que abrem, em qualquer ponto da parede, de 30 em 30 cm. A porta escolhe sozinha para onde abrir: para dentro do cômodo e contra a parede mais próxima
- Três portões de garagem: seccionado, de enrolar e basculante
- Apagar, desfazer e refazer
- Vários mapas, salvos sozinhos no navegador
- Baixar e abrir mapas em arquivo, em **Mapas**

## Controles

| Ação | Controle |
|---|---|
| Usar a ferramenta | Botão esquerdo |
| Olhar ao redor | Segurar o scroll ou o botão direito |
| Girar em volta do centro | Alt + scroll |
| Andar | W A S D |
| Subir e descer | Espaço, Ctrl ou C |
| Abrir portas, janelas e portões | E |
| Virar a porta sob o cursor ou girar o piso | R |
| Personalizar a parede sob o cursor | P |
| Mover arrastando | Shift + scroll |
| Zoom | Scroll |
| Ferramentas | 1 a 9 e 0 |
| Pincel de terra | [ e ] mudam o tamanho, Shift liga ao último traço, X limpa |
| Telhados, céu | J, L |
| Trocar de andar | Page Up, Page Down |
| Vista de cima, paredes baixas, grade, enquadrar, som | T, H, G, F, M |
| Desfazer, refazer | Ctrl+Z, Ctrl+Y |

## Código

O jogo está em `index.html`, sem etapa de build. As texturas e molduras de madeira ficam em `madeira/` e foram feitas no Blender com `blender/fazer_madeira.py`. Concreto, tijolo e outros padrões ficam em `acabamentos/` (`blender/fazer_acabamentos.py` e `blender/fazer_conjunto2.py`). As cercas e os portões ficam em `externo/`. Asfalto, calçadas e terra ficam em `rua/` (`blender/fazer_rua.py`). Telhas e blocos vêm de `blender/fazer_telhado.py`. O conjunto americano fica em `americano/` e é calculado em Python puro por `blender/fazer_americano.py`. Portas e janelas ficam em `portas/`, feitas com `blender/fazer_portas.py`. O 3D usa three.js e os sons são gerados na hora pelo navegador.
O site é a branch `main`: cada envio atualiza a página em alguns minutos.
