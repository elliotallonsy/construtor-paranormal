# Fórmula para um móvel com cara de prop de RPG

Saiu de quatro rodadas com um revisor de arte, sempre com fotos da peça sozinha e dentro do cenário. As notas foram de 6,3 para 8,0 (isolado) e de 6,0 para 7,6 (em cena).

1. **Silhueta:** época e país reconhecíveis em um segundo, vista de cima. Um elemento quebra a caixa: frontão, corneta, braço curvo.
2. **Proporção:** primeiro a medida real, em centímetros. Exagerar no máximo 15%, e só na parte que identifica a peça.
3. **Peças:** de 5 a 12 partes com função (tampo, saia, pé, painel, ferragem). Tampo com 2 a 4 cm de sobra, base mais larga e escura.
4. **Materiais:** 2 ou 3, com claro e escuro bem separados. Um ponto claro pequeno chama o olho: papel, latão, louça.
5. **Textura e UV:** o veio corre no comprimento de cada tábua, e cada tábua começa num ponto diferente. Mesma escala por metro em tudo; em objeto de mesa, veio mais fino. Aro tem veio dando a volta. Metal e louça nunca têm veio.
6. **Cor:** base dessaturada, com variação de uns 12% entre as tábuas. A sombra puxa para o roxo frio, a luz para o âmbar, e o topo é mais claro. Cor forte só no detalhe.
7. **Desgaste:** só onde mão, pé ou água tocam, em até 20% das quinas e com falhas. Nada de contorno contínuo nem mancha em nuvem.
8. **História:** um detalhe legível (rótulo, nome, texto, foto) e um sinal de uso (vela gasta, fatia faltando, gaveta).
9. **Teste em cena:** o topo tem que se soltar do piso, ler bem pequeno na tela, sem atravessar nem flutuar.
10. **Evitar:** bola como enfeite, cano de espessura igual, reflexo em faixa dura, cera ou vidro acesos, lasca feita de geometria, orgânico feito de esferas.

## Onde fica no código

- `props/`: as texturas, geradas por `blender/fazer_props.py`. R é o claro e escuro pintado, G a variação de cor, B o desgaste.
- `movMat`, em `index.html`: a pintura (rampa de cor, quina gasta, sombra de contato, luz no topo).
- `craft`: a oficina. `b` caixa chanfrada, `l` torneado, `m` moldura, `e` recorte, `p` tubo, `loft` corpo que afina, `cush`, `pil` e `cloth` para tecido.
- `MODELS`: uma receita por objeto, em centímetros. `ob(...)` põe a peça no catálogo; `SURF` diz a altura em que outras coisas pousam nela; `GLOWS`, se ela acende.
- `abre`: a parte que se mexe (`{eixo,piv,ang}` gira, `{desl}` corre). `porta` e `drawer` já usam. `vao` é o corpo que fica oco quando aberto, e o recheio vai em `if(o.vazado)`. O número do objeto entra em `ABRE`, e em `TAMPA` se algo em cima impede de abrir.
- `barro`: peça esculpida em `blender/esculpir.py`. O relevo fino das penas é textura (`props/asa-*`), não polígono.
