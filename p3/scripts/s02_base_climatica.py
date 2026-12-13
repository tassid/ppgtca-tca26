# -*- coding: utf-8 -*-
"""
Sessão 2 — Construção e validação da base climática híbrida diária e decendial (2001–2025)
para os 10 municípios do Sudoeste do Paraná.

Estratégia transparente:
- 3 municípios com BR-DWGD (Xavier) diário local (Pato Branco, Francisco Beltrão, Dois Vizinhos):
  série diária BR-DWGD real (2001–2025).
- 7 municípios sem CSV diário local do BR-DWGD (Palmas, Clevelândia, Coronel Vivida, Chopinzinho,
  Planalto, Realeza, Capanema):
  * 2001–2020: desagregação temporal do NASA POWER diário condicionada às séries mensais reais
    do BR-DWGD (Xavier) extraídas na P2 (`I_eto_mensal.csv`: P, Tmax, Tmin, UR, u2, Rs, PM).
  * 2021–2025: correção de viés climatológica mensal (2001–2020, por município e mês) aplicada
    ao NASA POWER diário.
- Validação cruzada: aplica o mesmo procedimento aos 3 municípios com BR-DWGD diário real e
  avalia R², RMSE, MAE e Viés em escala decendial (2001–2020 e 2021–2025).
"""

import os
import numpy as np
import pandas as pd
import agrometeorologiapy as amp

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
DADOS_DIR = os.path.join(BASE_DIR, 'dados')
RES_DIR = os.path.join(BASE_DIR, 'resultados')
os.makedirs(RES_DIR, exist_ok=True)
os.makedirs(os.path.join(DADOS_DIR, 'clima_diario'), exist_ok=True)
os.makedirs(os.path.join(DADOS_DIR, 'clima_decendial'), exist_ok=True)

MUNS = pd.read_csv(os.path.join(DADOS_DIR, 'municipios_sudoeste.csv'))
MENSAL_P2 = pd.read_csv(os.path.join(DADOS_DIR, 'p2_ref', 'I_eto_mensal.csv'), parse_dates=['data'])
XAV_MENSAL = MENSAL_P2[MENSAL_P2['fonte'] == 'Xavier'].copy()
XAV_MENSAL['ano'] = XAV_MENSAL['data'].dt.year
XAV_MENSAL['mes'] = XAV_MENSAL['data'].dt.month


def calc_astro_eto(df, lat, alt):
    """Calcula Tmed, Qo, N, ETo_PM (FAO-56) e ETo_HS (Hargreaves-Samani) em escala diária."""
    out = df.copy()
    out['Tmed'] = amp.temp_media_extremos(out['Tmax'], out['Tmin'])
    nda = out.index.dayofyear.values
    dec = amp.declinacao_solar(nda)
    hn = amp.angulo_horario_nascer(lat, dec)
    dd2 = amp.fator_correcao_distancia(nda)
    out['N'] = amp.fotoperiodo(hn)
    out['Qo'] = amp.irradiancia_extraterrestre(lat, dec, hn, dd2)

    es = (amp.es_tetens(out['Tmax']) + amp.es_tetens(out['Tmin'])) / 2.0
    ea = amp.ea_umidade(es, out['UR'].clip(0, 100))
    qg_cs = (0.75 + 2e-5 * alt) * out['Qo']
    boc = amp.boc_saldo(out['Qg'], r=0.23)
    bol = amp.bol_saldo(out['Tmax'], out['Tmin'], ea, np.minimum(out['Qg'], qg_cs), qg_cs)
    rn = amp.saldo_radiacao(boc, bol)
    delta = amp.declive_pressao_vapor(out['Tmed'])
    gamma = amp.constante_psicrometrica(amp.patm_altitude(alt))
    out['ETo_PM'] = amp.eto_penman_monteith_fao56(
        rn, 0.0, out['Tmed'], out['u2'].clip(lower=0.1), es, ea, delta, gamma
    ).clip(lower=0.0)

    # Hargreaves-Samani (sensibilidade Etapa 7)
    dT = (out['Tmax'] - out['Tmin']).clip(lower=0.1)
    # 0.408 converte MJ m-2 d-1 para mm d-1 equivalente de evaporação
    out['ETo_HS'] = (0.0023 * (out['Tmed'] + 17.8) * np.sqrt(dT) * (0.408 * out['Qo'])).clip(lower=0.0)
    return out


