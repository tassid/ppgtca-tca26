# -*- coding: utf-8 -*-
"""
Motor do Modelo da Zona Agroecológica da FAO (MZA-FAO) — Projeto 3 (TCA26 / PPGTCA-UTFPR).

Segue fielmente as equações e convenções de:
- Doorenbos & Kassam (1979, 1994) — FAO Irrigation and Drainage Paper 33
- Allen et al. (1998) — FAO-56
- Barbieri & Tuon (1992); Pereira, Angelocci & Sentelhas (2002)
- Battisti et al. (2013); Cangela et al. (2021)
- Roteiro e notebook de referência da Aula 03 (Prof. Dr. Fabrício C. de Oliveira).
"""

import numpy as np
import pandas as pd
import agrometeorologiapy as amp

FASES = ['Vegetativa', 'Floração', 'Formação da produção', 'Maturação']
ZR0 = 0.20  # profundidade radicular inicial na semeadura (m)

# Parâmetros de referência da Aula 03 (Seção 5.1 e 5.2)
CULTURAS = {
    'soja': dict(
        nome='Soja', rota='C3',
        ini=20, dev=30, flor=20, form=35, mat=20,
        kc=(0.40, 1.15, 0.50),
        ky=(0.2, 0.8, 1.0, 0.0),
        IAF=4.5, Cc=0.35, U=13.0, Zmax=0.60, ky_ciclo=0.85,
    ),
    'milho2': dict(
        nome='Milho 2ª safra', rota='C4',
        ini=15, dev=35, flor=15, form=40, mat=15,
        kc=(0.30, 1.20, 0.35),
        ky=(0.4, 1.5, 0.5, 0.2),
        IAF=5.0, Cc=0.35, U=13.0, Zmax=0.80, ky_ciclo=1.25,
    ),
    'milho1': dict(
        nome='Milho 1ª safra', rota='C4',
        ini=20, dev=40, flor=20, form=45, mat=15,
        kc=(0.30, 1.20, 0.35),
        ky=(0.4, 1.5, 0.5, 0.2),
        IAF=5.0, Cc=0.35, U=13.0, Zmax=0.80, ky_ciclo=1.25,
    ),
}


def ciaf_calc(iaf_max):
    """Correção de índice de área foliar (CIAF). IAF >= 5 -> 0.5."""
    if iaf_max >= 5.0:
        return 0.5
    return 0.0093 + 0.185 * iaf_max - 0.0175 * (iaf_max ** 2)


def correcao_temperatura(T, rota):
    """Retorna (cTn, cTc) para culturas C3 ou C4 (Barbieri & Tuon, 1992), limitadas a >= 0."""
    T = np.asarray(T, dtype=float)
    if rota == 'C4':
        alta = T >= 16.5
        cTn = np.where(
            alta,
            -1.064 + 0.173 * T - 0.0029 * T ** 2,
            -4.16 + 0.4325 * T - 0.00725 * T ** 2,
        )
        cTc = np.where(
            alta,
            -4.16 + 0.4325 * T - 0.00725 * T ** 2,
            -9.32 + 0.865 * T - 0.0145 * T ** 2,
        )
    else:
        cTn = -0.0425 + 0.035 * T + 0.00325 * T ** 2 - 0.0000925 * T ** 3
        cTc = 0.583 + 0.014 * T + 0.0013 * T ** 2 - 0.000037 * T ** 3
    return np.clip(cTn, 0.0, None), np.clip(cTc, 0.0, None)


def kc_fao56(das, p):
    """Curva diária de kc da FAO-56 em função dos dias após a semeadura (DAS)."""
    ki, km, ke = p['kc']
    veg = p['ini'] + p['dev']
    fim_ini = p['ini']
    fim_dev = veg
    fim_mid = veg + p['flor'] + p['form']
    return np.select(
        [das <= fim_ini, das <= fim_dev, das <= fim_mid],
        [
            ki,
            ki + (km - ki) * (das - fim_ini) / p['dev'],
            km,
        ],
        km + (ke - km) * (das - fim_mid) / p['mat'],
    )


def saxton_rawls_ad(areia_frac, argila_frac, mo_pct=3.0):
    """
    Função de pedotransferência de Saxton & Rawls (2006) para Água Disponível (AD, mm/cm).
    areia_frac, argila_frac: frações decimais (0 a 1); mo_pct: matéria orgânica (%).
    Retorna dict com CC (m3/m3), PMP (m3/m3) e AD_mm_cm.
    """
    S = areia_frac
    C = argila_frac
    OM = mo_pct

    # Ponto de murcha permanente (1500 kPa)
    t1500t = (-0.024 * S + 0.487 * C + 0.006 * OM
              + 0.005 * (S * OM) - 0.013 * (C * OM) + 0.068 * (S * C) + 0.031)
    pmp = t1500t + (0.14 * t1500t - 0.02)

    # Capacidade de campo (33 kPa)
    t33t = (-0.251 * S + 0.195 * C + 0.011 * OM
            + 0.006 * (S * OM) - 0.027 * (C * OM) + 0.452 * (S * C) + 0.299)
    cc = t33t + (1.283 * (t33t ** 2) - 0.374 * t33t - 0.015)

    ad_mm_cm = max(cc - pmp, 0.01) * 10.0  # m3/m3 * 10 mm/cm
    return dict(CC=round(cc, 4), PMP=round(pmp, 4), AD_mm_cm=round(ad_mm_cm, 3))


