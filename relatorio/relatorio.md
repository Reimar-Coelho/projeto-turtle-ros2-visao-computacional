# Relatório Técnico — Turtle Draw

## Objetivo

Construir, do zero, uma pipeline de visão computacional que extrai o contorno da silhueta de uma imagem (`dog.jpg`, um buldogue francês escuro sobre fundo claro) e um pacote ROS 2 que faz a tartaruga do `turtlesim` percorrer esse contorno, desenhando-o. Conforme as regras, OpenCV é usado **apenas** para carregar a imagem; todo o processamento é feito com NumPy.

## Pipeline de visão computacional

**1. Recorte (ROI) + reamostragem.** A foto (1280×720) tem muita parede vazia à direita e uma faixa de chão com sombra embaixo. A sombra é escura e se conecta à silhueta, distorcendo o contorno. Recortei a região de interesse (`topo=0.09`, `baixo=0.15`, `esq=0.15`, `dir=0.48`), eliminando sombra e fundo irrelevante. Em seguida reduzo a imagem por decimação (`FATOR=4`): como a convolução, a morfologia e o rastreamento são feitos com loops em Python, processar a imagem cheia seria lento; o downscale também simplifica o contorno (menos teleports).

**2. Tons de cinza.** A borda vem da variação de **intensidade**, não de cor. Uso a luminância BT.601 (`0.299R + 0.587G + 0.114B`), que pondera os canais conforme a sensibilidade do olho humano, reduzindo de 3 canais para 1.

**3. Suavização Gaussiana.** Detectores de borda amplificam ruído. Suavizo com um kernel Gaussiano construído à mão (pesos maiores no centro), aplicado por convolução manual com padding por replicação de borda. Escolhi Gaussiana em vez de média simples por preservar melhor as bordas reais enquanto remove a textura fina dos tijolos do fundo.

**4. Detecção de bordas — Sobel.** Estimo o gradiente em X e Y com dois kernels 3×3 e calculo a magnitude `sqrt(gx²+gy²)`, que mede a força da borda. O Sobel é o entregável de detecção de bordas, mas marca **todas** as bordas (inclusive o fundo) e não forma um caminho fechado — por isso ele não é usado diretamente como caminho da tartaruga.

**5. Segmentação por Otsu.** Como o cachorro é escuro sobre fundo claro, segmento por intensidade. Em vez de um limiar fixo, uso o método de **Otsu**, que escolhe automaticamente o limiar que maximiza a variância entre as classes escuro/claro. Adicionei uma margem (`t − 15`) para tornar o limiar mais estrito e descartar o cinza da sombra (mais claro que a pelagem preta) que ainda escapava perto das patas.

**6. Morfologia + maior componente conexo.** Aplico fechamento (fecha buracos) e abertura (remove pontos soltos). Depois mantenho apenas o **maior componente conexo** (busca em profundidade, conectividade-8), descartando manchas residuais do fundo. Por fim, um fechamento mais forte (kernel 9) "costura" as regiões claras que pertencem ao cão mas saíram da máscara — o peitoral branco e a coleira —, deixando a base do contorno cheia.

**7. Rastreamento de contorno (Moore).** Esta é a etapa central. Em vez de extrair pontos soltos (que, ligados fora de ordem, geram riscos), sigo a borda **em ordem**, pixel a pixel, pelo algoritmo de Moore-Neighbor Tracing: a partir do primeiro pixel da silhueta, examino a vizinhança-8 em sentido horário até voltar ao início, produzindo uma sequência **ordenada e fechada**.

**8. Simplificação + mapeamento.** Subamostro o contorno (1 a cada `PASSO=3`) para reduzir o número de teleports e garanto o fechamento do caminho. Mapeio os pixels para o espaço do turtlesim (0–11) preservando a proporção, centralizando o desenho e **invertendo o eixo Y** (na imagem Y cresce para baixo; no turtlesim, para cima). O resultado é exportado em `pontos.json`.

## Pacote ROS 2

O nó `turtle_controller` carrega o `pontos.json` (instalado em `share/turtle_draw/`) e usa dois serviços do turtlesim: `/turtle1/set_pen` (liga/desliga a caneta) e `/turtle1/teleport_absolute` (move para uma posição). Ele vai até o primeiro ponto com a caneta desligada, liga a caneta e percorre o contorno em ordem. Optei por **teleport** em vez de controle por velocidade (`cmd_vel`) porque o caminho já está ordenado e o teleport produz um traço fiel, sem o erro acumulado de um controlador proporcional.