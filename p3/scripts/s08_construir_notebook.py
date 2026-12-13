# -*- coding: utf-8 -*-
"""
Sessao 8 - Construcao e execucao do notebook final P3_Sudoeste_MZA_FAO.ipynb
Compativel com execucao local (reprodutivel via CSVs e motor mza_fao.py)
e com bloco pronto para Google Colab + Google Earth Engine (BR-DWGD).
"""
import os
import nbformat as nbf
from nbconvert.preprocessors import ExecutePreprocessor

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ENT_DIR = os.path.join(BASE_DIR, "entregaveis")
os.makedirs(ENT_DIR, exist_ok=True)
NB_PATH = os.path.join(ENT_DIR, "P3_Sudoeste_MZA_FAO.ipynb")


def md(text):
    return nbf.v4.new_markdown_cell(text.strip())


def code(text):
    return nbf.v4.new_code_cell(text.strip())


def build_notebook():
    nb = nbf.v4.new_notebook()
    nb.metadata["kernelspec"] = {
        "display_name": "Python 3",
        "language": "python",
        "name": "python3",
    }
    nb.metadata["language_info"] = {
        "name": "python",
        "version": "3.13",
    }

    cells = []

    # -----------------------------------------------------------------
    # CAPA
    # -----------------------------------------------------------------
    cells.append(md("""
# Projeto 3 (P3) — Modelo da Zona Agroecológica da FAO (MZA-FAO): Soja e Milho 2ª Safra no Sudoeste do Paraná

**Disciplina:** Relações Físicas do Ambiente Agrícola (TCA26 — PPGTCA / UTFPR)  
**Orientador:** Prof. Dr. Fabrício Correia de Oliveira  
**Grupo:** Anika Kennedy · Marlon Barbosa · Tassiane Anzolin  
**Recorte espacial:** 10 municípios do Sudoeste do Paraná — gradiente altitudinal de **Palmas (1.199 m, Cfb)** a **Capanema (276 m, Cfa)**  
**Período climático:** 2001–2025 (25 anos diários; 24 safras de soja `2001/02–2024/25` e 25 safras de milho 2ª safra `2001–2025`)  

### Integração do Arco Científico da Disciplina (P1 + P2 → P3)
1. **P1 → P3 (Radiação Solar $Q_g$):** Propagação do erro de estimativa de $Q_g$ a partir de temperatura do ar (modelos Chen-Dudhia, Bristow-Campbell e Hargreaves) até a produtividade potencial ($PP_f$) e atingível ($PA$).
2. **P2 → P3 (Base Climática e $ET_o$):** Impacto da fonte/método de $ET_o$ (BR-DWGD Penman-Monteith calibrado vs NASA POWER bruto vs Hargreaves-Samani) na simulação de $PA$ e na validação frente ao IBGE/PAM.
3. **P3 (MZA-FAO + Sucessão + Sensibilidade):** Simulação completa de **Soja (125 d)**, **Milho 2ª safra (120 d)** e do **sistema acoplado de sucessão**, validação empírica com **IBGE/PAM (SIDRA 2002–2025)** e **ZARC (MAPA)**, impacto do **ENOS (NOAA CPC ONI)** e análise paramétrica/estrutural (`AD` 0,8/1,0/1,2 mm/cm, PTF Saxton & Rawls, `CAD` fixa vs crescente, `Cc` milho e `ky` maturação).
"""))

    # -----------------------------------------------------------------
    # SECAO 1 - AMBIENTE E BLOCO COLAB/GEE
    # -----------------------------------------------------------------
    cells.append(md("""
## 1. Configuração do Ambiente e Extração Climática (Local & Google Colab / GEE)

Este notebook detecta automaticamente o diretório do projeto (`ctx/p3/` ou pasta `p3/` no repositório GitHub) e inclui o bloco oficial de extração da coleção **BR-DWGD no Google Earth Engine** (`USAR_GEE_COLAB = True` no Colab). Em execução local, utiliza a base híbrida diária validada (BR-DWGD real em Pato Branco, Francisco Beltrão e Dois Vizinhos + NASA POWER calibrado pelas séries mensais Xavier da P2 nos demais municípios).
"""))

    cells.append(code("""
import os
import sys
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from IPython.display import display, Image

warnings.filterwarnings("ignore")
pd.set_option("display.max_columns", 30)
pd.set_option("display.width", 140)
pd.set_option("display.float_format", lambda x: f"{x:,.2f}")

# Deteccao automatica da raiz do projeto P3
IN_COLAB = "google.colab" in sys.modules
CANDIDATES = [
    os.path.abspath(".."),
    os.path.abspath("."),
    os.path.abspath("p3"),
    r"C:\\Users\\TASSI\\OpenBot\\Agents\\agent-4018fb40-d616-4c67-9abe-3ec6d98b0329\\ctx\\p3",
]
P3_ROOT = next((p for p in CANDIDATES if os.path.isdir(os.path.join(p, "resultados"))), None)
assert P3_ROOT is not None, "Diretorio P3 (resultados/) nao encontrado."

RES_DIR = os.path.join(P3_ROOT, "resultados")
FIG_DIR = os.path.join(P3_ROOT, "figuras")
DAD_DIR = os.path.join(P3_ROOT, "dados")
SCR_DIR = os.path.join(P3_ROOT, "scripts")
if SCR_DIR not in sys.path:
    sys.path.insert(0, SCR_DIR)

print(f"Ambiente: {'Google Colab' if IN_COLAB else 'Local'} | Raiz P3: {P3_ROOT}")
print(f"Arquivos CSV em resultados/: {len([f for f in os.listdir(RES_DIR) if f.endswith('.csv')])}")
print(f"Figuras 300 dpi em figuras/: {len([f for f in os.listdir(FIG_DIR) if f.endswith('.png')])}")
"""))

    cells.append(code("""
# =====================================================================
# BLOCO OPCIONAL GOOGLE COLAB + GOOGLE EARTH ENGINE (BR-DWGD / Xavier)
# Ative USAR_GEE_COLAB = True no Colab para extrair diretamente do GEE.
# =====================================================================
USAR_GEE_COLAB = False

if USAR_GEE_COLAB:
    import ee
    ee.Authenticate()
    ee.Initialize()

    mun_df = pd.read_csv(os.path.join(DAD_DIR, "municipios_sudoeste.csv"))
    features = [
        ee.Feature(ee.Geometry.Point([row["lon"], row["lat"]]), {"municipio": row["municipio"]})
        for _, row in mun_df.iterrows()
    ]
    fc_mun = ee.FeatureCollection(features)

    # Colecao BR-DWGD (Xavier et al., 2022) - variaveis diarias: pr, Tmax, Tmin, Rs, ETo
    brdwgd = (
        ee.ImageCollection("projects/ee-alexandrexavier/assets/BR-DWGD")
        .filterDate("2001-01-01", "2025-12-31")
    )
    print("Colecao BR-DWGD pronta no GEE para os 10 municipios:", len(mun_df))
else:
    print("Modo local ativo: utilizando base hibrida diaria validada (2001–2025, 9.131 dias/municipio).")
"""))

    # -----------------------------------------------------------------
    # SECAO 2 - BASE CLIMATICA E CLIMATOLOGIA DE GEADAS
    # -----------------------------------------------------------------
    cells.append(md("""
## 2. Base Climática Híbrida (2001–2025), Validação Cruzada e Climatologia de Geadas

Nos 3 municípios com série diária BR-DWGD disponível localmente (Pato Branco, Francisco Beltrão e Dois Vizinhos), a base calibrada atingiu $R^2 = 0{,}975$ em $ET_o$ (`RMSE = 1,92 mm/dec`, viés `−0,003`), $R^2 = 0{,}983$ em $Q_g$ (`RMSE = 0,63 MJ m⁻² d⁻¹`) e $R^2 = 0{,}853$ em chuva (`viés = 0,000`) em `2001–2020`, mantendo $R^2 = 0{,}944$–`0,969` fora da amostra (`2021–2025`).
"""))

    cells.append(code("""
clima_10 = pd.read_csv(os.path.join(RES_DIR, "resumo_clima_10_municipios.csv"))
val_clim = pd.read_csv(os.path.join(RES_DIR, "validacao_base_climatica.csv"))
geadas = pd.read_csv(os.path.join(RES_DIR, "climatologia_geadas_10_municipios.csv"))

print("=== Gradiente Climático nos 10 Municípios (2001–2025) ===")
display(clima_10[["municipio", "alt_m", "fonte", "Chuva_mm_ano", "ETo_PM_mm_ano", "Tmed_C", "Qg_MJ_m2_d", "Tmin_abs_C", "dias_geada_Tmin_lt_2"]])

print("\\n=== Validação Cruzada Decendial (Média nos 3 Municípios BR-DWGD) ===")
display(val_clim.groupby(["periodo", "variavel"])[["R2_cal", "RMSE_cal", "Vies_cal", "RMSE_power_bruto", "Vies_power_bruto"]].mean().round(3))

display(Image(filename=os.path.join(FIG_DIR, "fig01_gradiente_climatico_geadas.png"), width=980))
"""))

    # -----------------------------------------------------------------
    # SECAO 3 - VALIDACAO UNITARIA DO MOTOR MZA-FAO
    # -----------------------------------------------------------------
    cells.append(md(r"""
## 3. Implementação e Validação Unitária do Motor MZA-FAO (`mza_fao.py`)

O motor MZA-FAO implementa integralmente as equações de Doorenbos & Kassam (1979) e do roteiro da disciplina (`aula_03.md`):
- Fotoperíodo ($N$), radiação extraterrestre ($Q_o$), índice de nebulosidade ($F = 1 - Q_g / (0{,}75\,Q_o)$), taxa bruta de assimilação em céu claro ($Y_c$) e nublado ($Y_o$), correção térmica $C_T$ para grupos **C3** (Soja) e **C4** (Milho), correção de índice de colheita ($C_c$), respiração ($C_r$) e umidade comercial ($U = 13\%$).
- Balanço hídrico da cultura em passo diário (`CAD` crescente com $Z_r$ de 20→60 mm na soja e 20→80 mm no milho, ou `CAD` fixa de 50 mm).
- Penalização hídrica por **produtório multiplicativo por estádios** vs **etapa única** ($k_y$ global).
"""))

    cells.append(code("""
import mza_fao

val_unit = pd.read_csv(os.path.join(RES_DIR, "validacao_unitaria_mza_fao.csv"))
n_pass = (val_unit["status"] == "OK").sum()
print(f"Validação unitária do motor MZA-FAO: {n_pass}/{len(val_unit)} testes APROVADOS (erro máx = {val_unit['erro_abs'].max():.3f})")
display(val_unit[val_unit["teste"].str.contains("S4.3|S7.2", na=False)])

# Demonstracao ao vivo dos casos-referencia da Secao 4.3 (Santa Helena, aula_03.md)
sh_milho = mza_fao.calcular_ppbp_ppf_decendio(Qo=42.96, Qg=25.4, Tmed=25.0, lat=-24.86, ND=10, rota="C4", iaf_max=4.0, Cc=0.35, U=0.13)
sh_soja = mza_fao.calcular_ppbp_ppf_decendio(Qo=42.96, Qg=25.4, Tmed=25.0, lat=-24.86, ND=10, rota="C3", iaf_max=4.0, Cc=0.32, U=0.13)
print("\\nExecução ao vivo — Santa Helena (1 decêndio de 10 dias, Qo=42,96, Qg=25,4 MJ/m²/d, T=25 °C):")
print(f"  Milho (C4): PPBp = {sh_milho['PPBp']:.1f} kg MS/ha | PPf_dec = {sh_milho['PPf_dec']:.1f} kg/ha")
print(f"  Soja  (C3): PPBp = {sh_soja['PPBp']:.1f} kg MS/ha | PPf_dec = {sh_soja['PPf_dec']:.1f} kg/ha")
"""))

    # -----------------------------------------------------------------
    # SECAO 4 - SOJA E PROPAGACAO Qg (P1 -> P3)
    # -----------------------------------------------------------------
    cells.append(md("""
## 4. Simulação MZA-FAO da Soja (125 d · 2.640 ciclos) e Propagação de $Q_g$ (P1 → P3)

Principais destaques:
- **Gradiente altitudinal invertido:** $PP_f$ cresce para a baixa altitude (`5.159` → `5.386 kg/ha`), porém $PA$ cai de **4.198 kg/ha** em Palmas (`EC = 0,816`) para **3.422 kg/ha** em Capanema (`EC = 0,639`) em função da maior $ET_o$ e déficit hídrico no vale do Iguaçu.
- **Produtório vs Etapa única:** a etapa única (`ky = 0,85`) superestima $PA$ em **+871 kg/ha** na média regional e **+1.974 kg/ha** em secas severas (`EC ≤ 0,50`).
- **Conexão P1 → P3:** erros diários de ~21–22% na estimativa de $Q_g$ por temperatura atenuam-se no ciclo de 125 d para **RRMSE = 2,96% em $PA$** nos 10 municípios com **Bristow-Campbell (BC)** ($R^2 = 0{,}993$).
"""))

    cells.append(code("""
soja_mun = pd.read_csv(os.path.join(RES_DIR, "soja_resumo_municipios.csv"))
soja_reg = pd.read_csv(os.path.join(RES_DIR, "soja_resumo_por_data_regional.csv"))
soja_met = pd.read_csv(os.path.join(RES_DIR, "soja_comparacao_metodos_por_regime.csv"))

print("=== Resumo Municipal da Soja (11 datas × 24 safras = 264 ciclos/município) ===")
display(soja_mun[["municipio", "alt_m", "PPf_media_11datas", "PA_media_11datas", "EC_media_11datas",
                  "data_otima_PA", "PA_otima", "CV_na_otima_pct", "prob_geada_11_09_pct", "diff_unica_prod_med"]])

print("\\n=== Comparação Produtório vs Etapa Única por Regime Hídrico ===")
display(soja_met)

display(Image(filename=os.path.join(FIG_DIR, "fig02_soja_datas_gradiente.png"), width=980))
display(Image(filename=os.path.join(FIG_DIR, "fig03_soja_estrutura_e_qg_p1.png"), width=980))
"""))

    # -----------------------------------------------------------------
    # SECAO 5 - MILHO 2a SAFRA E SUCESSAO SOJA -> MILHO
    # -----------------------------------------------------------------
    cells.append(md("""
## 5. Milho 2ª Safra (120 d · 2.250 ciclos) e Sistema Acoplado de Sucessão Soja → Milho

- **Inversão fisiológica (C3 verão vs C4 outono/inverno):** no milho 2ª safra, o resfriamento outonal reduz $PP_f$ em **−37,5%** de Capanema (`5.960 kg/ha`) para Palmas (`3.726 kg/ha`), e $PA$ ajustada por geada quase dobra (`1.908` → `3.706 kg/ha`).
- **Trade-off da sucessão:** semear a soja na data ótima isolada (`11/11`) empurra o milho para `20/03` (`49,2%` de risco de geada; total = `5.761 kg/ha`). Antecipar a soja para **`01/10`** (milho `07/02`, risco `6,7%`) eleva o total anual para **`7.172 kg/ha`**, gerando ganhos líquidos de **+692 a +2.432 kg/ha** entre municípios aptos.
"""))

    cells.append(code("""
milho_mun = pd.read_csv(os.path.join(RES_DIR, "milho2_resumo_municipios.csv"))
suc_mun = pd.read_csv(os.path.join(RES_DIR, "sucessao_resumo_municipios.csv"))

print("=== Resumo Municipal do Milho 2ª Safra (9 datas × 25 safras = 225 ciclos/município) ===")
display(milho_mun[["municipio", "alt_m", "PPf_media_9datas", "PA_media_9datas", "PA_ajust_geada_9datas",
                   "ult_data_geada_le20", "PA_01_01", "PA_01_02", "PA_21_03", "prob_g2_21_03_pct"]])

print("\\n=== Trade-off da Sucessão Soja → Milho 2ª Safra por Município ===")
display(suc_mun[["municipio", "alt_m", "data_opt_soja", "PA_total_na_opt_soja",
                 "data_opt_sistema_geada", "PA_total_na_opt_sis", "ganho_antecipacao_kg_ha", "data_segura_risco20"]])

display(Image(filename=os.path.join(FIG_DIR, "fig04_milho2_datas_geada_zarc.png"), width=980))
display(Image(filename=os.path.join(FIG_DIR, "fig05_sucessao_soja_milho2.png"), width=980))
"""))

    # -----------------------------------------------------------------
    # SECAO 6 - ESTATISTICA, GRADIENTE ALTITUDINAL E ENOS
    # -----------------------------------------------------------------
    cells.append(md("""
## 6. Estatística Inferencial, Gradiente Altitudinal, ENOS (NOAA CPC ONI) e Tendências

- **Gradiente altitudinal:** Soja ganha **+80,6 kg/ha/100 m** em $PA$ ($r = +0{,}878$, $p < 0{,}001$); Milho 2ª safra perde **−180,8 kg/ha/100 m** em $PA_{\\text{geada}}$ ($r = -0{,}911$, $p < 0{,}001$).
- **ENOS na Soja:** $PA$ cai de **4.175 kg/ha (El Niño)** para **3.813 (Neutro)** e **3.315 kg/ha (La Niña)** (−20,6%, $p < 10^{-25}$), com frequência de seca severa (`EC ≤ 0,50`) saltando de **5,2%** para **35,0%**.
- **Aquecimento regional (Mann-Kendall, 2001–2025):** tendência significativa de **+0,050 °C/ano** ($p = 0{,}011$, equivalente a **+1,20 °C em 24 anos**) na $T_{\\text{méd}}$ do ciclo da soja.
"""))

    cells.append(code("""
grad = pd.read_csv(os.path.join(RES_DIR, "estatistica_gradiente_altitude.csv"))
enos_res = pd.read_csv(os.path.join(RES_DIR, "enos_resumo_fases.csv"))
mk = pd.read_csv(os.path.join(RES_DIR, "estatistica_tendencias_mann_kendall.csv"))

print("=== Regressões do Gradiente Altitudinal (10 Municípios) ===")
display(grad[grad["variavel"].isin(["PPf", "PA", "PA_ajust_geada", "DEF_ciclo"])])

print("\\n=== Impacto das Fases ENOS (Média Regional por Safra) ===")
display(enos_res[(enos_res["escopo"] == "Safras_regionais") & (enos_res["variavel"].isin(["PA", "PA_ajust_geada"]))])

print("\\n=== Tendências Temporais (Mann-Kendall & Sen Slope, 2001–2025) ===")
display(mk[mk["p"] < 0.15])

display(Image(filename=os.path.join(FIG_DIR, "fig06_inversao_altitudinal_soja_milho.png"), width=980))
display(Image(filename=os.path.join(FIG_DIR, "fig07_variabilidade_interanual_enos.png"), width=980))
"""))

    # -----------------------------------------------------------------
    # SECAO 7 - VALIDACAO IBGE/PAM E ZONEAMENTO ZARC
    # -----------------------------------------------------------------
    cells.append(md("""
## 7. Validação Empírica com IBGE/PAM (SIDRA 2002–2025), Yield Gap e Zoneamento vs ZARC

- **Soja (24 safras):** após remover a tendência tecnológica real de **+56,6 kg/ha/ano**, o MZA-FAO (Produtório) atinge **$r = 0{,}832$** ($R^2 = 0{,}692$, $p = 4{,}8 \\times 10^{-7}$), **$d = 0{,}884$** (*Muito Bom*) e **RMSE = 506 kg/ha** (vs viés de `+1.030 kg/ha` na etapa única). Em `2016–2025`, a Eficiência Agrícola (`EA = PO/PA`) atinge **0,83–0,98**, indicando que o teto atual é predominantemente climático/hídrico (`YG_hidrico = 981–1.977 kg/ha`).
- **Milho 2ª safra (23 safras, 9 mun.):** captura a variabilidade interanual ($r = 0{,}499$, $p = 0{,}015$) e valida a inaptidão de Palmas (**apenas 1 registro de 15 ha em 23 anos** no IBGE).
- **ZARC (MAPA):** concordância exata (±1 decêndio ou ambos Inaptos) em **9 de 10 municípios** para a data-limite de risco 20% do milho 2ª safra.
"""))

    cells.append(code("""
val_glob = pd.read_csv(os.path.join(RES_DIR, "validacao_ibge_metricas_globais.csv"))
zon = pd.read_csv(os.path.join(RES_DIR, "zoneamento_municipal_consolidado_zarc.csv"))

print("=== Métricas Globais de Validação IBGE/PAM (Série Regional) ===")
display(val_glob[val_glob["escopo"] == "Regional_media"][["cultura", "modelo", "alvo", "n", "r", "r2", "rmse", "mbe", "d_willmott", "c_camargo"]])

print("\\n=== Zoneamento Municipal Consolidado vs ZARC (MAPA) ===")
display(zon[["municipio", "alt_m", "koppen", "soja_EA_2016_2025", "milho_zarc_lim20", "milho_mza_lim20",
             "milho_concord_zarc", "milho_area_ibge_ha", "sucessao_soja_recomendada", "sucessao_PA_total_geada"]])

display(Image(filename=os.path.join(FIG_DIR, "fig08_validacao_ibge_yield_gap.png"), width=980))
"""))

    # -----------------------------------------------------------------
    # SECAO 8 - SENSIBILIDADE E DIAGRAMA DE TORNADO
    # -----------------------------------------------------------------
    cells.append(md("""
## 8. Análise de Sensibilidade Paramétrica, Conexão P1+P2→P3 e Diagrama de Tornado

Avaliação sistemática de 6 eixos de incerteza sobre **2.640 ciclos/cenário** (Soja) e **2.250 ciclos/cenário** (Milho 2ª safra):
1. **Solo (`AD` 0,8/1,0/1,2 mm/cm + `CAD` fixa 50 mm + PTF Saxton & Rawls 2006):** amplitude moderada de **+5,22%** (`+192 kg/ha`) na Soja e **+4,19%** (`+150 kg/ha`) no Milho; data ótima inalterada em 9/10 municípios na soja e 10/10 no milho.
2. **Índice de Colheita ($C_c$) no Milho 2ª safra:** maior sensibilidade absoluta (**+42,9%** de `0,35` para `0,50`), com ótimo empírico contra o IBGE em **$C_c = 0{,}50$** (`RMSE` cai de `2.314` para `1.562 kg/ha`; `EA_hist = 0,965`).
3. **Erro estrutural $k_y$ na maturação do Milho (`0,2` vs `1,25`):** subestimação média de **−7,24%** (`RRMSE = 17,6%`), chegando a **−14,4%** em seca severa.
4. **Fonte/método de $ET_o$ (Conexão P2 → P3):** **14,6%** de amplitude na Soja e **14,0%** no Milho — **Hargreaves-Samani** penaliza $PA$ em **−10,9%** (`−400 kg/ha`) e degrada a validação IBGE (`RMSE` `506 → 648 kg/ha`).
5. **Radiação $Q_g$ da P1:** impacto residual mínimo (`< 1%` em média; `RRMSE = 2,96%` na soja e `5,03%` no milho com Bristow-Campbell).
"""))

    cells.append(code("""
ptf = pd.read_csv(os.path.join(RES_DIR, "sensibilidade_ptf_saxton_rawls.csv"))
ad_reg = pd.read_csv(os.path.join(RES_DIR, "sensibilidade_ad_cad_regional.csv"))
rk = pd.read_csv(os.path.join(RES_DIR, "sensibilidade_ranking_incerteza.csv"))

print("=== PTF Saxton & Rawls (2006) para Solos Representativos do Sudoeste do PR ===")
display(ptf[["codigo", "descricao", "argila_pct", "MO_pct", "CC_m3m3", "PMP_m3m3", "AD_mm_cm", "CAD_soja_60cm_mm", "CAD_milho_80cm_mm"]])

print("\\n=== Ranking Unificado de Incerteza (Base do Diagrama de Tornado) ===")
display(rk[["cultura", "eixo", "fator", "delta_min_pct", "delta_max_pct", "amplitude_kgha", "amplitude_pct", "RRMSE_max_vs_base_pct"]])

display(Image(filename=os.path.join(FIG_DIR, "fig09_sensibilidade_ad_eto_cc_ky.png"), width=980))
display(Image(filename=os.path.join(FIG_DIR, "fig10_diagrama_tornado_incerteza.png"), width=1020))
"""))

    # -----------------------------------------------------------------
    # SECAO 9 - SINTESE E RECOMENDACOES
    # -----------------------------------------------------------------
    cells.append(md("""
## 9. Síntese Executiva e Recomendações para o Sudoeste do Paraná

1. **Planejamento espacial por altitude:**
   - **Planalto Frio (`Cfb`, Palmas — 1.199 m):** excelente aptidão para **Soja de 1ª safra** (`PA = 4.198–4.366 kg/ha`, baixa variabilidade `CV = 10,5%`, semeadura após meados de outubro para escapar da geada tardia), mas **inapto para Milho 2ª safra** em sucessão (100% dos anos com geada; 1ª geada mediana `20/05`).
   - **Planalto Intermediário (`545–895 m`: Clevelândia a Dois Vizinhos):** sistema **Soja + Milho 2ª safra apto mediante antecipação** da soja para `01/10–11/10` (milho até `11/02–21/02`), agregando até **+2.432 kg/ha** no sistema anual.
   - **Baixa Altitude (`276–426 m`: Planalto, Realeza e Capanema):** maior aptidão térmica para **Milho 2ª safra** (limite `11/03` com risco ≤ 20%), mas maior risco hídrico na soja (`EC = 0,64`, `YG_hidrico` até `1.977 kg/ha`), tornando crucial o manejo conservacionista de solo (aumento de `AD` e cobertura) e o monitoramento do **ENOS (La Niña)**.
2. **Lição metodológica da disciplina (P1 + P2 → P3):**
   - A precisão da modelagem de produtividade é governada pela **parametrização genética/estrutural** ($C_c$ atualizado para híbridos modernos e penalização por **produtório por estádios**) e pela **qualidade da $ET_o$ (Penman-Monteith da P2)** — muito mais do que por incertezas na estimativa de $Q_g$ via temperatura (P1) ou por pequenas variações na `AD` do solo (`0,8–1,2 mm/cm`).
"""))

    nb["cells"] = cells
    with open(NB_PATH, "w", encoding="utf-8") as f:
        nbf.write(nb, f)
    print(f"[OK] Notebook salvo em: {NB_PATH}")

    # Executar integralmente todas as celulas e gravar outputs
    print("Executando notebook via nbconvert ExecutePreprocessor...")
    ep = ExecutePreprocessor(timeout=300, kernel_name="python3")
    with open(NB_PATH, "r", encoding="utf-8") as f:
        nb_exec = nbf.read(f, as_version=4)
    ep.preprocess(nb_exec, {"metadata": {"path": ENT_DIR}})
    with open(NB_PATH, "w", encoding="utf-8") as f:
        nbf.write(nb_exec, f)
    print(f"[OK] Notebook executado integralmente ({os.path.getsize(NB_PATH)/1024/1024:.2f} MB com figuras embutidas).")


if __name__ == "__main__":
    build_notebook()
