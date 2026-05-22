# Turtle Draw — Visão Computacional + ROS 2

[Vídeo de demonstração](https://youtu.be/igh08EO9l_4)

Pipeline de visão computacional **feita do zero** que extrai o contorno da silhueta de uma imagem (`dog.jpg`) e um pacote **ROS 2** que faz a tartaruga do `turtlesim` desenhar esse contorno na tela.

Ponderada de Robótica e Visão Computacional.

![contorno no turtlesim](relatorio/contorno_turtlesim.png)

## Estrutura

```text
projeto-turtle-ros2-visao-computacional/
├── dog.jpg                       # imagem de entrada
├── notebook/
│   └── pipeline_visao.ipynb      # pipeline de visao (etapas 1-12) + visualizacoes
├── ros2_ws/
│   └── src/turtle_draw/
│       ├── turtle_draw/
│       │   └── turtle_controller.py   # no que desenha no turtlesim
│       ├── data/pontos.json      # contorno exportado pela pipeline
│       ├── package.xml
│       └── setup.py
└── relatorio/
    ├── relatorio.md              # relatorio tecnico (2 paginas)
    └── roteiro_video.md          # roteiro do screencast
```

## Pipeline de visão (resumo)

`carregar → recorte (ROI) + downscale → tons de cinza → suavização Gaussiana → Sobel → limiar de Otsu → morfologia → maior componente conexo → rastreamento de contorno (Moore) → simplificação → mapeamento para o turtlesim → exporta pontos.json`

Só o **carregamento** da imagem usa OpenCV (`cv2.imread`). Todo o resto é implementado à mão com NumPy; Matplotlib só visualiza. Detalhes e justificativas em [relatorio/relatorio.md](relatorio/relatorio.md) e nos markdowns do próprio notebook.

## Dependências

- **ROS 2 Humble** (`/opt/ros/humble`) com `turtlesim`
- **Python 3** com `numpy`, `opencv` (só para `imread`), `matplotlib`, `jupyter`

## Como executar

### 1. Gerar o contorno (notebook)

```bash
cd notebook
jupyter notebook   # abra pipeline_visao.ipynb e rode todas as celulas (Run All)
```

A última célula salva `ros2_ws/src/turtle_draw/data/pontos.json`. Os parâmetros de ajuste estão no topo das células: `FATOR` (downscale), recorte (`baixo`, `esq`, `dir`), `MARGEM_LIMIAR` (Otsu) e `PASSO` (simplificação).

### 2. Compilar o pacote ROS 2

```bash
cd ros2_ws
source /opt/ros/humble/setup.bash
colcon build --packages-select turtle_draw
source install/setup.bash
```

> Re-execute `colcon build` sempre que regenerar o `pontos.json` no notebook, pois ele é instalado para `share/turtle_draw/`.

### 3. Desenhar (2 terminais)

**Terminal 1 — turtlesim:**
```bash
source /opt/ros/humble/setup.bash
ros2 run turtlesim turtlesim_node
```

**Terminal 2 — controlador:**
```bash
cd ros2_ws
source /opt/ros/humble/setup.bash
source install/setup.bash
ros2 run turtle_draw turtle_controller
```

A tartaruga vai até o primeiro ponto com a caneta desligada, liga a caneta e percorre o contorno em ordem, desenhando a silhueta do cachorro.
