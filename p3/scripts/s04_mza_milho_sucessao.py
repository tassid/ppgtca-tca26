# -*- coding: utf-8 -*-
"""
Sessão 4 — Simulação completa do MZA-FAO para Milho 2ª safra (ciclo 120 d)
+ Análise de risco térmico/geada (Tmin <= 2 °C e <= 0 °C)
+ Modelagem do sistema acoplado de sucessão Soja (125 d) -> Milho 2ª safra (120 d).

Escopo:
1. Milho 2ª safra isolado: 10 municípios x 9 datas decendiais (01/01 a 21/03)
   x 25 anos (2001 a 2025) = 2.250 ciclos.
   - Cenário base: AD = 1,0 mm/cm (CAD crescente com Zr: 20 -> 80 mm), ETo_PM, Qg ref.
   - Comparações estruturais: CAD fixa 50 mm vs crescente; Etapa única (ky=1,25) vs Produtório.
   - Risco de geada: Tmin <= 2 °C (geada agronômica/relva) e Tmin <= 0 °C (severa)
     no ciclo inteiro e antes da maturação fisiológica (fases Veg, Flor, Form).
2. Climatologia de geadas (abril–setembro) nos 10 municípios (2001–2025).
3. Sistema acoplado Soja -> Milho 2ª safra (24 safras 2001/02 a 2024/25):
   - Para cada uma das 11 datas de semeadura da soja (11/09 a 21/12), colheita em +124 d
     e semeadura do milho 2ª safra em +5 dias operacionais (plantio direto).
   - Compara data ótima da soja isolada vs data ótima do sistema acumulado (PA_soja + PA_milho)
     e produtividade ajustada por risco de geada.
"""

import os
import sys
import time
import numpy as np
import pandas as pd

BASE_DIR = r"C:\Users\TASSI\OpenBot\Agents\agent-4018fb40-d616-4c67-9abe-3ec6d98b0329\ctx\p3"
SCRIPTS_DIR = os.path.join(BASE_DIR, "scripts")
DADOS_DIR = os.path.join(BASE_DIR, "dados")
RES_DIR = os.path.join(BASE_DIR, "resultados")
os.makedirs(RES_DIR, exist_ok=True)

sys.path.insert(0, SCRIPTS_DIR)
import agrometeorologiapy as amp
import mza_fao as mza

# 9 datas decendiais de semeadura do Milho 2ª safra (jan a mar)
DATAS_MILHO = [
    (1, 1), (1, 11), (1, 21),
    (2, 1), (2, 11), (2, 21),
    (3, 1), (3, 11), (3, 21),
]
ANOS_MILHO = list(range(2001, 2026))  # 2001 a 2025 (25 safras completas)

# 11 datas decendiais da soja (para sucessão)
DATAS_SOJA = [
    (9, 11), (9, 21),
    (10, 1), (10, 11), (10, 21),
    (11, 1), (11, 11), (11, 21),
    (12, 1), (12, 11), (12, 21),
]
INTERVALO_OPERACIONAL_DIAS = 5  # dias entre colheita da soja e semeadura do milho 2a safra


