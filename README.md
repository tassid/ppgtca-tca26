# Relações Físicas do Ambiente Agrícola

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Google Earth Engine](https://img.shields.io/badge/Google%20Earth%20Engine-ativo-4285F4?logo=google&logoColor=white)](https://earthengine.google.com/)
[![Colab](https://img.shields.io/badge/Google%20Colab-notebooks-F9AB00?logo=googlecolab&logoColor=white)](https://colab.research.google.com/)
[![agrometeorologiapy](https://img.shields.io/pypi/v/agrometeorologiapy?label=agrometeorologiapy&color=2E7D32)](https://pypi.org/project/agrometeorologiapy/)

Material da disciplina **Relações Físicas do Ambiente Agrícola** do Programa de Pós-Graduação em Tecnologias Computacionais para o Agronegócio (PPGTCA), da Universidade Tecnológica Federal do Paraná (UTFPR), Câmpus Santa Helena.

O repositório funciona como um pequeno livro: cada aula tem um **roteiro** em Markdown, um **notebook** executável no Google Colab e, quando cabe, um **script** para o Code Editor do Google Earth Engine. Os cálculos agrometeorológicos usam a biblioteca [`agrometeorologiapy`](https://pypi.org/project/agrometeorologiapy/).

**Professor:** Prof. Dr. Fabrício Correia de Oliveira · [fcoliveira@utfpr.edu.br](mailto:fcoliveira@utfpr.edu.br)

---

## 📦 Projetos do Grupo — Sudoeste do Paraná (Anika Kennedy, Marlon Barbosa, Tassiane Anzolin)

| Projeto | Pasta | Tema | Entregáveis Principais |
|---|---|---|---|
| **P1** | [`p1/`](p1/) | Elementos meteorológicos ($T \to Q_g \to R_n \to ET_o$ PT) | [Artigo](p1/Artigo%20P1%20Sudoeste.docx) · [Notebook](p1/P1%20Sudoeste%20Final.ipynb) · [Resultados](p1/resultados/) |
| **P2** | [`p2/`](p2/) | Bases climáticas (POWER/ERA5/CHIRPS vs Xavier), 5 métodos de $ET_o$ e Balanço Hídrico | [Artigo RBClima](p2/Artigo_P2_RBClima_diagramado.docx) · [Slides](p2/Base%20de%20dados%20e%20m%C3%A9todo%20de%20ETo%20no%20balan%C3%A7o%20h%C3%ADdrico%20do%20Sudoeste%20do%20Paran%C3%A1.pptx) · [Notebook v13](p2/P2_Sudoeste_Chuva_ETo_BH_v13_executado.ipynb) |
| **P3** | [`p3/`](p3/) | MZA-FAO (Soja + Milho 2ª safra), Sucessão, ENOS, IBGE/ZARC e Sensibilidade (`AD`, P1, P2) | [Artigo RBClima](p3/Artigo_P3_Sudoeste_RBClima.docx) · [Slides (22)](p3/P3_Sudoeste_PR_visual.pptx) · [Roteiro](p3/roteiro-apresentacao-P3.docx) · [Notebook](p3/P3_Sudoeste_MZA_FAO.ipynb) · [Figuras](p3/figuras/) · [Resultados](p3/resultados/) |

---

## 🚀 Acesso rápido

| Aula | Tema | Roteiro | Notebook | Script GEE |
|---|---|---|---|---|
| 01 | Colab + Google Earth Engine: acesso, autenticação e fontes de dados | [📄 aula_01.md](roteiros/aula_01.md) | [![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/fcoliveira-utfpr/relacoes_fisicas_ambiente/blob/main/codigos_python/aula_01.ipynb) | [🌎 pr_tmed_def.js](roteiros/codigos_GEE/pr_tmed_def.js) |
| 02 | Radiação solar, temperatura e umidade do ar | [📄 aula_02.md](roteiros/aula_02.md) | [![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/fcoliveira-utfpr/relacoes_fisicas_ambiente/blob/main/codigos_python/aula_02.ipynb) | [🌎 radiacao.js](roteiros/codigos_GEE/radiacao.js) |
| 03 | Modelo da Zona Agroecológica da FAO (MZA-FAO) | [📄 aula_03.md](roteiros/aula_03.md) | [![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/fcoliveira-utfpr/relacoes_fisicas_ambiente/blob/main/codigos_python/aula_03.ipynb) | |
| 04 | O solo entre o clima e a produtividade (extra) | [📄 aula_04.md](roteiros/aula_04.md) | [![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/fcoliveira-utfpr/relacoes_fisicas_ambiente/blob/main/codigo_python/aula_04.ipynb) | [🌎 solo.js](roteiros/codigos_GEE/solo.js) |
| T1 | Trabalho da Aula 01: área de estudo no Sudoeste (Pato Branco, Francisco Beltrão e Dois Vizinhos) | [📄 aula_01.md](roteiros/aula_01.md) | [![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/tassid/relacoes_fisicas_ambiente/blob/main/codigos_python/trabalho_aula_01_sudoeste.ipynb) | |
| P1 | Projeto 1: Elementos meteorológicos (dez municípios do Sudoeste) | [📄 aula_02.md](roteiros/aula_02.md#5-a-cadeia-do-projeto-1-10-min) | [![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/tassid/relacoes_fisicas_ambiente/blob/main/codigos_python/projeto_01_sudoeste.ipynb) | |

> 💡 **Scripts GEE:** abra o arquivo `.js`, copie o conteúdo e cole em um script novo no [Code Editor](https://code.earthengine.google.com/). Depois, clique em **Run**.

---

## 📅 Cronograma

| Enc. | Data | Tipo | Conteúdo | Trabalho | Peso |
|---|---|---|---|---|---|
| 1 | 05/10/2026 | Expositiva | Colab + GEE: acesso, autenticação, primeiro script, fontes de dados | Ambiente configurado + área de estudo | |
| 2 | 19/10/2026 | | Sem aula (SICITE) | | |
| 3 | 26/10/2026 | Expositiva | Radiação solar, temperatura e umidade do ar | P1: Elementos meteorológicos | |
| 4 | 09/11/2026 | Apresentação | P1 | | 30% |
| 5 | 16/11/2026 | Expositiva | Modelos de chuva, evapotranspiração e balanço hídrico | P2: Chuva, ETo e BH | |
| 6 | 23/11/2026 | Apresentação | P2 | | 30% |
| 7 | 30/11/2026 | Expositiva | MZA-FAO: produtividade potencial e atingível | P3: Produtividade | |
| 8 | 07/12/2026 | Apresentação | P3 (integrando P1 e P2) | | 40% |
| 9 | 14/12/2026 | Expositiva | O solo entre o clima e a produtividade (extra) | | |

---

## 🧭 Como as aulas se conectam

Os projetos são **encadeados**: cada um usa os resultados do anterior, e a área de estudo escolhida no primeiro encontro é a mesma até o fim.

```mermaid
flowchart LR
    A1["Aula 01<br/>Colab + GEE"] --> A2["Aula 02<br/>Radiação, temperatura<br/>e umidade"]
    A2 --> P1(["P1 · Elementos<br/>meteorológicos"])
    P1 --> P2(["P2 · Chuva,<br/>ETo e BH"])
    P1 -- "Qg → n/N" --> A3["Aula 03<br/>MZA-FAO"]
    P2 -- "ETo, ETr" --> A3
    A3 --> P3(["P3 · Produtividade<br/>potencial e atingível"])
    P3 --> A4["Aula 04<br/>Solo, clima e<br/>produtividade"]

    classDef aula fill:#E3F2FD,stroke:#1565C0,color:#0D47A1
    classDef proj fill:#E8F5E9,stroke:#2E7D32,color:#1B5E20
    class A1,A2,A3,A4 aula
    class P1,P2,P3 proj
```

### Fluxo dos dados

```mermaid
flowchart LR
    subgraph Fontes["Fontes de dados"]
        X["BR-DWGD<br/>(Xavier)"]
        C["CHIRPS"]
        E["ERA5-Land"]
        T["TerraClimate"]
        M["MapBiomas<br/>Solo e Cobertura"]
        N["ANA<br/>(água disponível)"]
    end
    S["SIDRA/IBGE<br/>(produtividade)"]

    Fontes --> GEE["Google Earth Engine"]
    GEE --> COL["Google Colab<br/>agrometeorologiapy"]
    S --> COL
    GEE --> JS["Code Editor<br/>(scripts .js)"]
    COL --> FIG["Figuras, tabelas<br/>e relatórios"]
    JS --> MAP["Mapas interativos"]
```

---

## 📁 Estrutura do repositório

```
relacoes_fisicas_ambiente/
│
├── README.md                         ← este arquivo
│
├── codigos_python/                   ← notebooks das aulas (Colab)
│   ├── aula_01.ipynb                 · mapas climatológicos do Paraná
│   ├── aula_02.ipynb                 · Qo, balanço de radiação e amplitude térmica
│   ├── aula_03.ipynb                 · MZA-FAO passo a passo (Medianeira, soja)
│   ├── trabalho_aula_01_sudoeste.ipynb · trabalho da Aula 01 (Sudoeste)
│   ├── projeto_01_sudoeste.ipynb     · P1: dez municípios do Sudoeste
│   └── projeto_01_sudoeste_3municipios.ipynb · P1 rodado em 09/11 (3 municípios)
│
├── relatorio/                        ← Projeto 1 (P1)
│   ├── relatorio_p1_sudoeste.md      · relatório do P1 em formato de artigo curto
│   └── roteiro_apresentacao_p1.md    · roteiro da apresentação do P1
│
├── codigo_python/
│   └── aula_04.ipynb                 · solo × clima × água disponível × produtividade
│
└── roteiros/                         ← material de leitura das aulas
    ├── aula_01.md
    ├── aula_02.md
    ├── aula_03.md
    ├── aula_04.md
    │
    ├── codigos_GEE/                  ← scripts para o Code Editor
    │   ├── pr_tmed_def.js            · precipitação, temperatura e deficiência (PR)
    │   ├── radiacao.js               · Qo, Qg e Rn mensais (Brasil)
    │   └── solo.js                   · granulometria, textura, carbono, AD e CAD
    │
    ├── dados/                        ← séries usadas nos exemplos
    │   ├── xavier_-54.33_-24.86_2001_2025.csv     · Santa Helena, 2001–2025
    │   └── xavier_Medianeira-PR_20231001_125d.csv · Medianeira, soja 2023/24
    │
    └── imagens/                      ← figuras usadas nos roteiros
        ├── aula01_*.png
        ├── aula02_*.png
        ├── aula03_*.png
        └── aula04_*.png
```

```mermaid
graph TD
    R["📦 relacoes_fisicas_ambiente"] --> RD["📄 README.md"]
    R --> CP["📂 codigos_python"]
    R --> CP4["📂 codigo_python"]
    R --> RT["📂 roteiros"]

    CP --> N1["📓 aula_01.ipynb"]
    CP --> N2["📓 aula_02.ipynb"]
    CP --> N3["📓 aula_03.ipynb"]
    CP4 --> N4["📓 aula_04.ipynb"]

    RT --> M1["📄 aula_01.md"]
    RT --> M2["📄 aula_02.md"]
    RT --> M3["📄 aula_03.md"]
    RT --> M4["📄 aula_04.md"]
    RT --> GEE["📂 codigos_GEE"]
    RT --> DAD["📂 dados"]
    RT --> IMG["📂 imagens"]

    GEE --> J1["🌎 pr_tmed_def.js"]
    GEE --> J2["🌎 radiacao.js"]
    GEE --> J3["🌎 solo.js"]
    DAD --> D1["📊 xavier_Santa Helena.csv"]
    DAD --> D2["📊 xavier_Medianeira.csv"]
    IMG --> I["🖼️ figuras das aulas 01 a 04"]

    M1 -.-> N1
    M2 -.-> N2
    M3 -.-> N3
    M4 -.-> N4
    M1 -.-> J1
    M2 -.-> J2
    M4 -.-> J3
```

---

## ⚙️ Antes da primeira aula

1. **Conta Google**, de preferência a institucional.
2. **Registro no Earth Engine:** acesse [code.earthengine.google.com/register](https://code.earthengine.google.com/register), escolha **uso não comercial** e crie um projeto no Google Cloud. Anote o **ID do projeto**.
3. **Teste no Colab:**

```python
!pip install -q agrometeorologiapy
import ee
import agrometeorologiapy as amp

ee.Authenticate()
ee.Initialize(project='SEU-ID-DE-PROJETO')
print(ee.String('Earth Engine conectado!').getInfo())
```

> ⚠️ Em todos os notebooks, troque `ID_PROJETO` pelo ID do **seu** projeto antes de executar.

---

## 🗂️ Bases de dados

| Base | Variáveis | Resolução | Uso nas aulas |
|---|---|---|---|
| [BR-DWGD (Xavier et al.)](https://github.com/AlexandreCandidoXavier/BR-DWGD) | Chuva, Tmax, Tmin, Rs, UR, vento, ETo | 0,1°, diária | 02, 03, 04 |
| [CHIRPS](https://developers.google.com/earth-engine/datasets/catalog/UCSB-CHG_CHIRPS_PENTAD) | Precipitação | ~5,5 km, pêntadas | 01 |
| [ERA5-Land](https://developers.google.com/earth-engine/datasets/catalog/ECMWF_ERA5_LAND_MONTHLY_AGGR) | Temperatura do ar | ~11 km, mensal | 01 |
| [TerraClimate](https://developers.google.com/earth-engine/datasets/catalog/IDAHO_EPSCOR_TERRACLIMATE) | Balanço hídrico, ETP, deficiência | ~4 km, mensal | 01, 04 |
| [MapBiomas Solo](https://brasil.mapbiomas.org/) | Granulometria, textura, carbono | 30 m | 04 |
| [MapBiomas Cobertura](https://brasil.mapbiomas.org/) | Uso e cobertura (soja) | 30 m, anual | 04 |
| ANA | Água disponível no solo | vetorial | 04 |
| [SIDRA/IBGE (PAM)](https://sidra.ibge.gov.br/) | Rendimento das culturas | municipal, anual | 03, 04 |

---

## 📚 Referências principais

ALLEN, R. G.; PEREIRA, L. S.; RAES, D.; SMITH, M. **Crop evapotranspiration**: guidelines for computing crop water requirements. Rome: FAO, 1998. (Irrigation and Drainage Paper, 56).

DOORENBOS, J.; KASSAM, A. H. **Yield response to water**. Rome: FAO, 1979. (Irrigation and Drainage Paper, 33).

PEREIRA, A. R.; ANGELOCCI, L. R.; SENTELHAS, P. C. **Agrometeorologia**: fundamentos e aplicações práticas. Guaíba: Agropecuária, 2002.

XAVIER, A. C.; SCANLON, B. R.; KING, C. W.; ALVES, A. I. New improved Brazilian daily weather gridded data (1961–2020). **International Journal of Climatology**, v. 42, n. 16, p. 8390-8404, 2022.

---

<p align="center">
  <b>GAMBI-TEC</b> · Agrometeorologia, Recursos Hídricos e Ciência de Dados Ambientais<br/>
  UTFPR · Câmpus Santa Helena
</p>
