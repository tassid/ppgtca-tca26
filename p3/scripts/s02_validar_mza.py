# -*- coding: utf-8 -*-
"""
Sessão 2 — Validação unitária do motor MZA-FAO contra todos os exemplos numéricos
do roteiro oficial da Aula 03 (Seções 3.3, 4.1, 4.3 e 7.2) + teste de fumaça em Pato Branco.
"""

import os
import sys
import numpy as np
import pandas as pd
import agrometeorologiapy as amp

sys.path.insert(0, os.path.dirname(__file__))
from mza_fao import (
    ciaf_calc,
    correcao_temperatura,
    calcular_ppbp_ppf_decendio,
    penalizar_produtividade,
    saxton_rawls_ad,
    simular_ciclo_mza,
)

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
RES_DIR = os.path.join(BASE_DIR, 'resultados')
os.makedirs(RES_DIR, exist_ok=True)

checks = []


def check(nome, esperado, obtido, tol=1e-2):
    erro = abs(obtido - esperado)
    ok = erro <= tol
    checks.append(dict(teste=nome, esperado=esperado, obtido=round(float(obtido), 4),
                       erro_abs=round(float(erro), 5), tol=tol, status='OK' if ok else 'FALHA'))
    assert ok, f'FALHA em {nome}: esperado={esperado}, obtido={obtido} (tol={tol})'