def calcular_ppbp_ppf_decendio(Qo, Qg, Tmed, lat, ND, rota, iaf_max, Cc, U):
    """Calcula PPBc, PPBn, PPBp (kg MS/ha/d) e contribuição do decêndio para PPf (kg/ha)."""
    a_ang = 0.29 * np.cos(np.radians(lat))
    b_ang = 0.52
    nN = np.clip((Qg / Qo - a_ang) / b_ang, 0.0, 1.0)
    cTn, cTc = correcao_temperatura(Tmed, rota)
    PPBc = (107.2 + 8.604 * Qo) * cTc * nN
    PPBn = (31.7 + 5.234 * Qo) * cTn * (1.0 - nN)
    PPBp = PPBc + PPBn
    CIAF = ciaf_calc(iaf_max)
    CR = np.where(np.asarray(Tmed) < 20.0, 0.6, 0.5)
    PPf_dec = PPBp * ND * CIAF * CR * Cc / (1.0 - 0.01 * U)
    return dict(nN=nN, cTn=cTn, cTc=cTc, PPBc=PPBc, PPBn=PPBn, PPBp=PPBp,
                CIAF=CIAF, CR=CR, PPf_dec=PPf_dec)


def penalizar_produtividade(PPf, etc_fases, etr_fases, ky_fases, ky_ciclo):
    """Calcula PA pelo produtório (Battisti et al.) e em etapa única (Doorenbos & Kassam)."""
    etc_fases = np.asarray(etc_fases, dtype=float)
    etr_fases = np.asarray(etr_fases, dtype=float)
    ky_fases = np.asarray(ky_fases, dtype=float)

    razao = np.where(etc_fases > 0, np.clip(etr_fases / etc_fases, 0.0, 1.0), 1.0)
    fatores = np.clip(1.0 - ky_fases * (1.0 - razao), 0.0, 1.0)

    PA_prod = float(PPf * np.prod(fatores))
    EC_prod = PA_prod / PPf if PPf > 0 else 0.0

    razao_ciclo = np.clip(etr_fases.sum() / max(etc_fases.sum(), 1e-9), 0.0, 1.0)
    fator_unico = max(0.0, 1.0 - ky_ciclo * (1.0 - razao_ciclo))
    PA_unica = float(PPf * fator_unico)
    EC_unica = PA_unica / PPf if PPf > 0 else 0.0

    return dict(
        fatores=fatores,
        PA_prod=PA_prod, EC_prod=EC_prod,
        PA_unica=PA_unica, EC_unica=EC_unica,
        razao_ciclo=razao_ciclo,
    )


