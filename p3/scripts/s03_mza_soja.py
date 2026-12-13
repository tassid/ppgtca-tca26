# -*- coding: utf-8 -*-
"""
Sessão 3 — Simulação completa do MZA-FAO para Soja (ciclo 125 d) no Sudoeste do PR.
10 municípios x 11 datas decendiais (11/09 a 21/12) x 24 safras (2001/02 a 2024/25) = 2.640 ciclos.

Inclui:
1. Cenário base: AD = 1,0 mm/cm (CAD crescente com Zr: 20 -> 60 mm), ETo_PM, Qg de referência.
2. Comparação estrutural: CAD crescente vs CAD fixa (50 mm) e Produtório por fase vs Etapa única (ky=0,85).
3. Propagação da incerteza de Qg da P1 (modelos regionais CD, BC e HG calibrados na P1) até PPf e PA.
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

# Datas decendiais de semeadura da soja (Região 3 PR — janela legal 11/09 a 10/01)
DATAS_SOJA = [
    (9, 11), (9, 21),
    (10, 1), (10, 11), (10, 21),
    (11, 1), (11, 11), (11, 21),
    (12, 1), (12, 11), (12, 21),
]
ANOS_SAFRAS = list(range(2001, 2025))  # 2001/02 a 2024/25 (24 safras completas)

# Parâmetros regionais de Qg calibrados na P1 (etapa3_parametros_regionais.csv)
P1_PARAMS = {
    'CD': dict(b=0.4307013142786913, Tnc=299.9999999999984),
    'BC': dict(b=0.062213853761918174, c=2.2516170973844813),
    'HG': dict(b=0.175948753769343, c=-2.0116282280963675),
}


def adicionar_qg_p1(df):
    """Calcula Qg estimado pelos modelos regionais da P1 (CD, BC, HG) usando apenas temperatura e Qo."""
    d = df.copy()
    dTi = (d['Tmax'] - (d['Tmin'] + d['Tmin'].shift(-1)) / 2.0).ffill()
    dTi = np.clip(dTi.values, 0.0, None)
    dTavg = pd.Series(dTi, index=d.index).rolling(7, center=True, min_periods=1).mean().values
    dTavg = np.maximum(dTavg, 0.5)
    Tavg = d['Tmed'].rolling(7, center=True, min_periods=1).mean().values

    Qo = d['Qo'].values
    Tmin = d['Tmin'].values

    # CD (Chen et al., melhor modelo regional da P1, EF = 0.739)
    fT = 0.017 * np.exp(np.exp(-0.053 * Tavg))
    qg_cd = 0.75 * (1.0 - np.exp(-P1_PARAMS['CD']['b'] * fT * (dTi ** 2) * np.exp(Tmin / P1_PARAMS['CD']['Tnc']))) * Qo

    # BC (Bristow-Campbell, 2o melhor da P1, EF = 0.736)
    qg_bc = 0.75 * (1.0 - np.exp(-P1_PARAMS['BC']['b'] * (dTi ** P1_PARAMS['BC']['c']) / dTavg)) * Qo

    # HG (Hargreaves, modelo mais simples da P1, EF = 0.657)
    qg_hg = P1_PARAMS['HG']['b'] * Qo * np.sqrt(dTi) + P1_PARAMS['HG']['c']

    # Limites físicos (0.05*Qo <= Qg <= 0.80*Qo)
    d['Qg_P1_CD'] = np.clip(qg_cd, 0.05 * Qo, 0.80 * Qo)
    d['Qg_P1_BC'] = np.clip(qg_bc, 0.05 * Qo, 0.80 * Qo)
    d['Qg_P1_HG'] = np.clip(qg_hg, 0.05 * Qo, 0.80 * Qo)
    return d


def metricas_erro(obs, est):
    obs = np.asarray(obs, dtype=float)
    est = np.asarray(est, dtype=float)
    diff = est - obs
    rmse = float(np.sqrt(np.mean(diff ** 2)))
    vies = float(np.mean(diff))
    mae = float(np.mean(np.abs(diff)))
    med_obs = float(np.mean(obs))
    rrmse = 100.0 * rmse / med_obs if med_obs != 0 else np.nan
    vies_pct = 100.0 * vies / med_obs if med_obs != 0 else np.nan
    ss_res = float(np.sum(diff ** 2))
    ss_tot = float(np.sum((obs - med_obs) ** 2))
    r2 = float(np.corrcoef(obs, est)[0, 1] ** 2) if np.std(obs) > 0 and np.std(est) > 0 else np.nan
    ef = 1.0 - ss_res / ss_tot if ss_tot > 0 else np.nan
    denom_d = float(np.sum((np.abs(est - med_obs) + np.abs(obs - med_obs)) ** 2))
    d_willmott = 1.0 - ss_res / denom_d if denom_d > 0 else np.nan
    return dict(
        RMSE=round(rmse, 2),
        RRMSE_pct=round(rrmse, 2),
        MAE=round(mae, 2),
        Vies=round(vies, 2),
        Vies_pct=round(vies_pct, 2),
        R2=round(r2, 4),
        EF=round(ef, 4),
        d_Willmott=round(d_willmott, 4),
    )


def main():
    t0 = time.time()
    muns = pd.read_csv(os.path.join(DADOS_DIR, "municipios_sudoeste.csv"))

    registros_base = []
    registros_qg_p1 = []
    metricas_qg_diario = []

    for _, row in muns.iterrows():
        chave = row['chave']
        mun = row['municipio']
        lat = float(row['lat'])
        alt = float(row['alt_m'])

        arq = os.path.join(DADOS_DIR, "clima_diario", f"clima_{chave}_2001_2025.csv")
        df = pd.read_csv(arq, parse_dates=['data']).set_index('data').sort_index()
        df = adicionar_qg_p1(df)

        # Métricas diárias de Qg da P1 no município (2001-2025)
        for mod in ['CD', 'BC', 'HG']:
            m_dia = metricas_erro(df['Qg'].values, df[f'Qg_P1_{mod}'].values)
            m_dia.update(chave=chave, municipio=mun, alt_m=alt, modelo_qg=mod, escala='diario_2001_2025')
            metricas_qg_diario.append(m_dia)

        for ano in ANOS_SAFRAS:
            safra = f"{ano}/{str(ano + 1)[-2:]}"
            for mes, dia in DATAS_SOJA:
                dt_str = f"{ano}-{mes:02d}-{dia:02d}"
                mmdd = f"{dia:02d}/{mes:02d}"

                # 1) Cenário base: AD = 1.0 mm/cm (CAD crescente com Zr: 20 -> 60 mm)
                out_base = mza.simular_ciclo_mza(
                    df, dt_str, lat, cultura='soja', ad_mm_cm=1.0, cad_fixa=None,
                    retornar_detalhes=True
                )
                if out_base is None:
                    continue
                res, dec, _ = out_base

                # 2) Comparação CAD fixa 50 mm sobre os mesmos decêndios já agregados
                p_soja = mza.CULTURAS['soja']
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
                    ky_fases=p_soja['ky'],
                    ky_ciclo=p_soja['ky_ciclo'],
                )
                pa_cad50 = round(pen50['PA_prod'], 2)
                ec_cad50 = round(pen50['EC_prod'], 4)
                def_cad50 = round(float(dec['DEF50'].sum()), 1)

                rec = dict(
                    chave=chave,
                    municipio=mun,
                    alt_m=alt,
                    safra=safra,
                    data_sem_mmdd=mmdd,
                    **res,
                    PA_cad50=pa_cad50,
                    EC_cad50=ec_cad50,
                    DEF_ciclo_cad50=def_cad50,
                    diff_PA_unica_prod=round(res['PA_unica'] - res['PA'], 2),
                    diff_PA_cad50_cresc=round(pa_cad50 - res['PA'], 2),
                )
                registros_base.append(rec)

                # 3) Propagação de Qg da P1 (CD, BC, HG) mantendo chuva, ETo_PM e EC idênticos
                data_sem = pd.Timestamp(dt_str)
                data_col = data_sem + pd.Timedelta(days=124)
                dia_slice = df.loc[data_sem:data_col]
                dec_mes = np.minimum((dia_slice.index.day - 1) // 10, 2) + 1
                chave_dec = [dia_slice.index.year, dia_slice.index.month, dec_mes]
                qg_decs = dia_slice.groupby(chave_dec, sort=True)[['Qg_P1_CD', 'Qg_P1_BC', 'Qg_P1_HG']].mean()

                rec_p1 = dict(
                    chave=chave,
                    municipio=mun,
                    alt_m=alt,
                    safra=safra,
                    data_sem_mmdd=mmdd,
                    Qg_ref=res['Qg_ciclo'],
                    PPf_ref=res['PPf'],
                    PA_ref=res['PA'],
                    EC_ref=res['EC'],
                )
                for mod in ['CD', 'BC', 'HG']:
                    r_ppf = mza.calcular_ppbp_ppf_decendio(
                        Qo=dec['Qo'].values,
                        Qg=qg_decs[f'Qg_P1_{mod}'].values,
                        Tmed=dec['Tmed'].values,
                        lat=lat,
                        ND=dec['ND'].values,
                        rota=p_soja['rota'],
                        iaf_max=p_soja['IAF'],
                        Cc=p_soja['Cc'],
                        U=p_soja['U'],
                    )
                    ppf_mod = float(np.sum(r_ppf['PPf_dec']))
                    pa_mod = ppf_mod * res['EC']
                    rec_p1[f'Qg_{mod}'] = round(float(dia_slice[f'Qg_P1_{mod}'].mean()), 2)
                    rec_p1[f'PPf_{mod}'] = round(ppf_mod, 2)
                    rec_p1[f'PA_{mod}'] = round(pa_mod, 2)
                    rec_p1[f'diff_PPf_{mod}'] = round(ppf_mod - res['PPf'], 2)
                    rec_p1[f'diff_PA_{mod}'] = round(pa_mod - res['PA'], 2)
                registros_qg_p1.append(rec_p1)

    df_base = pd.DataFrame(registros_base)
    df_p1 = pd.DataFrame(registros_qg_p1)

    # Salvar simulações completas
    p_base = os.path.join(RES_DIR, "soja_simulacoes_base.csv")
    df_base.to_csv(p_base, index=False, encoding='utf-8-sig')

    p_p1 = os.path.join(RES_DIR, "soja_propagacao_qg_p1.csv")
    df_p1.to_csv(p_p1, index=False, encoding='utf-8-sig')

    # Resumo por município x data de semeadura (110 linhas)
    ordem_datas = [f"{d:02d}/{m:02d}" for m, d in DATAS_SOJA]
    df_base['data_ordem'] = df_base['data_sem_mmdd'].map({d: i for i, d in enumerate(ordem_datas)})

    def agg_mun_data(g):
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
            'CV_PA_pct': round(100.0 * g['PA'].std(ddof=1) / g['PA'].mean(), 1),
            'EC_med': round(g['EC'].mean(), 3),
            'PA_unica_med': round(g['PA_unica'].mean(), 1),
            'diff_unica_prod_med': round(g['diff_PA_unica_prod'].mean(), 1),
            'PA_cad50_med': round(g['PA_cad50'].mean(), 1),
            'diff_cad50_cresc_med': round(g['diff_PA_cad50_cresc'].mean(), 1),
            'Chuva_med': round(g['Chuva_ciclo'].mean(), 1),
            'ETc_med': round(g['ETc_ciclo'].mean(), 1),
            'DEF_med': round(g['DEF_ciclo'].mean(), 1),
            'DEF_veg_med': round(g['DEF_veg'].mean(), 1),
            'DEF_flor_med': round(g['DEF_flor'].mean(), 1),
            'DEF_form_med': round(g['DEF_form'].mean(), 1),
            'Tmed_med': round(g['Tmed_ciclo'].mean(), 2),
            'Qg_med': round(g['Qg_ciclo'].mean(), 2),
            'prob_geada_2c_pct': round(100.0 * (g['dias_geada_2c'] > 0).mean(), 1),
            'prob_EC_ge_080_pct': round(100.0 * (g['EC'] >= 0.80).mean(), 1),
            'prob_PA_lt_2500_pct': round(100.0 * (g['PA'] < 2500.0).mean(), 1),
        })

    resumo_md = (
        df_base.groupby(['chave', 'municipio', 'alt_m', 'data_ordem', 'data_sem_mmdd'], as_index=False)
        .apply(agg_mun_data, include_groups=False)
        .sort_values(['alt_m', 'data_ordem'], ascending=[False, True])
        .drop(columns=['data_ordem'])
    )
    p_md = os.path.join(RES_DIR, "soja_resumo_mun_data.csv")
    resumo_md.to_csv(p_md, index=False, encoding='utf-8-sig')

    # Resumo por município (10 linhas)
    res_mun_rows = []
    for _, mrow in muns.iterrows():
        ch = mrow['chave']
        sub_md = resumo_md[resumo_md['chave'] == ch]
        sub_all = df_base[df_base['chave'] == ch]

        best_pa = sub_md.loc[sub_md['PA_med'].idxmax()]
        best_ppf = sub_md.loc[sub_md['PPf_med'].idxmax()]
        worst_pa_data = sub_md.loc[sub_md['PA_med'].idxmin()]
        d_1109 = sub_md[sub_md['data_sem_mmdd'] == '11/09'].iloc[0]

        # Pior e melhor safra na data ótima de PA
        sub_opt = sub_all[sub_all['data_sem_mmdd'] == best_pa['data_sem_mmdd']]
        pior_safra = sub_opt.loc[sub_opt['PA'].idxmin()]
        melhor_safra = sub_opt.loc[sub_opt['PA'].idxmax()]

        # Média na janela típica ZARC (01/10 a 21/11 — 6 datas centrais)
        sub_zarc = sub_all[sub_all['data_sem_mmdd'].isin(['01/10', '11/10', '21/10', '01/11', '11/11', '21/11'])]

        res_mun_rows.append(dict(
            chave=ch,
            municipio=mrow['municipio'],
            alt_m=mrow['alt_m'],
            PPf_media_11datas=round(sub_all['PPf'].mean(), 1),
            PA_media_11datas=round(sub_all['PA'].mean(), 1),
            EC_media_11datas=round(sub_all['EC'].mean(), 3),
            PA_media_zarc_out_nov=round(sub_zarc['PA'].mean(), 1),
            data_otima_PPf=best_ppf['data_sem_mmdd'],
            PPf_otima=best_ppf['PPf_med'],
            data_otima_PA=best_pa['data_sem_mmdd'],
            PA_otima=best_pa['PA_med'],
            EC_na_otima=best_pa['EC_med'],
            CV_na_otima_pct=best_pa['CV_PA_pct'],
            pior_data_PA=worst_pa_data['data_sem_mmdd'],
            PA_pior_data=worst_pa_data['PA_med'],
            pior_safra_na_otima=pior_safra['safra'],
            PA_pior_safra=pior_safra['PA'],
            melhor_safra_na_otima=melhor_safra['safra'],
            PA_melhor_safra=melhor_safra['PA'],
            diff_unica_prod_med=round(sub_all['diff_PA_unica_prod'].mean(), 1),
            diff_unica_prod_max=round(sub_all['diff_PA_unica_prod'].max(), 1),
            diff_cad50_cresc_med=round(sub_all['diff_PA_cad50_cresc'].mean(), 1),
            prob_geada_11_09_pct=d_1109['prob_geada_2c_pct'],
        ))

    resumo_mun = pd.DataFrame(res_mun_rows).sort_values('alt_m', ascending=False)
    p_mun = os.path.join(RES_DIR, "soja_resumo_municipios.csv")
    resumo_mun.to_csv(p_mun, index=False, encoding='utf-8-sig')

    # Resumo da propagação de Qg da P1 (geral 10 mun., 3 mun. base P1, e por município)
    prop_rows = []
    grupos_aval = [
        ('Sudoeste_10mun', df_p1),
        ('Base_P1_3mun_PB_FB_DV', df_p1[df_p1['chave'].isin(['pato_branco', 'francisco_beltrao', 'dois_vizinhos'])]),
    ]
    for _, mrow in muns.iterrows():
        grupos_aval.append((mrow['municipio'], df_p1[df_p1['chave'] == mrow['chave']]))

    for nome_grp, sub in grupos_aval:
        for mod in ['CD', 'BC', 'HG']:
            for var, col_ref, col_est in [
                ('Qg_ciclo', 'Qg_ref', f'Qg_{mod}'),
                ('PPf', 'PPf_ref', f'PPf_{mod}'),
                ('PA', 'PA_ref', f'PA_{mod}'),
            ]:
                met = metricas_erro(sub[col_ref].values, sub[col_est].values)
                prop_rows.append(dict(
                    grupo=nome_grp,
                    modelo_qg=mod,
                    variavel=var,
                    n_ciclos=len(sub),
                    media_ref=round(float(sub[col_ref].mean()), 2),
                    media_est=round(float(sub[col_est].mean()), 2),
                    **met,
                ))

    df_prop_res = pd.DataFrame(prop_rows)
    p_prop_res = os.path.join(RES_DIR, "soja_propagacao_qg_p1_resumo.csv")
    df_prop_res.to_csv(p_prop_res, index=False, encoding='utf-8-sig')

    df_qg_dia = pd.DataFrame(metricas_qg_diario)
    p_qg_dia = os.path.join(RES_DIR, "soja_qg_p1_metricas_diarias.csv")
    df_qg_dia.to_csv(p_qg_dia, index=False, encoding='utf-8-sig')

    # Print resumo no console
    print(f"Concluído em {time.time() - t0:.1f} s | Total de ciclos simulados: {len(df_base)}")
    print("\n=== RESUMO POR MUNICÍPIO (SOJA 125 d, AD=1.0 mm/cm) ===")
    cols_show = [
        'municipio', 'alt_m', 'PPf_media_11datas', 'PA_media_11datas', 'EC_media_11datas',
        'data_otima_PA', 'PA_otima', 'CV_na_otima_pct', 'pior_safra_na_otima', 'PA_pior_safra',
        'diff_unica_prod_med', 'diff_cad50_cresc_med', 'prob_geada_11_09_pct'
    ]
    print(resumo_mun[cols_show].to_string(index=False))

    print("\n=== PROPAGAÇÃO DE Qg DA P1 (SUDOESTE 10 MUN. vs BASE P1 3 MUN.) ===")
    sub_p = df_prop_res[df_prop_res['grupo'].isin(['Sudoeste_10mun', 'Base_P1_3mun_PB_FB_DV'])]
    print(sub_p[['grupo', 'modelo_qg', 'variavel', 'RMSE', 'RRMSE_pct', 'Vies', 'Vies_pct', 'R2', 'd_Willmott']].to_string(index=False))


if __name__ == '__main__':
    main()
