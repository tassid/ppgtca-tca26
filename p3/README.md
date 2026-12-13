# Projeto 3 (P3) — MZA-FAO: Produtividade Potencial, Atingível e Incertezas (Soja + Milho 2ª Safra) no Sudoeste do Paraná

**Disciplina:** Relações Físicas do Ambiente Agrícola (TCA26 — PPGTCA/UTFPR)  
**Grupo:** Anika Kennedy, Marlon Barbosa, Tassiane Anzolin  
**Orientador:** Prof. Dr. Fabrício Correia de Oliveira  

## Escopo
Aplicação do **Modelo da Zona Agroecológica da FAO (MZA-FAO)** para **Soja** (ciclo 125 dias, 11 datas decendiais de `11/09` a `21/12`, 24 safras `2001/02–2024/25`, **2.640 ciclos**) e **Milho 2ª safra** (ciclo 120 dias, 9 datas decendiais de `01/01` a `21/03`, 25 safras `2001–2025`, **2.250 ciclos**) nos 10 municípios do Sudoeste do Paraná (Palmas a Capanema), integrando:
- **Sucessão Soja → Milho 2ª safra** (2.640 pares) e climatologia de geadas ($T_{\min} \le 2\,^\circ\text{C}$);
- **Estatística inferencial e ENOS** (Kruskal–Wallis/Dunn–Holm, ANOVA/Tukey, regressões quadráticas, NOAA CPC ONI e tendências Mann–Kendall);
- **Validação empírica frente ao IBGE/PAM (SIDRA 2002–2025)** com remoção de tendência tecnológica, Eficiência Agrícola ($EA$), *Yield Gap* e comparação direta com o **ZARC (MAPA)**;
- **Análise de sensibilidade e propagação de incertezas (P1 + P2 → P3):** água disponível no solo (`AD = 0,8 / 1,0 / 1,2 mm/cm`), `CAD` fixa 50 mm vs crescente com $Z_r$, função de pedotransferência **Saxton & Rawls (2006)**, $C_c$ no milho (`0,35–0,55`), $k_y$ na maturação (`0,2` vs `1,25`), fontes/métodos de $ET_o$ da P2 e propagação de $Q_g$ da P1.

## Entregáveis Finais
- [`Artigo_P3_Sudoeste_RBClima.docx`](Artigo_P3_Sudoeste_RBClima.docx) — Artigo científico completo diagramado no padrão RBClima (10 figuras 300 dpi, 1 Quadro, 5 Tabelas, 14 referências).
- [`P3_Sudoeste_PR_visual.pptx`](P3_Sudoeste_PR_visual.pptx) — Apresentação visual UTFPR/PPGTCA (22 slides: 18 principais + 4 extras de apoio à arguição).
- [`roteiro-apresentacao-P3.docx`](roteiro-apresentacao-P3.docx) — Roteiro falado (~17 min 30 s, divisão Anika/Marlon/Tassiane + banco de 15 perguntas de arguição).
- [`P3_Sudoeste_MZA_FAO.ipynb`](P3_Sudoeste_MZA_FAO.ipynb) — Notebook completo já executado (compatível com Colab/GEE e com todas as figuras embutidas).

## Estrutura de Pastas
- [`figuras/`](figuras/) — 10 figuras padronizadas em 300 dpi (`fig01` a `fig10`).
- [`resultados/`](resultados/) — 56 tabelas CSV geradas pelo pipeline + [`auditoria_cruzada_p3.md`](resultados/auditoria_cruzada_p3.md).
- [`scripts/`](scripts/) — Motor `mza_fao.py` (46/46 testes unitários aprovados) e scripts modulares `s01` a `s11`.
- [`dados/`](dados/) — Séries climáticas diárias e decendiais (2001–2025), IBGE/PAM (SIDRA), NOAA CPC ONI, ZARC PR e referências da P2.

## Principais Resultados Numéricos
- **Inversão altitudinal (C3 vs C4):** Soja ganha **+80,6 kg/ha de $PA$ por 100 m** (Palmas `4.198` vs Capanema `3.422 kg/ha`), enquanto o Milho 2ª safra perde **−180,8 kg/ha/100 m** em $PA_{\text{geada}}$ (Capanema `3.706` vs Palmas `1.908 kg/ha`).
- **Sucessão Soja → Milho 2ª safra:** antecipar a soja em relação à data ótima isolada (`11/11`) gera ganho líquido de **+692 kg/ha** (Capanema) a **+2.432 kg/ha** (Francisco Beltrão) no sistema anual; Palmas permanece inapta no critério de risco $\le 20\%$.
- **ENOS (NOAA ONI):** na Soja ZARC, La Niña reduz $PA$ em **−20,6%** (`3.315` vs `4.175 kg/ha` em El Niño; seca severa sobe de `5,2%` para `35,0%`). Tendência Mann–Kendall de aquecimento na soja: **+0,050 °C/ano** ($p = 0,011$).
- **Validação IBGE/PAM e ZARC:** Soja atinge **$r = 0,832$**, **Willmott $d = 0,884$**, **RMSE = 506 kg/ha** após remoção da tendência tecnológica (`+56,6 kg/ha/ano`); etapa única superestima viés em **+1.030 kg/ha**. Concordância MZA-FAO vs ZARC em **9/10 municípios** no Milho 2ª safra.
- **Sensibilidade e Tornado de Incertezas:** `AD` (`0,8 → 1,2 mm/cm`) varia $PA$ em **+5,22%** (soja) e **+4,19%** (milho); $Q_g$ da P1 (Bristow–Campbell) atenua-se para **RRMSE = 2,96%** na soja; $ET_o$ da P2 pesa **14,6%** (soja) e **14,0%** (milho); no milho, $C_c$ domina (**42,9%**, com $C_c = 0,50$ reduzindo RMSE frente ao IBGE de `2.314` para `1.562 kg/ha`).
