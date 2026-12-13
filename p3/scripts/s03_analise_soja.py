# -*- coding: utf-8 -*-
"""
Sessão 3 (Parte 2) — Análises complementares da Soja:
- Gargalos por fase fenológica (DEF e fator de penalização por fase e data de semeadura)
- Comparação Produtório vs Etapa única em anos secos vs úmidos (ex.: 2021/22, 2011/12, 2004/05)
- Comparação CAD crescente (20->60 mm) vs CAD fixa (50 mm)
- Resumo por safra (2001/02 a 2024/25) na média regional dos 10 municípios
"""

import os
import numpy as np
import pandas as pd

RES_DIR = r"C:\Users\TASSI\OpenBot\Agents\agent-4018fb40-d616-4c67-9abe-3ec6d98b0329\ctx\p3\resultados"


def main():
    df = pd.read_csv(os.path.join(RES_DIR, "soja_simulacoes_base.csv"))
    df_p1 = pd.read_csv(os.path.join(RES_DIR, "soja_propagacao_qg_p1.csv"))

    # 1. Resumo por data de semeadura (média regional dos 10 municípios x 24 safras = 240 ciclos/data)
    ordem_datas = ['11/09', '21/09', '01/10', '11/10', '21/10', '01/11', '11/11', '21/11', '01/12', '11/12', '21/12']
    df['data_ordem'] = df['data_sem_mmdd'].map({d: i for i, d in enumerate(ordem_datas)})

    res_data = df.groupby(['data_ordem', 'data_sem_mmdd'], as_index=False).agg(
        PPf_med=('PPf', 'mean'),
        PA_med=('PA', 'mean'),
        PA_dp=('PA', 'std'),
        EC_med=('EC', 'mean'),
        PA_unica_med=('PA_unica', 'mean'),
        diff_unica_prod=('diff_PA_unica_prod', 'mean'),
        PA_cad50_med=('PA_cad50', 'mean'),
        diff_cad50_cresc=('diff_PA_cad50_cresc', 'mean'),
        Chuva_med=('Chuva_ciclo', 'mean'),
        ETc_med=('ETc_ciclo', 'mean'),
        DEF_med=('DEF_ciclo', 'mean'),
        DEF_veg=('DEF_veg', 'mean'),
        DEF_flor=('DEF_flor', 'mean'),
        DEF_form=('DEF_form', 'mean'),
        DEF_mat=('DEF_mat', 'mean'),
        fator_veg=('fator_veg', 'mean'),
        fator_flor=('fator_flor', 'mean'),
        fator_form=('fator_form', 'mean'),
        prob_geada_2c_pct=('dias_geada_2c', lambda s: 100.0 * (s > 0).mean()),
    ).sort_values('data_ordem').drop(columns=['data_ordem'])

    for c in ['PPf_med', 'PA_med', 'PA_dp', 'PA_unica_med', 'diff_unica_prod', 'PA_cad50_med',
              'diff_cad50_cresc', 'Chuva_med', 'ETc_med', 'DEF_med', 'DEF_veg', 'DEF_flor', 'DEF_form', 'DEF_mat', 'prob_geada_2c_pct']:
        res_data[c] = res_data[c].round(1)
    for c in ['EC_med', 'fator_veg', 'fator_flor', 'fator_form']:
        res_data[c] = res_data[c].round(3)

    res_data.to_csv(os.path.join(RES_DIR, "soja_resumo_por_data_regional.csv"), index=False, encoding='utf-8-sig')

    # 2. Resumo por safra (24 safras, média regional nas datas ZARC centrais 01/10 a 21/11)
    df_zarc = df[df['data_sem_mmdd'].isin(['01/10', '11/10', '21/10', '01/11', '11/11', '21/11'])]
    res_safra = df_zarc.groupby('safra', as_index=False).agg(
        PPf_med=('PPf', 'mean'),
        PA_med=('PA', 'mean'),
        EC_med=('EC', 'mean'),
        PA_unica_med=('PA_unica', 'mean'),
        diff_unica_prod=('diff_PA_unica_prod', 'mean'),
        PA_cad50_med=('PA_cad50', 'mean'),
        diff_cad50_cresc=('diff_PA_cad50_cresc', 'mean'),
        Chuva_med=('Chuva_ciclo', 'mean'),
        DEF_med=('DEF_ciclo', 'mean'),
        Tmed_med=('Tmed_ciclo', 'mean'),
    ).sort_values('safra')
    for c in ['PPf_med', 'PA_med', 'PA_unica_med', 'diff_unica_prod', 'PA_cad50_med', 'diff_cad50_cresc', 'Chuva_med', 'DEF_med']:
        res_safra[c] = res_safra[c].round(1)
    res_safra['EC_med'] = res_safra['EC_med'].round(3)
    res_safra['Tmed_med'] = res_safra['Tmed_med'].round(2)
    res_safra.to_csv(os.path.join(RES_DIR, "soja_resumo_por_safra_regional.csv"), index=False, encoding='utf-8-sig')

    # 3. Comparação Produtório vs Etapa única e CAD crescente vs fixa por regime hídrico (tercis de EC)
    df['regime_EC'] = pd.cut(
        df['EC'],
        bins=[-0.01, 0.50, 0.80, 1.01],
        labels=['Seca severa (EC <= 0,50)', 'Déficit moderado (0,50 < EC <= 0,80)', 'Favorável (EC > 0,80)']
    )
    res_regime = df.groupby('regime_EC', observed=False, as_index=False).agg(
        n_ciclos=('PA', 'size'),
        PPf_med=('PPf', 'mean'),
        PA_prod_med=('PA', 'mean'),
        PA_unica_med=('PA_unica', 'mean'),
        diff_unica_prod_med=('diff_PA_unica_prod', 'mean'),
        diff_unica_prod_p95=('diff_PA_unica_prod', lambda s: s.quantile(0.95)),
        PA_cad50_med=('PA_cad50', 'mean'),
        diff_cad50_cresc_med=('diff_PA_cad50_cresc', 'mean'),
        DEF_med=('DEF_ciclo', 'mean'),
    )
    for c in res_regime.columns[2:]:
        res_regime[c] = res_regime[c].round(1)
    res_regime.to_csv(os.path.join(RES_DIR, "soja_comparacao_metodos_por_regime.csv"), index=False, encoding='utf-8-sig')

    print("=== RESUMO REGIONAL POR DATA DE SEMEADURA (10 MUN. x 24 SAFRAS) ===")
    print(res_data[['data_sem_mmdd', 'PPf_med', 'PA_med', 'EC_med', 'DEF_med', 'DEF_flor', 'DEF_form',
                    'diff_unica_prod', 'diff_cad50_cresc', 'prob_geada_2c_pct']].to_string(index=False))

    print("\n=== COMPARAÇÃO PRODUTÓRIO vs ETAPA ÚNICA e CAD50 vs CRESCENTE POR REGIME ===")
    print(res_regime.to_string(index=False))

    print("\n=== 5 PIORES E 5 MELHORES SAFRAS (MÉDIA REGIONAL OUT–NOV) ===")
    print("Piores:")
    print(res_safra.nsmallest(5, 'PA_med')[['safra', 'PPf_med', 'PA_med', 'EC_med', 'Chuva_med', 'DEF_med', 'diff_unica_prod']].to_string(index=False))
    print("Melhores:")
    print(res_safra.nlargest(5, 'PA_med')[['safra', 'PPf_med', 'PA_med', 'EC_med', 'Chuva_med', 'DEF_med', 'diff_unica_prod']].to_string(index=False))


if __name__ == '__main__':
    main()