def indicadores_geada_detalhados(df_diario, data_sem, p_cult):
    """Calcula indicadores térmicos e de geada detalhados por fase do ciclo."""
    veg = p_cult['ini'] + p_cult['dev']
    limites = np.cumsum([veg, p_cult['flor'], p_cult['form'], p_cult['mat']])
    ciclo = int(limites[-1])
    data_col = data_sem + pd.Timedelta(days=ciclo - 1)
    dia = df_diario.loc[data_sem:data_col]
    if len(dia) < ciclo:
        return None

    das = np.arange(1, ciclo + 1)
    fase = np.searchsorted(limites, das, side='left')
    tmin = dia['Tmin'].values
    tmed = dia['Tmed'].values

    ate_mat = fase <= 2  # Vegetativa (0), Floração (1), Formação da produção (2)
    flor_form = (fase == 1) | (fase == 2)

    dias_g2_ate_mat = int(np.sum((tmin <= 2.0) & ate_mat))
    dias_g0_ate_mat = int(np.sum((tmin <= 0.0) & ate_mat))
    dias_g2_flor = int(np.sum((tmin <= 2.0) & (fase == 1)))
    dias_g2_form = int(np.sum((tmin <= 2.0) & (fase == 2)))
    dias_g2_mat = int(np.sum((tmin <= 2.0) & (fase == 3)))
    dias_tmed_lt15 = int(np.sum(tmed < 15.0))
    dias_tmed_lt12 = int(np.sum(tmed < 12.0))
    tmin_ate_mat = float(np.min(tmin[ate_mat]))
    tmin_flor_form = float(np.min(tmin[flor_form]))

    # Fator agronômico complementar de penalização por geada (referência IDR-PR/ZARC):
    # geada severa (Tmin <= 0 °C) antes da maturação -> perda total (0.0);
    # geada moderada (0 < Tmin <= 2 °C) em floração/formação -> perda de 50% (0.5);
    # geada moderada apenas na vegetativa inicial -> perda de 20% (0.8);
    # sem geada até maturação -> 1.0.
    if dias_g0_ate_mat > 0:
        fator_geada = 0.0
    elif (dias_g2_flor + dias_g2_form) > 0:
        fator_geada = 0.5
    elif dias_g2_ate_mat > 0:
        fator_geada = 0.8
    else:
        fator_geada = 1.0

    return dict(
        Tmin_ate_mat=round(tmin_ate_mat, 2),
        Tmin_flor_form=round(tmin_flor_form, 2),
        dias_g2_ate_mat=dias_g2_ate_mat,
        dias_g0_ate_mat=dias_g0_ate_mat,
        dias_g2_flor=dias_g2_flor,
        dias_g2_form=dias_g2_form,
        dias_g2_mat=dias_g2_mat,
        dias_tmed_lt12=dias_tmed_lt12,
        geada_2c_ate_mat=int(dias_g2_ate_mat > 0),
        geada_0c_ate_mat=int(dias_g0_ate_mat > 0),
        fator_geada=fator_geada,
    )


def climatologia_geadas(df, chave, mun, alt):
    """Calcula climatologia mensal e anual de geadas (Tmin <= 2 °C e <= 0 °C) no outono/inverno."""
    rows = []
    # Por ano (abril a outubro): data da primeira geada <= 2 °C e <= 0 °C
    primeiras_2c = []
    primeiras_0c = []
    anos_com_2c = 0
    anos_com_0c = 0
    for ano, g in df.groupby(df.index.year):
        out_inv = g[(g.index.month >= 4) & (g.index.month <= 10)]
        g2 = out_inv[out_inv['Tmin'] <= 2.0]
        g0 = out_inv[out_inv['Tmin'] <= 0.0]
        if len(g2) > 0:
            anos_com_2c += 1
            primeiras_2c.append(g2.index[0].dayofyear)
        if len(g0) > 0:
            anos_com_0c += 1
            primeiras_0c.append(g0.index[0].dayofyear)

    def doy_to_mmdd(doy):
        if np.isnan(doy):
            return '-'
        dt = pd.Timestamp('2023-01-01') + pd.Timedelta(days=int(round(doy)) - 1)
        return dt.strftime('%d/%m')

    n_anos = df.index.year.nunique()
    # Probabilidade mensal de ocorrência de pelo menos 1 dia com Tmin <= 2 °C (abr-ago)
    prob_mes_2c = {}
    for m in [4, 5, 6, 7, 8]:
        sub_m = df[df.index.month == m]
        anos_m = sub_m.groupby(sub_m.index.year)['Tmin'].min()
        prob_mes_2c[m] = round(100.0 * (anos_m <= 2.0).mean(), 1)

    return dict(
        chave=chave,
        municipio=mun,
        alt_m=alt,
        prob_anual_2c_pct=round(100.0 * anos_com_2c / n_anos, 1),
        prob_anual_0c_pct=round(100.0 * anos_com_0c / n_anos, 1),
        dias_ano_2c_med=round(float((df['Tmin'] <= 2.0).sum()) / n_anos, 2),
        dias_ano_0c_med=round(float((df['Tmin'] <= 0.0).sum()) / n_anos, 2),
        Tmin_abs_25anos=round(float(df['Tmin'].min()), 2),
        prim_geada_2c_p20=doy_to_mmdd(np.percentile(primeiras_2c, 20)) if primeiras_2c else '-',
        prim_geada_2c_mediana=doy_to_mmdd(np.median(primeiras_2c)) if primeiras_2c else '-',
        prim_geada_0c_mediana=doy_to_mmdd(np.median(primeiras_0c)) if primeiras_0c else '-',
        prob_abr_2c_pct=prob_mes_2c[4],
        prob_mai_2c_pct=prob_mes_2c[5],
        prob_jun_2c_pct=prob_mes_2c[6],
        prob_jul_2c_pct=prob_mes_2c[7],
        prob_ago_2c_pct=prob_mes_2c[8],
    )