def main():
    # 1) Seção 3.3 — Correções de temperatura (amostra representativa)
    ref_t = [
        (10.0, 0.540, 0.816, 0.000, 0.000),
        (15.0, 0.902, 0.961, 0.696, 0.392),
        (20.0, 1.218, 1.087, 1.236, 1.590),
        (25.0, 1.418, 1.167, 1.448, 2.121),
        (30.0, 1.435, 1.174, 1.516, 2.290),
        (35.0, 1.198, 1.079, 1.438, 2.096),
    ]
    for T, c3n, c3c, c4n, c4c in ref_t:
        tn3, tc3 = correcao_temperatura(T, 'C3')
        tn4, tc4 = correcao_temperatura(T, 'C4')
        check(f'cTn_C3_{T}C', c3n, float(tn3), tol=0.002)
        check(f'cTc_C3_{T}C', c3c, float(tc3), tol=0.002)
        check(f'cTn_C4_{T}C', c4n, float(tn4), tol=0.002)
        check(f'cTc_C4_{T}C', c4c, float(tc4), tol=0.002)

    # 2) Seção 4.1 — CIAF
    for iaf, esp in [(3.0, 0.407), (3.5, 0.442), (4.0, 0.469), (4.5, 0.487), (5.0, 0.500)]:
        check(f'CIAF_IAF_{iaf}', esp, ciaf_calc(iaf), tol=0.001)

    # 3) Seção 4.3 — Santa Helena (1º decêndio de janeiro)
    lat = -24.86
    nda = np.arange(1, 11)
    dec = amp.declinacao_solar(nda)
    hn = amp.angulo_horario_nascer(lat, dec)
    dd2 = amp.fator_correcao_distancia(nda)
    qo = float(amp.irradiancia_extraterrestre(lat, dec, hn, dd2).mean())
    n_fot = float(amp.fotoperiodo(hn).mean())
    qg = 22.5
    tmed = 26.5

    check('S4.3_SantaHelena_Qo', 42.96, qo, tol=0.02)
    check('S4.3_SantaHelena_N', 13.47, n_fot, tol=0.02)

    res_milho = calcular_ppbp_ppf_decendio(qo, qg, tmed, lat, ND=10, rota='C4', iaf_max=5.0, Cc=0.35, U=13.0)
    res_soja = calcular_ppbp_ppf_decendio(qo, qg, tmed, lat, ND=10, rota='C3', iaf_max=4.5, Cc=0.35, U=13.0)

    check('S4.3_nN', 0.501, float(res_milho['nN']), tol=0.002)
    check('S4.3_Milho_cTc', 2.210, float(res_milho['cTc']), tol=0.002)
    check('S4.3_Milho_cTn', 1.484, float(res_milho['cTn']), tol=0.002)
    check('S4.3_Milho_PPBc', 528.2, float(res_milho['PPBc']), tol=0.5)
    check('S4.3_Milho_PPBn', 189.9, float(res_milho['PPBn']), tol=0.5)
    check('S4.3_Milho_PPBp', 718.0, float(res_milho['PPBp']), tol=0.5)
    check('S4.3_Milho_PPf_dec', 722.0, float(res_milho['PPf_dec']), tol=1.0)

    check('S4.3_Soja_cTc', 1.178, float(res_soja['cTc']), tol=0.002)
    check('S4.3_Soja_cTn', 1.446, float(res_soja['cTn']), tol=0.002)
    check('S4.3_Soja_PPBc', 281.6, float(res_soja['PPBc']), tol=0.5)
    check('S4.3_Soja_PPBn', 185.0, float(res_soja['PPBn']), tol=0.5)
    check('S4.3_Soja_PPBp', 466.6, float(res_soja['PPBp']), tol=0.5)
    check('S4.3_Soja_PPf_dec', 458.0, float(res_soja['PPf_dec']), tol=1.0)

    # 4) Seção 7.2 — Milho com déficit na floração (Produtório vs Etapa única)
    pen = penalizar_produtividade(
        PPf=10000.0,
        etc_fases=[60, 110, 120, 40],
        etr_fases=[57, 77, 102, 36],
        ky_fases=[0.4, 1.5, 0.5, 0.2],
        ky_ciclo=1.25,
    )
    check('S7.2_Produtorio_EC', 0.489, pen['EC_prod'], tol=0.002)
    check('S7.2_EtapaUnica_EC', 0.780, pen['EC_unica'], tol=0.002)

    df_checks = pd.DataFrame(checks)
    df_checks.to_csv(os.path.join(RES_DIR, 'validacao_unitaria_mza_fao.csv'), index=False)
    print(f'VALIDAÇÃO UNITÁRIA MZA-FAO: {len(df_checks)}/{len(df_checks)} TESTES APROVADOS!')
    print(df_checks[df_checks['teste'].str.startswith(('S4.3', 'S7.2'))].to_string(index=False))

    # 5) PTF Saxton & Rawls (2006) para solos típicos do Sudoeste do PR
    print('\n=== PTF SAXTON & RAWLS (2006) — SOLOS DO SUDOESTE DO PR ===')
    solos = [
        ('Latossolo Vermelho muito argiloso (Sudoeste PR)', 0.12, 0.68, 3.5),
        ('Nitossolo Vermelho argiloso (Sudoeste PR)', 0.18, 0.55, 3.2),
        ('Cambissolo/Neossolo franco-argiloso (relevo ondulado)', 0.35, 0.35, 2.8),
    ]
    for nome, s, c, mo in solos:
        r = saxton_rawls_ad(s, c, mo)
        print(f'  {nome}: CC={r["CC"]:.3f}, PMP={r["PMP"]:.3f}, AD={r["AD_mm_cm"]:.2f} mm/cm')

    # 6) Smoke test completo em Pato Branco (BR-DWGD real)
    pb = pd.read_csv(os.path.join(BASE_DIR, 'dados', 'clima_diario', 'clima_pato_branco_2001_2025.csv'),
                     parse_dates=['data']).set_index('data')
    print('\n=== SMOKE TEST — PATO BRANCO (BR-DWGD REAL, AD=1,0 mm/cm) ===')
    for cult, dt in [('soja', '2023-10-01'), ('soja', '2021-10-01'), ('milho2', '2023-02-01'), ('milho2', '2021-02-01')]:
        r = simular_ciclo_mza(pb, dt, lat=-26.117, cultura=cult, ad_mm_cm=1.0)
        print(f"  {cult:6s} {dt}: PPf={r['PPf']:.0f} kg/ha | PA={r['PA']:.0f} kg/ha | EC={r['EC']:.3f} "
              f"| PA_unica={r['PA_unica']:.0f} | Chuva={r['Chuva_ciclo']:.0f} mm | DEF={r['DEF_ciclo']:.1f} mm "
              f"| Tmin_abs={r['Tmin_abs_ciclo']:.1f}°C (geadas<=2°C: {r['dias_geada_2c']})")


if __name__ == '__main__':
    main()