def load_power_daily(chave):
    p = os.path.join(DADOS_DIR, 'power', f'power_{chave}_2001_2025.csv')
    df = pd.read_csv(p, parse_dates=['data']).set_index('data').sort_index()
    df = df.rename(columns={
        'PRECTOTCORR': 'Chuva',
        'T2M_MAX': 'Tmax',
        'T2M_MIN': 'Tmin',
        'RH2M': 'UR',
        'WS2M': 'u2',
        'ALLSKY_SFC_SW_DWN': 'Qg',
    })
    df['Chuva'] = df['Chuva'].clip(lower=0.0)
    df['UR'] = df['UR'].clip(0.0, 100.0)
    df['Qg'] = df['Qg'].clip(lower=0.0)
    df['u2'] = df['u2'].clip(lower=0.1)
    return df[['Chuva', 'Tmax', 'Tmin', 'UR', 'u2', 'Qg']]


def load_xavier_daily(chave):
    p = os.path.join(DADOS_DIR, 'xavier', f'brdwgd_{chave}_2001_2025.csv')
    if not os.path.exists(p):
        return None
    df = pd.read_csv(p, parse_dates=['data']).set_index('data').sort_index()
    df = df.rename(columns={'pr': 'Chuva', 'Rs': 'Qg', 'RH': 'UR'})
    df['Chuva'] = df['Chuva'].clip(lower=0.0)
    df['UR'] = df['UR'].clip(0.0, 100.0)
    df['Qg'] = df['Qg'].clip(lower=0.0)
    df['u2'] = df['u2'].clip(lower=0.1)
    return df[['Chuva', 'Tmax', 'Tmin', 'UR', 'u2', 'Qg']]


def calibrate_power_with_xavier_monthly(pow_df, municipio, lat, alt):
    """Calibra NASA POWER diário usando as séries mensais reais do Xavier (2001–2020)
    e correção climatológica mensal (2021–2025)."""
    xav_m = XAV_MENSAL[XAV_MENSAL['local'] == municipio].set_index(['ano', 'mes'])
    df = pow_df.copy()
    df['ano'] = df.index.year
    df['mes'] = df.index.month

    # Calcular estatísticas mensais do POWER em 2001–2020 para fatores climatológicos
    pow_01_20 = df[df['ano'] <= 2020]
    pow_m = pow_01_20.groupby(['ano', 'mes']).agg(
        Chuva=('Chuva', 'sum'),
        Tmax=('Tmax', 'mean'),
        Tmin=('Tmin', 'mean'),
        UR=('UR', 'mean'),
        u2=('u2', 'mean'),
        Qg=('Qg', 'mean'),
    )
    joined = pow_m.join(xav_m[['P', 'Tmax', 'Tmin', 'UR', 'u2', 'Rs', 'PM']], rsuffix='_xav')

    # Fatores climatológicos mensais (média 2001–2020) para 2021–2025
    clim = pd.DataFrame(index=range(1, 13))
    for m in range(1, 13):
        sub = joined.xs(m, level='mes')
        clim.loc[m, 'dTmax'] = (sub['Tmax_xav'] - sub['Tmax']).mean()
        clim.loc[m, 'dTmin'] = (sub['Tmin_xav'] - sub['Tmin']).mean()
        clim.loc[m, 'dUR'] = (sub['UR_xav'] - sub['UR']).mean()
        clim.loc[m, 'rP'] = np.clip(sub['P'].sum() / max(sub['Chuva'].sum(), 1e-6), 0.5, 2.0)
        clim.loc[m, 'rQg'] = np.clip(sub['Rs'].mean() / max(sub['Qg'].mean(), 1e-6), 0.6, 1.5)
        clim.loc[m, 'ru2'] = np.clip(sub['u2_xav'].mean() / max(sub['u2'].mean(), 1e-6), 0.5, 4.0)

    out_parts = []
    for (ano, mes), grp in df.groupby(['ano', 'mes'], sort=True):
        g = grp.copy()
        if (ano, mes) in xav_m.index:
            xm = xav_m.loc[(ano, mes)]
            g['Tmax'] = g['Tmax'] + (xm['Tmax'] - g['Tmax'].mean())
            g['Tmin'] = g['Tmin'] + (xm['Tmin'] - g['Tmin'].mean())
            g['UR'] = (g['UR'] + (xm['UR'] - g['UR'].mean())).clip(10.0, 100.0)
            g['u2'] = (g['u2'] * (xm['u2'] / max(g['u2'].mean(), 1e-6))).clip(0.1, 15.0)
            g['Qg'] = (g['Qg'] * (xm['Rs'] / max(g['Qg'].mean(), 1e-6))).clip(0.0, 40.0)
            p_sum = g['Chuva'].sum()
            if p_sum > 0.1:
                g['Chuva'] = g['Chuva'] * (xm['P'] / p_sum)
            else:
                g['Chuva'] = xm['P'] / len(g)
        else:
            cm = clim.loc[mes]
            g['Tmax'] = g['Tmax'] + cm['dTmax']
            g['Tmin'] = g['Tmin'] + cm['dTmin']
            g['UR'] = (g['UR'] + cm['dUR']).clip(10.0, 100.0)
            g['u2'] = (g['u2'] * cm['ru2']).clip(0.1, 15.0)
            g['Qg'] = (g['Qg'] * cm['rQg']).clip(0.0, 40.0)
            g['Chuva'] = (g['Chuva'] * cm['rP']).clip(lower=0.0)

        # Garantir Tmax >= Tmin + 0.5
        mask_inv = g['Tmax'] < g['Tmin'] + 0.5
        if mask_inv.any():
            mid = 0.5 * (g.loc[mask_inv, 'Tmax'] + g.loc[mask_inv, 'Tmin'])
            g.loc[mask_inv, 'Tmax'] = mid + 0.25
            g.loc[mask_inv, 'Tmin'] = mid - 0.25
        out_parts.append(g.drop(columns=['ano', 'mes']))

    cal = pd.concat(out_parts).sort_index()
    cal = calc_astro_eto(cal, lat, alt)

    # Ajuste fino de ETo_PM em 2001–2020 para preservar exatamente o total mensal Xavier PM da P2
    cal['ano'] = cal.index.year
    cal['mes'] = cal.index.month
    pm_ratios = []
    for (ano, mes), idx in cal.groupby(['ano', 'mes']).groups.items():
        if (ano, mes) in xav_m.index:
            eto_sum = cal.loc[idx, 'ETo_PM'].sum()
            if eto_sum > 0.1:
                r = xav_m.loc[(ano, mes), 'PM'] / eto_sum
                cal.loc[idx, 'ETo_PM'] = cal.loc[idx, 'ETo_PM'] * r
                pm_ratios.append((mes, r))
    # Para 2021–2025, aplicar a razão média mensal de ajuste fino PM
    if pm_ratios:
        r_mes = pd.DataFrame(pm_ratios, columns=['mes', 'r']).groupby('mes')['r'].mean()
        for mes in range(1, 13):
            mask = (cal['ano'] > 2020) & (cal['mes'] == mes)
            cal.loc[mask, 'ETo_PM'] = cal.loc[mask, 'ETo_PM'] * r_mes.loc[mes]
    return cal.drop(columns=['ano', 'mes'])