def main():
    t0 = time.time()
    muns = pd.read_csv(os.path.join(DADOS_DIR, "municipios_sudoeste.csv"))
    df_soja = pd.read_csv(os.path.join(RES_DIR, "soja_simulacoes_base.csv"))
    p_milho = mza.CULTURAS['milho2']

    registros_milho = []
    registros_geada_clim = []
    registros_sucessao = []

    # Carregar séries diárias em memória por município
    climas = {}
    for _, row in muns.iterrows():
        chave = row['chave']
        arq = os.path.join(DADOS_DIR, "clima_diario", f"clima_{chave}_2001_2025.csv")
        climas[chave] = pd.read_csv(arq, parse_dates=['data']).set_index('data').sort_index()

    # =========================================================================
    # PARTE 1: Simulação MZA-FAO Milho 2ª safra (10 mun x 9 datas x 25 anos)
    # =========================================================================
    for _, row in muns.iterrows():
        chave = row['chave']
        mun = row['municipio']
        lat = float(row['lat'])
        alt = float(row['alt_m'])
        df = climas[chave]

        registros_geada_clim.append(climatologia_geadas(df, chave, mun, alt))

        for ano in ANOS_MILHO:
            for mes, dia in DATAS_MILHO:
                dt_str = f"{ano}-{mes:02d}-{dia:02d}"
                mmdd = f"{dia:02d}/{mes:02d}"
                data_sem = pd.Timestamp(dt_str)

                out_base = mza.simular_ciclo_mza(
                    df, dt_str, lat, cultura='milho2', ad_mm_cm=1.0, cad_fixa=None,
                    retornar_detalhes=True
                )
                if out_base is None:
                    continue
                res, dec, _ = out_base

                # CAD fixa 50 mm sobre os mesmos decêndios
                dec_cad50 = dec[['Chuva', 'ETc']].copy()
                dec_cad50['CAD'] = 50.0
                bh50 = amp.balanco_hidrico_cultura(dec_cad50)
                dec['ETr50'] = bh50['ETR'].values
                dec['DEF50'] = bh50['DEF'].values
                f50 = dec.groupby('fase')[['ETc', 'ETr50']].sum().reindex(range(4), fill_value=0.0)
                pen50 = mza.penalizar_produtividade(
                    PPf=res['PPf'],
                    etc_fases=f50['ETc'].values,
                    etr_fases=f50['ETr50'].values,
                    ky_fases=p_milho['ky'],
                    ky_ciclo=p_milho['ky_ciclo'],
                )
                pa_cad50 = round(pen50['PA_prod'], 2)
                ec_cad50 = round(pen50['EC_prod'], 4)
                def_cad50 = round(float(dec['DEF50'].sum()), 1)

                # Indicadores detalhados de geada
                geada_info = indicadores_geada_detalhados(df, data_sem, p_milho)
                pa_ajust_geada = round(res['PA'] * geada_info['fator_geada'], 2)

                rec = dict(
                    chave=chave,
                    municipio=mun,
                    alt_m=alt,
                    ano_safra=ano,
                    data_sem_mmdd=mmdd,
                    **res,
                    PA_cad50=pa_cad50,
                    EC_cad50=ec_cad50,
                    DEF_ciclo_cad50=def_cad50,
                    diff_PA_unica_prod=round(res['PA_unica'] - res['PA'], 2),
                    diff_PA_cad50_cresc=round(pa_cad50 - res['PA'], 2),
                    **geada_info,
                    PA_ajust_geada=pa_ajust_geada,
                )
                registros_milho.append(rec)

    df_milho = pd.DataFrame(registros_milho)
    df_milho.to_csv(os.path.join(RES_DIR, "milho2_simulacoes_base.csv"), index=False, encoding='utf-8-sig')

    df_geada_clim = pd.DataFrame(registros_geada_clim).sort_values('alt_m', ascending=False)
    df_geada_clim.to_csv(os.path.join(RES_DIR, "climatologia_geadas_10_municipios.csv"), index=False, encoding='utf-8-sig')

    # Resumo Milho 2a safra por município x data (90 linhas)
    ordem_datas_m = [f"{d:02d}/{m:02d}" for m, d in DATAS_MILHO]
    df_milho['data_ordem'] = df_milho['data_sem_mmdd'].map({d: i for i, d in enumerate(ordem_datas_m)})

    def agg_milho_md(g):
        return pd.Series({
            'n_safras': len(g),
            'PPf_med': round(g['PPf'].mean(), 1),
            'PPf_dp': round(g['PPf'].std(ddof=1), 1),
            'PA_med': round(g['PA'].mean(), 1),
            'PA_dp': round(g['PA'].std(ddof=1), 1),
            'PA_mediana': round(g['PA'].median(), 1),
            'PA_p20': round(g['PA'].quantile(0.20), 1),
            'PA_p80': round(g['PA'].quantile(0.80), 1),
            'PA_min': round(g['PA'].min(), 1),
            'PA_max': round(g['PA'].max(), 1),
            'CV_PA_pct': round(100.0 * g['PA'].std(ddof=1) / g['PA'].mean(), 1) if g['PA'].mean() > 0 else np.nan,
            'EC_med': round(g['EC'].mean(), 3),
            'PA_ajust_geada_med': round(g['PA_ajust_geada'].mean(), 1),
            'PA_unica_med': round(g['PA_unica'].mean(), 1),
            'diff_unica_prod_med': round(g['diff_PA_unica_prod'].mean(), 1),
            'PA_cad50_med': round(g['PA_cad50'].mean(), 1),
            'diff_cad50_cresc_med': round(g['diff_PA_cad50_cresc'].mean(), 1),
            'Chuva_med': round(g['Chuva_ciclo'].mean(), 1),
            'ETc_med': round(g['ETc_ciclo'].mean(), 1),
            'DEF_med': round(g['DEF_ciclo'].mean(), 1),
            'DEF_flor_med': round(g['DEF_flor'].mean(), 1),
            'Tmed_med': round(g['Tmed_ciclo'].mean(), 2),
            'Qg_med': round(g['Qg_ciclo'].mean(), 2),
            'dias_frio_c4_med': round(g['dias_frio_c4'].mean(), 1),
            'prob_geada_2c_ciclo_pct': round(100.0 * (g['dias_geada_2c'] > 0).mean(), 1),
            'prob_geada_2c_ate_mat_pct': round(100.0 * g['geada_2c_ate_mat'].mean(), 1),
            'prob_geada_0c_ate_mat_pct': round(100.0 * g['geada_0c_ate_mat'].mean(), 1),
            'prob_geada_flor_form_pct': round(100.0 * (g['geada_flor_form'] > 0).mean(), 1),
            'prob_PA_ge_4000_pct': round(100.0 * (g['PA'] >= 4000.0).mean(), 1),
            'prob_PA_lt_2500_pct': round(100.0 * (g['PA'] < 2500.0).mean(), 1),
        })

    resumo_m_md = (
        df_milho.groupby(['chave', 'municipio', 'alt_m', 'data_ordem', 'data_sem_mmdd'], as_index=False)
        .apply(agg_milho_md, include_groups=False)
        .sort_values(['alt_m', 'data_ordem'], ascending=[False, True])
        .drop(columns=['data_ordem'])
    )
    resumo_m_md.to_csv(os.path.join(RES_DIR, "milho2_resumo_mun_data.csv"), index=False, encoding='utf-8-sig')

    # Resumo regional por data (9 linhas)
    resumo_m_data = (
        df_milho.groupby(['data_ordem', 'data_sem_mmdd'], as_index=False)
        .apply(agg_milho_md, include_groups=False)
        .sort_values('data_ordem')
        .drop(columns=['data_ordem'])
    )
    resumo_m_data.to_csv(os.path.join(RES_DIR, "milho2_resumo_por_data_regional.csv"), index=False, encoding='utf-8-sig')

    # Resumo regional por safra (25 linhas, janela jan–fev: 01/01 a 21/02)
    sub_jf = df_milho[df_milho['data_sem_mmdd'].isin(['01/01', '11/01', '21/01', '01/02', '11/02', '21/02'])]
    resumo_m_safra = (
        sub_jf.groupby('ano_safra', as_index=False)
        .agg(
            PPf_med=('PPf', 'mean'),
            PA_med=('PA', 'mean'),
            PA_ajust_geada_med=('PA_ajust_geada', 'mean'),
            EC_med=('EC', 'mean'),
            Chuva_med=('Chuva_ciclo', 'mean'),
            DEF_med=('DEF_ciclo', 'mean'),
            prob_g2_ate_mat_pct=('geada_2c_ate_mat', lambda s: 100.0 * s.mean()),
            prob_g0_ate_mat_pct=('geada_0c_ate_mat', lambda s: 100.0 * s.mean()),
        )
        .round(2)
    )
    resumo_m_safra.to_csv(os.path.join(RES_DIR, "milho2_resumo_por_safra_regional.csv"), index=False, encoding='utf-8-sig')

    # Resumo por município (10 linhas)
    res_m_mun_rows = []
    for _, mrow in muns.iterrows():
        ch = mrow['chave']
        sub_md = resumo_m_md[resumo_m_md['chave'] == ch]
        sub_all = df_milho[df_milho['chave'] == ch]

        best_pa = sub_md.loc[sub_md['PA_med'].idxmax()]
        best_pag = sub_md.loc[sub_md['PA_ajust_geada_med'].idxmax()]
        d_0101 = sub_md[sub_md['data_sem_mmdd'] == '01/01'].iloc[0]
        d_0102 = sub_md[sub_md['data_sem_mmdd'] == '01/02'].iloc[0]
        d_0103 = sub_md[sub_md['data_sem_mmdd'] == '01/03'].iloc[0]
        d_2103 = sub_md[sub_md['data_sem_mmdd'] == '21/03'].iloc[0]

        # Última data com risco de geada (Tmin<=2C antes da maturação) <= 20% e <= 30%
        datas_r20 = sub_md[sub_md['prob_geada_2c_ate_mat_pct'] <= 20.0]['data_sem_mmdd'].tolist()
        datas_r30 = sub_md[sub_md['prob_geada_2c_ate_mat_pct'] <= 30.0]['data_sem_mmdd'].tolist()
        ult_r20 = datas_r20[-1] if datas_r20 else 'Nenhuma'
        ult_r30 = datas_r30[-1] if datas_r30 else 'Nenhuma'

        # Pior e melhor safra em 01/02 (data típica de sucessão)
        sub_0102 = sub_all[sub_all['data_sem_mmdd'] == '01/02']
        pior_s = sub_0102.loc[sub_0102['PA'].idxmin()]
        melhor_s = sub_0102.loc[sub_0102['PA'].idxmax()]

        res_m_mun_rows.append(dict(
            chave=ch,
            municipio=mrow['municipio'],
            alt_m=mrow['alt_m'],
            PPf_media_9datas=round(sub_all['PPf'].mean(), 1),
            PA_media_9datas=round(sub_all['PA'].mean(), 1),
            PA_ajust_geada_9datas=round(sub_all['PA_ajust_geada'].mean(), 1),
            EC_media_9datas=round(sub_all['EC'].mean(), 3),
            data_otima_PA=best_pa['data_sem_mmdd'],
            PA_otima=best_pa['PA_med'],
            data_otima_PA_geada=best_pag['data_sem_mmdd'],
            PA_otima_geada=best_pag['PA_ajust_geada_med'],
            PA_01_01=d_0101['PA_med'],
            PA_01_02=d_0102['PA_med'],
            PA_01_03=d_0103['PA_med'],
            PA_21_03=d_2103['PA_med'],
            prob_g2_01_01_pct=d_0101['prob_geada_2c_ate_mat_pct'],
            prob_g2_01_02_pct=d_0102['prob_geada_2c_ate_mat_pct'],
            prob_g2_01_03_pct=d_0103['prob_geada_2c_ate_mat_pct'],
            prob_g2_21_03_pct=d_2103['prob_geada_2c_ate_mat_pct'],
            ult_data_geada_le20=ult_r20,
            ult_data_geada_le30=ult_r30,
            pior_safra_0102=int(pior_s['ano_safra']),
            PA_pior_0102=pior_s['PA'],
            melhor_safra_0102=int(melhor_s['ano_safra']),
            PA_melhor_0102=melhor_s['PA'],
            diff_unica_prod_med=round(sub_all['diff_PA_unica_prod'].mean(), 1),
            diff_cad50_cresc_med=round(sub_all['diff_PA_cad50_cresc'].mean(), 1),
        ))

    resumo_m_mun = pd.DataFrame(res_m_mun_rows).sort_values('alt_m', ascending=False)
    resumo_m_mun.to_csv(os.path.join(RES_DIR, "milho2_resumo_municipios.csv"), index=False, encoding='utf-8-sig')

    # =========================================================================
    # PARTE 2: Sistema acoplado de sucessão Soja (125 d) -> Milho 2ª safra (120 d)
    # =========================================================================
    # Para cada ciclo simulado da soja (2.640 ciclos: 10 mun x 11 datas x 24 safras 2001/02-2024/25),
    # semeia o milho 2ª safra exatamente em data_colheita_soja + 5 dias.
    lat_map = dict(zip(muns['chave'], muns['lat']))

    for _, srow in df_soja.iterrows():
        chave = srow['chave']
        lat = float(lat_map[chave])
        df = climas[chave]

        dt_col_soja = pd.Timestamp(srow['data_colheita'])
        dt_sem_milho = dt_col_soja + pd.Timedelta(days=INTERVALO_OPERACIONAL_DIAS)

        out_m = mza.simular_ciclo_mza(
            df, dt_sem_milho, lat, cultura='milho2', ad_mm_cm=1.0, cad_fixa=None,
            retornar_detalhes=False
        )
        if out_m is None:
            continue

        geada_m = indicadores_geada_detalhados(df, dt_sem_milho, p_milho)
        pa_m_geada = round(out_m['PA'] * geada_m['fator_geada'], 2)

        registros_sucessao.append(dict(
            chave=chave,
            municipio=srow['municipio'],
            alt_m=srow['alt_m'],
            safra=srow['safra'],
            data_sem_soja_mmdd=srow['data_sem_mmdd'],
            data_sem_soja=srow['data_semeadura'],
            data_col_soja=srow['data_colheita'],
            data_sem_milho=dt_sem_milho.strftime('%Y-%m-%d'),
            data_sem_milho_mmdd=dt_sem_milho.strftime('%d/%m'),
            data_col_milho=out_m['data_colheita'],
            PPf_soja=srow['PPf'],
            PA_soja=srow['PA'],
            EC_soja=srow['EC'],
            geada_soja_2c=int(srow['dias_geada_2c'] > 0),
            PPf_milho=out_m['PPf'],
            PA_milho=out_m['PA'],
            EC_milho=out_m['EC'],
            PA_milho_geada=pa_m_geada,
            geada_milho_2c_ate_mat=geada_m['geada_2c_ate_mat'],
            geada_milho_0c_ate_mat=geada_m['geada_0c_ate_mat'],
            fator_geada_milho=geada_m['fator_geada'],
            Tmed_milho=out_m['Tmed_ciclo'],
            DEF_milho=out_m['DEF_ciclo'],
            PA_total_sistema=round(srow['PA'] + out_m['PA'], 2),
            PA_total_ajust_geada=round(srow['PA'] + pa_m_geada, 2),
            PPf_total_sistema=round(srow['PPf'] + out_m['PPf'], 2),
        ))

    df_suc = pd.DataFrame(registros_sucessao)
    df_suc.to_csv(os.path.join(RES_DIR, "sucessao_soja_milho2_ciclos.csv"), index=False, encoding='utf-8-sig')

    # Resumo da sucessão por município x data de semeadura da soja (110 linhas)
    ordem_datas_s = [f"{d:02d}/{m:02d}" for m, d in DATAS_SOJA]
    df_suc['data_ordem'] = df_suc['data_sem_soja_mmdd'].map({d: i for i, d in enumerate(ordem_datas_s)})

    def agg_suc(g):
        # Data típica de semeadura do milho (moda / 1o valor em ano não bissexto)
        dt_m_tipica = g['data_sem_milho_mmdd'].mode().iloc[0]
        return pd.Series({
            'n_safras': len(g),
            'data_sem_milho_tipica': dt_m_tipica,
            'PA_soja_med': round(g['PA_soja'].mean(), 1),
            'PA_milho_med': round(g['PA_milho'].mean(), 1),
            'PA_milho_geada_med': round(g['PA_milho_geada'].mean(), 1),
            'PA_total_med': round(g['PA_total_sistema'].mean(), 1),
            'PA_total_geada_med': round(g['PA_total_ajust_geada'].mean(), 1),
            'EC_soja_med': round(g['EC_soja'].mean(), 3),
            'EC_milho_med': round(g['EC_milho'].mean(), 3),
            'prob_geada_soja_pct': round(100.0 * g['geada_soja_2c'].mean(), 1),
            'prob_geada_milho_2c_pct': round(100.0 * g['geada_milho_2c_ate_mat'].mean(), 1),
            'prob_geada_milho_0c_pct': round(100.0 * g['geada_milho_0c_ate_mat'].mean(), 1),
        })

    resumo_suc_md = (
        df_suc.groupby(['chave', 'municipio', 'alt_m', 'data_ordem', 'data_sem_soja_mmdd'], as_index=False)
        .apply(agg_suc, include_groups=False)
        .sort_values(['alt_m', 'data_ordem'], ascending=[False, True])
        .drop(columns=['data_ordem'])
    )
    resumo_suc_md.to_csv(os.path.join(RES_DIR, "sucessao_resumo_mun_data.csv"), index=False, encoding='utf-8-sig')

    # Resumo regional da sucessão por data de semeadura da soja (11 linhas)
    resumo_suc_reg = (
        df_suc.groupby(['data_ordem', 'data_sem_soja_mmdd'], as_index=False)
        .apply(agg_suc, include_groups=False)
        .sort_values('data_ordem')
        .drop(columns=['data_ordem'])
    )
    resumo_suc_reg.to_csv(os.path.join(RES_DIR, "sucessao_resumo_regional.csv"), index=False, encoding='utf-8-sig')

    # Resumo executivo da sucessão por município: ótima da soja isolada vs ótima da sucessão
    suc_mun_rows = []
    for _, mrow in muns.iterrows():
        ch = mrow['chave']
        sub = resumo_suc_md[resumo_suc_md['chave'] == ch]

        opt_soja = sub.loc[sub['PA_soja_med'].idxmax()]
        opt_sis = sub.loc[sub['PA_total_med'].idxmax()]
        opt_sis_g = sub.loc[sub['PA_total_geada_med'].idxmax()]

        # Melhor data com risco de geada <= 20% na soja e <= 20% no milho
        seguras = sub[(sub['prob_geada_soja_pct'] <= 20.0) & (sub['prob_geada_milho_2c_pct'] <= 20.0)]
        if len(seguras) > 0:
            opt_seg = seguras.loc[seguras['PA_total_geada_med'].idxmax()]
            dt_seg = opt_seg['data_sem_soja_mmdd']
            dt_m_seg = opt_seg['data_sem_milho_tipica']
            pa_seg = opt_seg['PA_total_geada_med']
        else:
            dt_seg, dt_m_seg, pa_seg = 'Inapta (<20%)', '-', np.nan

        suc_mun_rows.append(dict(
            chave=ch,
            municipio=mrow['municipio'],
            alt_m=mrow['alt_m'],
            data_opt_soja=opt_soja['data_sem_soja_mmdd'],
            PA_soja_na_opt_soja=opt_soja['PA_soja_med'],
            PA_milho_na_opt_soja=opt_soja['PA_milho_geada_med'],
            PA_total_na_opt_soja=opt_soja['PA_total_geada_med'],
            geada_milho_na_opt_soja_pct=opt_soja['prob_geada_milho_2c_pct'],
            data_opt_sistema_geada=opt_sis_g['data_sem_soja_mmdd'],
            data_milho_na_opt_sis=opt_sis_g['data_sem_milho_tipica'],
            PA_soja_na_opt_sis=opt_sis_g['PA_soja_med'],
            PA_milho_na_opt_sis=opt_sis_g['PA_milho_geada_med'],
            PA_total_na_opt_sis=opt_sis_g['PA_total_geada_med'],
            geada_milho_na_opt_sis_pct=opt_sis_g['prob_geada_milho_2c_pct'],
            ganho_antecipacao_kg_ha=round(opt_sis_g['PA_total_geada_med'] - opt_soja['PA_total_geada_med'], 1),
            data_segura_risco20=dt_seg,
            data_milho_segura=dt_m_seg,
            PA_total_segura_geada=pa_seg,
        ))

    resumo_suc_mun = pd.DataFrame(suc_mun_rows).sort_values('alt_m', ascending=False)
    resumo_suc_mun.to_csv(os.path.join(RES_DIR, "sucessao_resumo_municipios.csv"), index=False, encoding='utf-8-sig')

    # =========================================================================
    # Prints de conferência
    # =========================================================================
    print(f"Concluído em {time.time() - t0:.1f} s | Milho 2a: {len(df_milho)} ciclos | Sucessão: {len(df_suc)} pares")

    print("\n=== CLIMATOLOGIA DE GEADAS (2001-2025, 10 MUNICÍPIOS) ===")
    print(df_geada_clim[['municipio', 'alt_m', 'prob_anual_2c_pct', 'dias_ano_2c_med',
                         'Tmin_abs_25anos', 'prim_geada_2c_p20', 'prim_geada_2c_mediana',
                         'prob_mai_2c_pct', 'prob_jun_2c_pct', 'prob_jul_2c_pct']].to_string(index=False))

    print("\n=== MILHO 2a SAFRA — RESUMO POR MUNICÍPIO (120 d, AD=1,0 mm/cm) ===")
    print(resumo_m_mun[['municipio', 'alt_m', 'PPf_media_9datas', 'PA_media_9datas', 'PA_ajust_geada_9datas',
                        'PA_01_01', 'PA_01_02', 'PA_01_03', 'prob_g2_01_01_pct', 'prob_g2_01_02_pct',
                        'prob_g2_01_03_pct', 'ult_data_geada_le20', 'ult_data_geada_le30']].to_string(index=False))

    print("\n=== MILHO 2a SAFRA — RESUMO REGIONAL POR DATA ===")
    print(resumo_m_data[['data_sem_mmdd', 'PPf_med', 'PA_med', 'PA_ajust_geada_med', 'EC_med',
                         'Tmed_med', 'dias_frio_c4_med', 'prob_geada_2c_ate_mat_pct', 'prob_geada_0c_ate_mat_pct']].to_string(index=False))

    print("\n=== SUCESSÃO SOJA -> MILHO 2a SAFRA — RESUMO POR MUNICÍPIO ===")
    print(resumo_suc_mun[['municipio', 'alt_m', 'data_opt_soja', 'PA_total_na_opt_soja', 'geada_milho_na_opt_soja_pct',
                          'data_opt_sistema_geada', 'data_milho_na_opt_sis', 'PA_total_na_opt_sis',
                          'geada_milho_na_opt_sis_pct', 'ganho_antecipacao_kg_ha', 'data_segura_risco20']].to_string(index=False))

    print("\n=== SUCESSÃO SOJA -> MILHO 2a SAFRA — RESUMO REGIONAL POR DATA DA SOJA ===")
    print(resumo_suc_reg[['data_sem_soja_mmdd', 'data_sem_milho_tipica', 'PA_soja_med',
                          'PA_milho_med', 'PA_milho_geada_med', 'PA_total_med', 'PA_total_geada_med',
                          'prob_geada_soja_pct', 'prob_geada_milho_2c_pct']].to_string(index=False))


if __name__ == '__main__':
    main()
