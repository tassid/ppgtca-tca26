# Relatório de Auditoria Numérica Cruzada — Projeto 3 (MZA-FAO)

- **Métricas-âncora auditadas (CSVs → Notebook, Artigo, Slides, Roteiro):** 32
- **Concordância plena 4/4 entregáveis:** 23/32 (71.9%)
- **Espelhamento SHA-256 `entregaveis/` ↔ `Shared/P3/`:** 4/4 idênticos

## 1. Integridade textual (anomalias)
| Entregável | nan | None | TODO/TBD | Traceback |
|---|---:|---:|---:|---:|
| notebook | 0 | 0 | 0 | 0 |
| artigo | 0 | 0 | 0 | 0 |
| slides | 0 | 0 | 0 | 0 |
| roteiro | 0 | 0 | 0 | 0 |

## 2. Matriz de concordância numérica (32 métricas-âncora)
| Métrica | Valor CSV | Notebook | Artigo | Slides | Roteiro | Cobertura |
|---|---|---|---|---|---|---|
| Validação unitária MZA-FAO | 46/46 | OK | AUSENTE | OK | OK | 3/4 |
| Simulações Soja (ciclos) | 2.640 | OK | OK | OK | OK | 4/4 |
| Simulações Milho 2ª safra (ciclos) | 2.250 | OK | OK | OK | OK | 4/4 |
| Soja PA Palmas (média 11 datas) | 4198 | OK | OK | OK | OK | 4/4 |
| Soja PA Capanema (média 11 datas) | 3422 | OK | OK | OK | OK | 4/4 |
| Soja PA ótima regional (11/11) | 3826 | AUSENTE | OK | OK | OK | 3/4 |
| Soja Etapa única em seca severa | +1974 | OK | OK | OK | OK | 4/4 |
| Soja Qg Bristow-Campbell RRMSE (%) | 2.96% | OK | OK | OK | OK | 4/4 |
| Milho 2ª safra PA / PA_geada 01/01 | 4707 / 4686 | AUSENTE | OK | OK | OK | 3/4 |
| Milho 2ª safra PA_geada 21/03 | 1871 | AUSENTE | OK | OK | OK | 3/4 |
| Milho 2ª safra queda/dia PA_geada | -34.3 | AUSENTE | OK | OK | OK | 3/4 |
| Sucessão ganho mínimo (Capanema) | +692 | OK | OK | OK | OK | 4/4 |
| Sucessão ganho máximo (F. Beltrão) | +2432 | OK | OK | OK | OK | 4/4 |
| Gradiente altitudinal Soja PA (/100m) | +80.6 | OK | OK | OK | OK | 4/4 |
| Gradiente altitudinal Milho PA_geada (/100m) | -180.8 | OK | OK | OK | OK | 4/4 |
| ENOS Soja El Niño (PA) | 4175 | OK | OK | OK | OK | 4/4 |
| ENOS Soja La Niña (PA) | 3315 | OK | OK | OK | OK | 4/4 |
| ENOS Soja queda La Niña (%) | -20,6% | OK | OK | OK | OK | 4/4 |
| Mann-Kendall Tmed Soja (°C/ano) | +0.050 | OK | OK | OK | OK | 4/4 |
| IBGE Soja r (detrended) | 0.832 | AUSENTE | OK | OK | OK | 3/4 |
| IBGE Soja Willmott d | 0.884 | AUSENTE | OK | OK | OK | 3/4 |
| IBGE Soja RMSE (kg/ha) | 506 | OK | OK | OK | OK | 4/4 |
| IBGE Soja viés Etapa única | +1030 | OK | OK | OK | OK | 4/4 |
| IBGE Milho 2ª safra r (detrended) | 0.498 | AUSENTE | OK | OK | OK | 3/4 |
| Concordância ZARC Milho 2ª safra | 9/10 | OK | OK | OK | OK | 4/4 |
| Sensibilidade AD 0,8→1,2 Soja (%) | +5.22% | OK | OK | OK | OK | 4/4 |
| Sensibilidade AD 0,8→1,2 Milho (%) | +4.19% | OK | OK | OK | OK | 4/4 |
| Milho Cc=0,50 RMSE vs IBGE | 1562 | OK | OK | OK | OK | 4/4 |
| Milho ky maturação erro médio (%) | -7.24% | OK | OK | OK | OK | 4/4 |
| ETo Hargreaves-Samani Soja (kg/ha) | -400 | OK | OK | OK | OK | 4/4 |
| Tornado Soja Estrutura (%) | 23.65% | AUSENTE | OK | OK | OK | 3/4 |
| Tornado Milho Cc (%) | 42.9% | OK | OK | OK | OK | 4/4 |

## 3. Espelhamento `entregaveis/` ↔ `Shared/P3/`
| Arquivo | Tamanho (KB) | SHA-256 Idêntico |
|---|---:|---|
| P3_Sudoeste_MZA_FAO.ipynb | 7924.1 | SIM |
| Artigo_P3_Sudoeste_RBClima.docx | 5556.0 | SIM |
| P3_Sudoeste_PR_visual.pptx | 5786.5 | SIM |
| roteiro-apresentacao-P3.docx | 52.5 | SIM |