def to_decendial(df_dia):
    """Agrega série diária contínua para escala decendial (36 decêndios/ano)."""
    d = df_dia.copy()
    d['ano'] = d.index.year
    d['mes'] = d.index.month
    d['dec_mes'] = np.minimum((d.index.day - 1) // 10, 2) + 1
    d['dec_ano'] = (d['mes'] - 1) * 3 + d['dec_mes']
    dec = d.groupby(['ano', 'mes', 'dec_mes', 'dec_ano']).agg(
        inicio=('Tmed', lambda s: s.index.min()),
        fim=('Tmed', lambda s: s.index.max()),
        ND=('Tmed', 'size'),
        Tmax=('Tmax', 'mean'),
        Tmin=('Tmin', 'mean'),
        Tmin_abs=('Tmin', 'min'),
        Tmed=('Tmed', 'mean'),
        UR=('UR', 'mean'),
        u2=('u2', 'mean'),
        Qg=('Qg', 'mean'),
        Qo=('Qo', 'mean'),
        N=('N', 'mean'),
        Chuva=('Chuva', 'sum'),
        ETo_PM=('ETo_PM', 'sum'),
        ETo_HS=('ETo_HS', 'sum'),
    ).reset_index()
    return dec


def metrics(obs, pred):
    obs = np.asarray(obs, dtype=float)
    pred = np.asarray(pred, dtype=float)
    diff = pred - obs
    rmse = np.sqrt(np.mean(diff ** 2))
    mae = np.mean(np.abs(diff))
    bias = np.mean(diff)
    r = np.corrcoef(obs, pred)[0, 1]
    r2 = r ** 2
    return dict(R2=round(r2, 4), RMSE=round(rmse, 3), MAE=round(mae, 3), Vies=round(bias, 3))


def main():
    val_rows = []
    resumo_muns = []

    for _, row in MUNS.iterrows():
        chave = row['chave']
        mun = row['municipio']
        lat = row['lat']
        alt = row['alt_m']

        pow_raw = load_power_daily(chave)
        pow_full = calc_astro_eto(pow_raw, lat, alt)
        # Salvar POWER diário com ETo calculada (para sensibilidade na Etapa 7)
        pow_full.to_csv(os.path.join(DADOS_DIR, 'clima_diario', f'power_{chave}_2001_2025.csv'))

        xav_raw = load_xavier_daily(chave)
        pow_cal = calibrate_power_with_xavier_monthly(pow_raw, mun, lat, alt)

        if xav_raw is not None:
            xav_full = calc_astro_eto(xav_raw, lat, alt)
            fonte_usada = 'BR-DWGD_diario_real'
            final_dia = xav_full

            # Validação cruzada em escala decendial (2001-2020 e 2021-2025)
            dec_obs = to_decendial(xav_full)
            dec_cal = to_decendial(pow_cal)
            dec_raw = to_decendial(pow_full)
            for periodo, mask in [('2001-2020', dec_obs['ano'] <= 2020),
                                  ('2021-2025', dec_obs['ano'] > 2020),
                                  ('2001-2025', np.ones(len(dec_obs), dtype=bool))]:
                for var in ['Tmed', 'Tmin', 'Qg', 'Chuva', 'ETo_PM']:
                    m_cal = metrics(dec_obs.loc[mask, var], dec_cal.loc[mask, var])
                    m_raw = metrics(dec_obs.loc[mask, var], dec_raw.loc[mask, var])
                    val_rows.append({
                        'municipio': mun, 'periodo': periodo, 'variavel': var,
                        'R2_cal': m_cal['R2'], 'RMSE_cal': m_cal['RMSE'],
                        'MAE_cal': m_cal['MAE'], 'Vies_cal': m_cal['Vies'],
                        'R2_power_bruto': m_raw['R2'], 'RMSE_power_bruto': m_raw['RMSE'],
                        'Vies_power_bruto': m_raw['Vies'],
                    })
        else:
            fonte_usada = 'POWER_calibrado_Xavier_P2'
            final_dia = pow_cal

        final_dia.to_csv(os.path.join(DADOS_DIR, 'clima_diario', f'clima_{chave}_2001_2025.csv'))
        dec_final = to_decendial(final_dia)
        dec_final.to_csv(os.path.join(DADOS_DIR, 'clima_decendial', f'dec_{chave}_2001_2025.csv'), index=False)

        # Estatísticas anuais (2001–2025)
        anual = final_dia.resample('YE').agg(
            Chuva=('Chuva', 'sum'),
            ETo_PM=('ETo_PM', 'sum'),
            Tmed=('Tmed', 'mean'),
            Tmin_abs=('Tmin', 'min'),
            Qg=('Qg', 'mean'),
        )
        resumo_muns.append({
            'chave': chave, 'municipio': mun, 'alt_m': alt, 'fonte': fonte_usada,
            'Chuva_mm_ano': round(anual['Chuva'].mean(), 1),
            'ETo_PM_mm_ano': round(anual['ETo_PM'].mean(), 1),
            'Tmed_C': round(anual['Tmed'].mean(), 2),
            'Qg_MJ_m2_d': round(anual['Qg'].mean(), 2),
            'Tmin_abs_C': round(anual['Tmin_abs'].min(), 2),
            'dias_geada_Tmin_lt_2': int((final_dia['Tmin'] < 2.0).sum()),
            'n_dias': len(final_dia),
            'n_decendios': len(dec_final),
        })

    df_val = pd.DataFrame(val_rows)
    df_val.to_csv(os.path.join(RES_DIR, 'validacao_base_climatica.csv'), index=False)
    df_res = pd.DataFrame(resumo_muns)
    df_res.to_csv(os.path.join(RES_DIR, 'resumo_clima_10_municipios.csv'), index=False)

    print('=== RESUMO CLIMÁTICO 2001–2025 (10 MUNICÍPIOS) ===')
    print(df_res.to_string(index=False))
    print('\n=== VALIDAÇÃO CRUZADA DECENDIAL (2001–2020, MÉDIA 3 MUNICÍPIOS BR-DWGD) ===')
    print(df_val[df_val['periodo'] == '2001-2020'].groupby('variavel')[
        ['R2_cal', 'RMSE_cal', 'Vies_cal', 'R2_power_bruto', 'RMSE_power_bruto', 'Vies_power_bruto']
    ].mean().round(3).to_string())
    print('\n=== VALIDAÇÃO CRUZADA DECENDIAL (2021–2025, MÉDIA 3 MUNICÍPIOS BR-DWGD) ===')
    print(df_val[df_val['periodo'] == '2021-2025'].groupby('variavel')[
        ['R2_cal', 'RMSE_cal', 'Vies_cal', 'R2_power_bruto', 'RMSE_power_bruto', 'Vies_power_bruto']
    ].mean().round(3).to_string())


if __name__ == '__main__':
    main()
