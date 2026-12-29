# Construtor de mapas paranormais

Editor 3D de mapas para mesas de RPG de Ordem Paranormal, direto no navegador. Projeto de fã, sem ligação oficial.

**Abrir:** https://elliotallonsy.github.io/construtor-paranormal/

## O que faz

- Grade infinita, em que cada quadrado vale 1,5 m
- Chão e paredes de madeira ou cinza, por clique, linha, área ou sala fechada
- Vãos de porta e janela em qualquer ponto da parede, de 30 em 30 cm
- Apagar, desfazer e refazer
- Vários mapas, salvos sozinhos no navegador
- Baixar e abrir mapas em arquivo, em **Mapas**

## Controles

| Ação | Controle |
|---|---|
| Usar a ferramenta | Botão esquerdo |
| Olhar ao redor | Segurar o scroll ou o botão direito |
| Girar em volta do centro | Alt + scroll |
| Andar e virar | W A S D, Q E |
| Mover arrastando | Espaço + botão esquerdo |
| Zoom | Scroll |
| Ferramentas | 1 a 6 |
| Vista de cima, paredes baixas, grade, enquadrar, som | T, H, G, F, M |
| Desfazer, refazer | Ctrl+Z, Ctrl+Y |

## Código

O jogo está em `index.html`, sem etapa de build. As texturas e molduras de madeira ficam em `madeira/` e foram feitas no Blender com `blender/fazer_madeira.py`. O 3D usa three.js e os sons são gerados na hora pelo navegador.
O site é a branch `main`: cada envio atualiza a página em alguns minutos.