def simular_ciclo_mza(
    df_diario,
    data_semeadura,
    lat,
    cultura='soja',
    ad_mm_cm=1.0,
    cad_fixa=None,
    col_eto='ETo_PM',
    col_qg='Qg',
    override_params=None,
    retornar_detalhes=False,
):
    """
    Simula um ciclo completo (semeadura -> colheita) do MZA-FAO a partir de uma série
    diária contínua (`df_diario` com índice DatetimeIndex contendo Tmed, Tmin, Qo, col_qg,
    Chuva, col_eto).

    Parâmetros:
    - cad_fixa: se None, usa CAD crescente com Zr (20 cm -> Zmax na fase vegetativa);
                se float (ex.: 50.0), usa CAD fixa em mm durante todo o ciclo.
    - override_params: dict opcional para sensibilidade (ex.: {'Cc': 0.45}, {'ky': (0.4,1.5,0.5,1.25)}).
    """
    p = dict(CULTURAS[cultura])
    if override_params:
        p.update(override_params)

    veg = p['ini'] + p['dev']
    limites = np.cumsum([veg, p['flor'], p['form'], p['mat']])
    ciclo = int(limites[-1])

    data_sem = pd.Timestamp(data_semeadura)
    data_col = data_sem + pd.Timedelta(days=ciclo - 1)

    dia = df_diario.loc[data_sem:data_col].copy()
    if len(dia) < ciclo:
        return None  # ciclo incompleto nas bordas da série

    dia['DAS'] = np.arange(1, ciclo + 1)
    dia['fase'] = np.searchsorted(limites, dia['DAS'].values, side='left')
    dia['kc'] = kc_fao56(dia['DAS'].values, p)
    dia['Zr'] = np.minimum(ZR0 + (p['Zmax'] - ZR0) * dia['DAS'].values / veg, p['Zmax'])
    if cad_fixa is not None:
        dia['CAD'] = float(cad_fixa)
    else:
        dia['CAD'] = ad_mm_cm * dia['Zr'] * 100.0  # Zr (m) * 100 = cm -> mm
    dia['ETc'] = dia['kc'] * dia[col_eto]

    # Agregação decendial exata conforme Aula 03 (incluindo decêndios parciais nas pontas)
    dia['dec_mes'] = np.minimum((dia.index.day - 1) // 10, 2) + 1
    chave = [dia.index.year, dia.index.month, dia['dec_mes']]
    dec = dia.groupby(chave, sort=True).agg(
        inicio=('DAS', lambda s: s.index.min()),
        ND=('DAS', 'size'),
        DAS_meio=('DAS', 'median'),
        Tmed=('Tmed', 'mean'),
        Tmin_abs=('Tmin', 'min'),
        Qg=(col_qg, 'mean'),
        Qo=('Qo', 'mean'),
        Chuva=('Chuva', 'sum'),
        ETo=(col_eto, 'sum'),
        ETc=('ETc', 'sum'),
        CAD=('CAD', 'mean'),
    ).reset_index(drop=True)
    dec['fase'] = np.searchsorted(limites, dec['DAS_meio'].values, side='left')

    # Etapa 1: PPBp -> PPf decendial
    res_ppf = calcular_ppbp_ppf_decendio(
        Qo=dec['Qo'].values,
        Qg=dec['Qg'].values,
        Tmed=dec['Tmed'].values,
        lat=lat,
        ND=dec['ND'].values,
        rota=p['rota'],
        iaf_max=p['IAF'],
        Cc=p['Cc'],
        U=p['U'],
    )
    for k in ['nN', 'cTn', 'cTc', 'PPBc', 'PPBn', 'PPBp', 'CR', 'PPf_dec']:
        dec[k] = res_ppf[k]
    PPf = float(dec['PPf_dec'].sum())

    # Etapa 2: Balanço hídrico da cultura (agrometeorologiapy)
    bh = amp.balanco_hidrico_cultura(dec[['Chuva', 'ETc', 'CAD']])
    dec['ETr'] = bh['ETR'].values
    dec['DEF'] = bh['DEF'].values
    dec['ARM'] = bh['ARM'].values

    # Etapa 3: Penalização por fase (produtório) e etapa única
    fases = (dec.groupby('fase')[['Chuva', 'ETc', 'ETr', 'DEF']].sum()
             .reindex(range(4), fill_value=0.0))
    pen = penalizar_produtividade(
        PPf=PPf,
        etc_fases=fases['ETc'].values,
        etr_fases=fases['ETr'].values,
        ky_fases=p['ky'],
        ky_ciclo=p['ky_ciclo'],
    )

    # Indicadores térmicos / risco de geada no ciclo
    tmin_ciclo = float(dia['Tmin'].min())
    dias_geada_2c = int((dia['Tmin'] <= 2.0).sum())
    dias_geada_0c = int((dia['Tmin'] <= 0.0).sum())
    dias_frio_c4 = int((dia['Tmed'] < 15.0).sum())
    geada_flor_form = int((dia.loc[dia['fase'].isin([1, 2]), 'Tmin'] <= 2.0).sum())

    out = dict(
        data_semeadura=data_sem.strftime('%Y-%m-%d'),
        data_colheita=data_col.strftime('%Y-%m-%d'),
        ano_sem=data_sem.year,
        mes_sem=data_sem.month,
        dia_sem=data_sem.day,
        PPf=round(PPf, 2),
        PA=round(pen['PA_prod'], 2),
        EC=round(pen['EC_prod'], 4),
        PA_unica=round(pen['PA_unica'], 2),
        EC_unica=round(pen['EC_unica'], 4),
        Chuva_ciclo=round(float(dec['Chuva'].sum()), 1),
        ETo_ciclo=round(float(dec['ETo'].sum()), 1),
        ETc_ciclo=round(float(dec['ETc'].sum()), 1),
        ETr_ciclo=round(float(dec['ETr'].sum()), 1),
        DEF_ciclo=round(float(dec['DEF'].sum()), 1),
        Tmed_ciclo=round(float(dia['Tmed'].mean()), 2),
        Qg_ciclo=round(float(dia[col_qg].mean()), 2),
        Tmin_abs_ciclo=round(tmin_ciclo, 2),
        dias_geada_2c=dias_geada_2c,
        dias_geada_0c=dias_geada_0c,
        geada_flor_form=geada_flor_form,
        dias_frio_c4=dias_frio_c4,
        DEF_veg=round(float(fases.loc[0, 'DEF']), 1),
        DEF_flor=round(float(fases.loc[1, 'DEF']), 1),
        DEF_form=round(float(fases.loc[2, 'DEF']), 1),
        DEF_mat=round(float(fases.loc[3, 'DEF']), 1),
        fator_veg=round(float(pen['fatores'][0]), 4),
        fator_flor=round(float(pen['fatores'][1]), 4),
        fator_form=round(float(pen['fatores'][2]), 4),
        fator_mat=round(float(pen['fatores'][3]), 4),
    )
    if retornar_detalhes:
        return out, dec, fases
    return out
