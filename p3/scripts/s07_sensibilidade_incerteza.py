# -*- coding: utf-8 -*-
"""
Sessão 7 — Análise de Sensibilidade e Incerteza do MZA-FAO (Etapa 7).

Eixos avaliados (Soja: 2.640 ciclos; Milho 2ª safra: 2.250 ciclos; 10 municípios, 2001–2025):
1. Solo / AD e CAD:
   - AD = 0,8 / 1,0 (base) / 1,2 mm/cm com CAD crescente (Zr: 20->60 cm soja; 20->80 cm milho)
   - CAD fixa = 50 mm (simplificação Aula 03)
   - PTF Saxton & Rawls (2006) para solos representativos do Sudoeste do PR (LVdf, NV, CX)
2. Índice de colheita (Cc) do Milho 2ª safra:
   - Cc = 0,35 (base Aula 03) / 0,40 / 0,45 / 0,50 + calibração frente ao IBGE/PAM
3. Coeficiente ky na maturação do Milho 2ª safra:
   - ky_mat = 0,2 (FAO-33 base) vs ky_mat = 1,25 (erro/ciclo inteiro)
   - Comparação estrutural Produtório vs Etapa única (Soja e Milho 2ª safra)
4. Fonte / Método de ETo (Conexão P2 -> P3):
   - ETo_PM (Xavier/Híbrido, recomendação P2) vs ETo_POWER (PM-FAO56 sobre NASA POWER bruto)
     vs ETo_HS (Hargreaves-Samani)
5. Fonte de Qg (Conexão P1 -> P3):
   - Qg referência (Xavier/Híbrido) vs modelos P1 (CD, BC, HG) na Soja e no Milho 2ª safra
6. Ranking Unificado de Incerteza (dados para Diagrama de Tornado) + impacto na validação IBGE/PAM.
"""

import os
import sys
import time
import numpy as np
import pandas as pd
from scipy import stats

BASE_DIR = r"C:\Users\TASSI\OpenBot\Agents\agent-4018fb40-d616-4c67-9abe-3ec6d98b0329\ctx\p3"
SCRIPTS_DIR = os.path.join(BASE_DIR, "scripts")
DADOS_DIR = os.path.join(BASE_DIR, "dados")
RES_DIR = os.path.join(BASE_DIR, "resultados")
os.makedirs(RES_DIR, exist_ok=True)

sys.path.insert(0, SCRIPTS_DIR)
import agrometeorologiapy as amp
import mza_fao as mza
from s02_base_climatica import calc_astro_eto, load_power_daily
from s03_mza_soja import adicionar_qg_p1, metricas_erro, DATAS_SOJA, ANOS_SAFRAS
from s04_mza_milho_sucessao import DATAS_MILHO, ANOS_MILHO, indicadores_geada_detalhados

JANELA_SOJA_COMERCIAL = ["01/10", "11/10", "21/10", "01/11", "11/11", "21/11"]
JANELA_MILHO_ZARC = ["11/01", "21/01", "01/02", "11/02", "21/02"]

# Solos representativos do Sudoeste do PR (EMBRAPA Solos / Bhering & Santos, 2008)
SOLOS_PTF = [
    dict(codigo="PTF_LVdf", solo="Latossolo Vermelho Distroférrico (muito argiloso)",
         areia=0.12, argila=0.65, mo=3.5),
    dict(codigo="PTF_NV", solo="Nitossolo Vermelho (argiloso)",
         areia=0.15, argila=0.55, mo=3.5),
    dict(codigo="PTF_CX", solo="Cambissolo Háplico (franco-argiloso/siltoso)",
         areia=0.18, argila=0.38, mo=4.0),
]


def bh_cultura_fast(chuva, etc, cad):
    """
    Implementação NumPy exata de agrometeorologiapy.balanco_hidrico_cultura
    (Thornthwaite & Mather). Retorna (etr, def_arr).
    """
    n = len(chuva)
    p_etc = chuva - etc
    sto = np.empty(n, dtype=float)
    prev = cad[0]
    for i in range(n):
        pe = p_etc[i]
        awc = cad[i]
        if pe < 0.0:
            cur = prev * np.exp(pe / awc)
        elif pe + prev >= awc:
            cur = awc
        else:
            cur = prev + pe
        sto[i] = cur
        prev = cur
    dsto = np.empty(n, dtype=float)
    dsto[0] = 0.0
    dsto[1:] = sto[1:] - sto[:-1]
    etr = np.where(p_etc < 0.0, chuva + np.abs(dsto), etc)
    def_arr = etc - etr
    return etr, def_arr


def penalizar_fast(PPf, fases_dec, etc_dec, etr_dec, ky_fases, ky_ciclo):
    etc_f = np.bincount(fases_dec, weights=etc_dec, minlength=4)[:4]
    etr_f = np.bincount(fases_dec, weights=etr_dec, minlength=4)[:4]
    return mza.penalizar_produtividade(PPf, etc_f, etr_f, ky_fases, ky_ciclo)


def metricas_ibge(obs, pred):
    obs = np.asarray(obs, dtype=float)
    pred = np.asarray(pred, dtype=float)
    mask = np.isfinite(obs) & np.isfinite(pred)
    obs, pred = obs[mask], pred[mask]
    n = len(obs)
    if n < 3:
        return dict(n=n, r=np.nan, p_r=np.nan, r2=np.nan, mae=np.nan,
                    rmse=np.nan, rrmse_pct=np.nan, mbe=np.nan, d_willmott=np.nan, c_camargo=np.nan)
    r, p_r = stats.pearsonr(obs, pred)
    err = pred - obs
    mae = float(np.mean(np.abs(err)))
    rmse = float(np.sqrt(np.mean(err ** 2)))
    mbe = float(np.mean(err))
    mean_obs = float(np.mean(obs))
    rrmse = 100.0 * rmse / mean_obs if mean_obs != 0 else np.nan
    denom = float(np.sum((np.abs(pred - mean_obs) + np.abs(obs - mean_obs)) ** 2))
    d = float(1.0 - np.sum(err ** 2) / denom) if denom > 0 else np.nan
    c = float(r * d) if np.isfinite(d) else np.nan
    return dict(
        n=int(n), r=round(float(r), 4), p_r=round(float(p_r), 6),
        r2=round(float(r ** 2), 4), mae=round(mae, 1), rmse=round(rmse, 1),
        rrmse_pct=round(rrmse, 2), mbe=round(mbe, 1),
        d_willmott=round(d, 4), c_camargo=round(c, 4),
    )


def avaliar_cenario_ibge(df_sim_cen, ibge_reg, cultura_tag, col_pa="PA"):
    if cultura_tag == "Soja":
        jan = JANELA_SOJA_COMERCIAL
        d = df_sim_cen[df_sim_cen["data_sem_mmdd"].isin(jan)].copy()
        d["ano_ibge"] = d["ano_sem"] + 1
    else:
        jan = JANELA_MILHO_ZARC
        d = df_sim_cen[(df_sim_cen["data_sem_mmdd"].isin(jan)) & (df_sim_cen["chave"] != "palmas")].copy()
        d["ano_ibge"] = d["ano_sem"]

    reg_sim = d.groupby("ano_ibge", as_index=False).agg(
        PPf_sim=("PPf", "mean"),
        PA_sim=(col_pa, "mean"),
    )
    m = pd.merge(ibge_reg, reg_sim, on="ano_ibge", how="inner")

    m_ipo = metricas_ibge(m["I_PO"], m["PA_sim"] / m["PA_sim"].mean())
    m_po25 = metricas_ibge(m["PO_2025"], m["PA_sim"])
    m_hist = metricas_ibge(m["PO_media"], m["PA_sim"])

    ea_hist = float((m["PO_media"] / m["PA_sim"]).mean())
    ea_1625 = float((m.loc[m["ano_ibge"] >= 2016, "PO_media"] / m.loc[m["ano_ibge"] >= 2016, "PA_sim"]).mean())
    ea_2025 = float((m["PO_2025"] / m["PA_sim"]).mean())

    return dict(
        r_IPO=m_ipo["r"],
        p_IPO=m_ipo["p_r"],
        RMSE_PO2025=m_po25["rmse"],
        RRMSE_PO2025_pct=m_po25["rrmse_pct"],
        MBE_PO2025=m_po25["mbe"],
        d_PO2025=m_po25["d_willmott"],
        c_PO2025=m_po25["c_camargo"],
        RMSE_hist=m_hist["rmse"],
        MBE_hist=m_hist["mbe"],
        EA_hist=round(ea_hist, 4),
        EA_2016_2025=round(ea_1625, 4),
        EA_2025=round(ea_2025, 4),
    )


def gerar_tabela_ptf():
    rows = []
    for s in SOLOS_PTF:
        res = mza.saxton_rawls_ad(s["areia"], s["argila"], s["mo"])
        silte = round(1.0 - s["areia"] - s["argila"], 2)
        rows.append(dict(
            tipo="Representativo_Sudoeste",
            codigo=s["codigo"],
            descricao=s["solo"],
            areia_pct=round(s["areia"] * 100, 1),
            silte_pct=round(silte * 100, 1),
            argila_pct=round(s["argila"] * 100, 1),
            MO_pct=s["mo"],
            CC_m3m3=res["CC"],
            PMP_m3m3=res["PMP"],
            AD_mm_cm=res["AD_mm_cm"],
            CAD_soja_60cm_mm=round(res["AD_mm_cm"] * 60.0, 1),
            CAD_milho_80cm_mm=round(res["AD_mm_cm"] * 80.0, 1),
        ))
    grade = [
        ("Franco-arenoso (25% argila, 55% areia, 2,5% MO)", 0.55, 0.25, 2.5),
        ("Franco-argiloso (35% argila, 25% areia, 3,0% MO)", 0.25, 0.35, 3.0),
        ("Argiloso (50% argila, 15% areia, 3,0% MO)", 0.15, 0.50, 3.0),
        ("Muito argiloso (70% argila, 10% areia, 3,0% MO)", 0.10, 0.70, 3.0),
        ("Muito argiloso + PD (65% argila, 12% areia, 4,5% MO)", 0.12, 0.65, 4.5),
        ("Siltoso/Cambissolo (30% argila, 15% areia, 4,0% MO)", 0.15, 0.30, 4.0),
    ]
    for desc, s_fr, c_fr, mo in grade:
        res = mza.saxton_rawls_ad(s_fr, c_fr, mo)
        rows.append(dict(
            tipo="Grade_Textural",
            codigo="PTF_ref",
            descricao=desc,
            areia_pct=round(s_fr * 100, 1),
            silte_pct=round((1.0 - s_fr - c_fr) * 100, 1),
            argila_pct=round(c_fr * 100, 1),
            MO_pct=mo,
            CC_m3m3=res["CC"],
            PMP_m3m3=res["PMP"],
            AD_mm_cm=res["AD_mm_cm"],
            CAD_soja_60cm_mm=round(res["AD_mm_cm"] * 60.0, 1),
            CAD_milho_80cm_mm=round(res["AD_mm_cm"] * 80.0, 1),
        ))
    return pd.DataFrame(rows)


def preparar_arrays_municipio(df):
    """Pré-extrai vetores NumPy e índice de decêndios por data para slicing ultrarrápido."""
    idx = df.index
    dec_key = idx.year.values * 1000 + idx.month.values * 10 + (np.minimum((idx.day.values - 1) // 10, 2) + 1)
    date_to_pos = {d: i for i, d in enumerate(idx)}
    return dict(
        date_to_pos=date_to_pos,
        dec_key=dec_key,
        Tmed=df["Tmed"].to_numpy(dtype=float),
        Tmin=df["Tmin"].to_numpy(dtype=float),
        Qo=df["Qo"].to_numpy(dtype=float),
        Qg=df["Qg"].to_numpy(dtype=float),
        Qg_CD=df["Qg_P1_CD"].to_numpy(dtype=float),
        Qg_BC=df["Qg_P1_BC"].to_numpy(dtype=float),
        Qg_HG=df["Qg_P1_HG"].to_numpy(dtype=float),
        Chuva=df["Chuva"].to_numpy(dtype=float),
        ETo_PM=df["ETo_PM"].to_numpy(dtype=float),
        ETo_POWER=df["ETo_POWER"].to_numpy(dtype=float),
        ETo_HS=df["ETo_HS"].to_numpy(dtype=float),
    )


def agregar_decendios_fast(arr, pos_ini, ciclo, kc_vec, zr_cm_vec, limites):
    """Agrega um ciclo de `ciclo` dias em decêndios usando NumPy puro (idêntico ao groupby pandas)."""
    sl = slice(pos_ini, pos_ini + ciclo)
    dk = arr["dec_key"][sl]
    # Fronteiras de cada decêndio (dk é monotonicamente crescente)
    _, start_idx, counts = np.unique(dk, return_index=True, return_counts=True)
    # Garantir ordem cronológica
    order = np.argsort(start_idx)
    start_idx = start_idx[order]
    counts = counts[order]
    n_dec = len(start_idx)

    das = np.arange(1, ciclo + 1, dtype=float)
    tmed = arr["Tmed"][sl]
    qo = arr["Qo"][sl]
    qg = arr["Qg"][sl]
    qg_cd = arr["Qg_CD"][sl]
    qg_bc = arr["Qg_BC"][sl]
    qg_hg = arr["Qg_HG"][sl]
    chuva = arr["Chuva"][sl]
    eto_pm = arr["ETo_PM"][sl]
    eto_pow = arr["ETo_POWER"][sl]
    eto_hs = arr["ETo_HS"][sl]

    etc_pm = kc_vec * eto_pm
    etc_pow = kc_vec * eto_pow
    etc_hs = kc_vec * eto_hs

    # Soma rápida por segmento usando add.reduceat
    nd = counts.astype(float)
    tmed_d = np.add.reduceat(tmed, start_idx) / nd
    qo_d = np.add.reduceat(qo, start_idx) / nd
    qg_d = np.add.reduceat(qg, start_idx) / nd
    qg_cd_d = np.add.reduceat(qg_cd, start_idx) / nd
    qg_bc_d = np.add.reduceat(qg_bc, start_idx) / nd
    qg_hg_d = np.add.reduceat(qg_hg, start_idx) / nd
    chuva_d = np.add.reduceat(chuva, start_idx)
    eto_pm_d = np.add.reduceat(eto_pm, start_idx)
    eto_pow_d = np.add.reduceat(eto_pow, start_idx)
    eto_hs_d = np.add.reduceat(eto_hs, start_idx)
    etc_pm_d = np.add.reduceat(etc_pm, start_idx)
    etc_pow_d = np.add.reduceat(etc_pow, start_idx)
    etc_hs_d = np.add.reduceat(etc_hs, start_idx)
    zr_cm_d = np.add.reduceat(zr_cm_vec, start_idx) / nd

    # Mediana de DAS em cada decêndio contínuo = média do primeiro e último DAS do segmento
    das_meio = 0.5 * (das[start_idx] + das[start_idx + counts - 1])
    fases_d = np.searchsorted(limites, das_meio, side="left")

    return dict(
        ND=nd, fases=fases_d, Tmed=tmed_d, Qo=qo_d,
        Qg=qg_d, Qg_CD=qg_cd_d, Qg_BC=qg_bc_d, Qg_HG=qg_hg_d,
        Chuva=chuva_d,
        ETo_PM=eto_pm_d, ETo_POWER=eto_pow_d, ETo_HS=eto_hs_d,
        ETc_PM=etc_pm_d, ETc_POWER=etc_pow_d, ETc_HS=etc_hs_d,
        zr_cm=zr_cm_d,
        Qg_ciclo=float(qg.mean()),
        Qg_CD_ciclo=float(qg_cd.mean()),
        Qg_BC_ciclo=float(qg_bc.mean()),
        Qg_HG_ciclo=float(qg_hg.mean()),
    )


def simular_lote_sensibilidade(df_muns, dados_clima):
    ptf_ads = {s["codigo"]: mza.saxton_rawls_ad(s["areia"], s["argila"], s["mo"])["AD_mm_cm"]
               for s in SOLOS_PTF}
    print("PTF Saxton & Rawls (2006) — AD (mm/cm):", ptf_ads, flush=True)

    cenarios_ad = [
        ("AD_0.8", 0.8, None),
        ("AD_1.0_base", 1.0, None),
        ("AD_1.2", 1.2, None),
        ("CAD_fixa_50", None, 50.0),
        ("PTF_LVdf", ptf_ads["PTF_LVdf"], None),
        ("PTF_NV", ptf_ads["PTF_NV"], None),
        ("PTF_CX", ptf_ads["PTF_CX"], None),
    ]

    # Pré-calcular vetores de kc e Zr para soja e milho2
    cfg = {}
    for cult in ["soja", "milho2"]:
        p = mza.CULTURAS[cult]
        veg = p["ini"] + p["dev"]
        limites = np.cumsum([veg, p["flor"], p["form"], p["mat"]])
        ciclo = int(limites[-1])
        das = np.arange(1, ciclo + 1)
        kc_vec = mza.kc_fao56(das, p)
        zr_cm_vec = np.minimum(mza.ZR0 + (p["Zmax"] - mza.ZR0) * das / veg, p["Zmax"]) * 100.0
        cfg[cult] = dict(p=p, limites=limites, ciclo=ciclo, kc=kc_vec, zr_cm=zr_cm_vec)

    # Teste formal de identidade entre bh_cultura_fast + agregar_decendios_fast e simular_ciclo_mza
    ch0 = df_muns.iloc[0]["chave"]
    lat0 = float(df_muns.iloc[0]["lat"])
    df0 = dados_clima[ch0]
    arr0 = preparar_arrays_municipio(df0)
    ref_out = mza.simular_ciclo_mza(df0, "2010-11-01", lat0, cultura="soja", ad_mm_cm=1.0)
    p0 = arr0["date_to_pos"][pd.Timestamp("2010-11-01")]
    c_s = cfg["soja"]
    dec0 = agregar_decendios_fast(arr0, p0, c_s["ciclo"], c_s["kc"], c_s["zr_cm"], c_s["limites"])
    ppf0 = float(mza.calcular_ppbp_ppf_decendio(
        dec0["Qo"], dec0["Qg"], dec0["Tmed"], lat0, dec0["ND"],
        c_s["p"]["rota"], c_s["p"]["IAF"], c_s["p"]["Cc"], c_s["p"]["U"]
    )["PPf_dec"].sum())
    etr0, def0 = bh_cultura_fast(dec0["Chuva"], dec0["ETc_PM"], dec0["zr_cm"])
    pen0 = penalizar_fast(ppf0, dec0["fases"], dec0["ETc_PM"], etr0, c_s["p"]["ky"], c_s["p"]["ky_ciclo"])
    assert abs(round(ppf0, 2) - ref_out["PPf"]) < 1e-6, f"PPf mismatch: {ppf0} vs {ref_out['PPf']}"
    assert abs(round(pen0["PA_prod"], 2) - ref_out["PA"]) < 1e-6, f"PA mismatch: {pen0['PA_prod']} vs {ref_out['PA']}"
    print("  [OK] Verificação de identidade numérica fast vs mza_fao.simular_ciclo_mza (erro < 1e-6).", flush=True)

    reg_ad_soja, reg_ad_milho = [], []
    reg_eto_soja, reg_eto_milho = [], []
    reg_ky_milho, reg_qg_milho = [], []

    for _, row in df_muns.iterrows():
        chave = row["chave"]
        mun = row["municipio"]
        lat = float(row["lat"])
        alt = float(row["alt_m"])
        df = dados_clima[chave]
        arr = preparar_arrays_municipio(df)
        n_total = len(df)

        # ==========================
        # A) SOJA (24 safras x 11 datas)
        # ==========================
        cs = cfg["soja"]
        ps = cs["p"]
        for ano in ANOS_SAFRAS:
            safra = f"{ano}/{str(ano + 1)[-2:]}"
            for mes, dia in DATAS_SOJA:
                dt = pd.Timestamp(ano, mes, dia)
                pos = arr["date_to_pos"].get(dt)
                if pos is None or pos + cs["ciclo"] > n_total:
                    continue
                mmdd = f"{dia:02d}/{mes:02d}"
                dec = agregar_decendios_fast(arr, pos, cs["ciclo"], cs["kc"], cs["zr_cm"], cs["limites"])
                ppf = float(mza.calcular_ppbp_ppf_decendio(
                    dec["Qo"], dec["Qg"], dec["Tmed"], lat, dec["ND"],
                    ps["rota"], ps["IAF"], ps["Cc"], ps["U"]
                )["PPf_dec"].sum())

                # 1) AD / CAD / PTF
                for nome_cen, ad_val, cad_fix in cenarios_ad:
                    cad_vec = np.full_like(dec["zr_cm"], float(cad_fix)) if cad_fix is not None else (ad_val * dec["zr_cm"])
                    etr, def_a = bh_cultura_fast(dec["Chuva"], dec["ETc_PM"], cad_vec)
                    pen = penalizar_fast(ppf, dec["fases"], dec["ETc_PM"], etr, ps["ky"], ps["ky_ciclo"])
                    reg_ad_soja.append(dict(
                        cultura="Soja", chave=chave, municipio=mun, alt_m=alt,
                        safra=safra, ano_sem=ano, data_sem_mmdd=mmdd,
                        cenario=nome_cen,
                        ad_mm_cm=ad_val if ad_val is not None else np.nan,
                        cad_fixa_mm=cad_fix if cad_fix is not None else np.nan,
                        PPf=round(ppf, 2), PA=round(pen["PA_prod"], 2),
                        PA_unica=round(pen["PA_unica"], 2), EC=round(pen["EC_prod"], 4),
                        DEF_ciclo=round(float(def_a.sum()), 1),
                    ))

                # 2) ETo (ETo_PM, ETo_POWER, ETo_HS)
                for fonte, col_eto_d, col_etc_d in [
                    ("ETo_PM", "ETo_PM", "ETc_PM"),
                    ("ETo_POWER", "ETo_POWER", "ETc_POWER"),
                    ("ETo_HS", "ETo_HS", "ETc_HS"),
                ]:
                    etr, def_a = bh_cultura_fast(dec["Chuva"], dec[col_etc_d], dec["zr_cm"])
                    pen = penalizar_fast(ppf, dec["fases"], dec[col_etc_d], etr, ps["ky"], ps["ky_ciclo"])
                    reg_eto_soja.append(dict(
                        cultura="Soja", chave=chave, municipio=mun, alt_m=alt,
                        safra=safra, ano_sem=ano, data_sem_mmdd=mmdd,
                        fonte_eto=fonte,
                        PPf=round(ppf, 2), PA=round(pen["PA_prod"], 2), EC=round(pen["EC_prod"], 4),
                        ETo_ciclo=round(float(dec[col_eto_d].sum()), 1),
                        ETc_ciclo=round(float(dec[col_etc_d].sum()), 1),
                        DEF_ciclo=round(float(def_a.sum()), 1),
                    ))

        # ==========================
        # B) MILHO 2ª SAFRA (25 safras x 9 datas)
        # ==========================
        cm = cfg["milho2"]
        pm = cm["p"]
        for ano in ANOS_MILHO:
            for mes, dia in DATAS_MILHO:
                dt = pd.Timestamp(ano, mes, dia)
                pos = arr["date_to_pos"].get(dt)
                if pos is None or pos + cm["ciclo"] > n_total:
                    continue
                mmdd = f"{dia:02d}/{mes:02d}"
                dec = agregar_decendios_fast(arr, pos, cm["ciclo"], cm["kc"], cm["zr_cm"], cm["limites"])
                ppf = float(mza.calcular_ppbp_ppf_decendio(
                    dec["Qo"], dec["Qg"], dec["Tmed"], lat, dec["ND"],
                    pm["rota"], pm["IAF"], pm["Cc"], pm["U"]
                )["PPf_dec"].sum())

                geada = indicadores_geada_detalhados(df, dt, pm)
                f_geada = geada["fator_geada"]

                # 1) AD / CAD / PTF
                etr_base = None
                def_base = None
                pen_base = None
                for nome_cen, ad_val, cad_fix in cenarios_ad:
                    cad_vec = np.full_like(dec["zr_cm"], float(cad_fix)) if cad_fix is not None else (ad_val * dec["zr_cm"])
                    etr, def_a = bh_cultura_fast(dec["Chuva"], dec["ETc_PM"], cad_vec)
                    pen = penalizar_fast(ppf, dec["fases"], dec["ETc_PM"], etr, pm["ky"], pm["ky_ciclo"])
                    if nome_cen == "AD_1.0_base":
                        etr_base, def_base, pen_base = etr, def_a, pen
                    pa_c = round(pen["PA_prod"], 2)
                    reg_ad_milho.append(dict(
                        cultura="Milho_2a", chave=chave, municipio=mun, alt_m=alt,
                        safra=str(ano), ano_sem=ano, data_sem_mmdd=mmdd,
                        cenario=nome_cen,
                        ad_mm_cm=ad_val if ad_val is not None else np.nan,
                        cad_fixa_mm=cad_fix if cad_fix is not None else np.nan,
                        PPf=round(ppf, 2), PA=pa_c,
                        PA_ajust_geada=round(pa_c * f_geada, 2),
                        PA_unica=round(pen["PA_unica"], 2), EC=round(pen["EC_prod"], 4),
                        DEF_ciclo=round(float(def_a.sum()), 1),
                        fator_geada=f_geada,
                    ))

                # 2) ky maturação (0,2 vs 1,25)
                pen_ky125 = penalizar_fast(ppf, dec["fases"], dec["ETc_PM"], etr_base,
                                           (0.4, 1.5, 0.5, 1.25), pm["ky_ciclo"])
                pa02 = round(pen_base["PA_prod"], 2)
                pa125 = round(pen_ky125["PA_prod"], 2)
                mask_mat = dec["fases"] == 3
                reg_ky_milho.append(dict(
                    chave=chave, municipio=mun, alt_m=alt,
                    ano_sem=ano, data_sem_mmdd=mmdd,
                    PPf=round(ppf, 2),
                    PA_ky02=pa02, PA_ky125=pa125,
                    PA_geada_ky02=round(pa02 * f_geada, 2),
                    PA_geada_ky125=round(pa125 * f_geada, 2),
                    EC_ky02=round(pen_base["EC_prod"], 4),
                    EC_ky125=round(pen_ky125["EC_prod"], 4),
                    DEF_mat=round(float(def_base[mask_mat].sum()), 1),
                    ETc_mat=round(float(dec["ETc_PM"][mask_mat].sum()), 1),
                    ETr_mat=round(float(etr_base[mask_mat].sum()), 1),
                    diff_PA=round(pa125 - pa02, 2),
                    diff_PA_pct=round(100.0 * (pa125 - pa02) / pa02, 2) if pa02 > 0 else 0.0,
                    fator_geada=f_geada,
                ))

                # 3) ETo (ETo_PM, ETo_POWER, ETo_HS)
                for fonte, col_eto_d, col_etc_d in [
                    ("ETo_PM", "ETo_PM", "ETc_PM"),
                    ("ETo_POWER", "ETo_POWER", "ETc_POWER"),
                    ("ETo_HS", "ETo_HS", "ETc_HS"),
                ]:
                    if fonte == "ETo_PM":
                        pen_e, def_e = pen_base, def_base
                    else:
                        etr_e, def_e = bh_cultura_fast(dec["Chuva"], dec[col_etc_d], dec["zr_cm"])
                        pen_e = penalizar_fast(ppf, dec["fases"], dec[col_etc_d], etr_e, pm["ky"], pm["ky_ciclo"])
                    pa_e = round(pen_e["PA_prod"], 2)
                    reg_eto_milho.append(dict(
                        cultura="Milho_2a", chave=chave, municipio=mun, alt_m=alt,
                        safra=str(ano), ano_sem=ano, data_sem_mmdd=mmdd,
                        fonte_eto=fonte,
                        PPf=round(ppf, 2), PA=pa_e,
                        PA_ajust_geada=round(pa_e * f_geada, 2),
                        EC=round(pen_e["EC_prod"], 4),
                        ETo_ciclo=round(float(dec[col_eto_d].sum()), 1),
                        ETc_ciclo=round(float(dec[col_etc_d].sum()), 1),
                        DEF_ciclo=round(float(def_e.sum()), 1),
                        fator_geada=f_geada,
                    ))

                # 4) Propagação Qg da P1 no Milho 2ª safra (BH é invariante a Qg -> PA_p1 = PPf_p1 * EC_base)
                ec_b = pen_base["EC_prod"]
                for mod, key_q, key_qc in [
                    ("CD", "Qg_CD", "Qg_CD_ciclo"),
                    ("BC", "Qg_BC", "Qg_BC_ciclo"),
                    ("HG", "Qg_HG", "Qg_HG_ciclo"),
                ]:
                    ppf_q = float(mza.calcular_ppbp_ppf_decendio(
                        dec["Qo"], dec[key_q], dec["Tmed"], lat, dec["ND"],
                        pm["rota"], pm["IAF"], pm["Cc"], pm["U"]
                    )["PPf_dec"].sum())
                    pa_q = round(ppf_q * ec_b, 2)
                    reg_qg_milho.append(dict(
                        chave=chave, municipio=mun, alt_m=alt,
                        ano_sem=ano, data_sem_mmdd=mmdd, modelo_qg=mod,
                        PPf_ref=round(ppf, 2), PPf_p1=round(ppf_q, 2),
                        PA_ref=pa02, PA_p1=pa_q,
                        PA_geada_ref=round(pa02 * f_geada, 2),
                        PA_geada_p1=round(pa_q * f_geada, 2),
                        Qg_ref=round(dec["Qg_ciclo"], 2), Qg_p1=round(dec[key_qc], 2),
                    ))

        print(f"  Concluído: {mun}", flush=True)

    return (
        pd.DataFrame(reg_ad_soja),
        pd.DataFrame(reg_ad_milho),
        pd.DataFrame(reg_eto_soja),
        pd.DataFrame(reg_eto_milho),
        pd.DataFrame(reg_ky_milho),
        pd.DataFrame(reg_qg_milho),
    )


def main():
    t0 = time.time()
    muns = pd.read_csv(os.path.join(DADOS_DIR, "municipios_sudoeste.csv"))

    print("1. Carregando clima diário e calculando ETo_POWER + Qg_P1 para os 10 municípios...", flush=True)
    dados_clima = {}
    resumo_eto_diario = []
    for _, row in muns.iterrows():
        chave = row["chave"]
        mun = row["municipio"]
        lat = float(row["lat"])
        alt = float(row["alt_m"])

        arq = os.path.join(DADOS_DIR, "clima_diario", f"clima_{chave}_2001_2025.csv")
        df = pd.read_csv(arq, parse_dates=["data"]).set_index("data").sort_index()
        df = adicionar_qg_p1(df)

        df_pow = load_power_daily(chave)
        df_pow = calc_astro_eto(df_pow, lat, alt)
        df["ETo_POWER"] = df_pow["ETo_PM"].reindex(df.index)
        dados_clima[chave] = df

        for fonte in ["ETo_POWER", "ETo_HS"]:
            m_e = metricas_erro(df["ETo_PM"].values, df[fonte].values)
            m_e.update(
                chave=chave, municipio=mun, alt_m=alt, fonte_eto=fonte,
                ETo_PM_anual_mm=round(float(df["ETo_PM"].mean() * 365.25), 1),
                ETo_fonte_anual_mm=round(float(df[fonte].mean() * 365.25), 1),
            )
            resumo_eto_diario.append(m_e)

    df_eto_dia = pd.DataFrame(resumo_eto_diario)
    df_eto_dia.to_csv(os.path.join(RES_DIR, "sensibilidade_eto_diario_metricas.csv"),
                      index=False, encoding="utf-8-sig")

    df_ptf = gerar_tabela_ptf()
    df_ptf.to_csv(os.path.join(RES_DIR, "sensibilidade_ptf_saxton_rawls.csv"),
                  index=False, encoding="utf-8-sig")

    ibge_reg_all = pd.read_csv(os.path.join(RES_DIR, "validacao_ibge_series_regionais.csv"))
    ibge_reg_soja = ibge_reg_all[ibge_reg_all["cultura"] == "Soja"].copy()
    ibge_reg_milho = ibge_reg_all[ibge_reg_all["cultura"] == "Milho_2a"].copy()

    print("2. Executando simulações de sensibilidade (AD/CAD/PTF, ETo, ky, Qg P1)...", flush=True)
    (df_ad_soja, df_ad_milho, df_eto_soja,
     df_eto_milho, df_ky_milho, df_qg_milho) = simular_lote_sensibilidade(muns, dados_clima)

    df_ky_milho.to_csv(os.path.join(RES_DIR, "sensibilidade_ky_maturacao_milho_ciclos.csv"),
                       index=False, encoding="utf-8-sig")
    df_qg_milho.to_csv(os.path.join(RES_DIR, "milho2_propagacao_qg_p1.csv"),
                       index=False, encoding="utf-8-sig")

    print("3. Consolidando tabelas de sensibilidade...", flush=True)
    rows_ad_reg, rows_ad_mun = [], []
    for cult_tag, df_ad, ibge_reg, col_pa_ibge in [
        ("Soja", df_ad_soja, ibge_reg_soja, "PA"),
        ("Milho_2a", df_ad_milho, ibge_reg_milho, "PA_ajust_geada"),
    ]:
        base = df_ad[df_ad["cenario"] == "AD_1.0_base"].set_index(["chave", "ano_sem", "data_sem_mmdd"])
        for cen, g in df_ad.groupby("cenario", sort=False):
            g_idx = g.set_index(["chave", "ano_sem", "data_sem_mmdd"])
            m_err = metricas_erro(base["PA"].values, g_idx.loc[base.index, "PA"].values)
            pa_base_med = float(base["PA"].mean())
            pa_cen_med = float(g["PA"].mean())
            m_ib = avaliar_cenario_ibge(g, ibge_reg, cult_tag, col_pa=col_pa_ibge)

            row_r = dict(
                cultura=cult_tag, cenario=cen,
                ad_mm_cm=g["ad_mm_cm"].iloc[0],
                cad_fixa_mm=g["cad_fixa_mm"].iloc[0],
                n_ciclos=len(g),
                PPf_media=round(float(g["PPf"].mean()), 1),
                PA_media=round(pa_cen_med, 1),
                PA_ajust_geada_media=round(float(g["PA_ajust_geada"].mean()), 1) if "PA_ajust_geada" in g.columns else np.nan,
                delta_PA_kgha=round(pa_cen_med - pa_base_med, 1),
                delta_PA_pct=round(100.0 * (pa_cen_med - pa_base_med) / pa_base_med, 2),
                EC_media=round(float(g["EC"].mean()), 4),
                DEF_medio_mm=round(float(g["DEF_ciclo"].mean()), 1),
                prob_seca_severa_pct=round(100.0 * float((g["EC"] <= 0.50).mean()), 2),
                RMSE_vs_base=m_err["RMSE"],
                RRMSE_vs_base_pct=m_err["RRMSE_pct"],
            )
            row_r.update(m_ib)
            rows_ad_reg.append(row_r)

            for (ch, mun, alt), gm in g.groupby(["chave", "municipio", "alt_m"], sort=False):
                bm = base.loc[ch]
                pa_m_base = float(bm["PA"].mean())
                pa_m_cen = float(gm["PA"].mean())
                col_ot = "PA_ajust_geada" if "PA_ajust_geada" in gm.columns else "PA"
                data_ot = gm.groupby("data_sem_mmdd")[col_ot].mean().idxmax()
                rows_ad_mun.append(dict(
                    cultura=cult_tag, cenario=cen, chave=ch, municipio=mun, alt_m=alt,
                    PA_media=round(pa_m_cen, 1),
                    delta_PA_kgha=round(pa_m_cen - pa_m_base, 1),
                    delta_PA_pct=round(100.0 * (pa_m_cen - pa_m_base) / pa_m_base, 2),
                    EC_media=round(float(gm["EC"].mean()), 4),
                    DEF_medio_mm=round(float(gm["DEF_ciclo"].mean()), 1),
                    prob_seca_severa_pct=round(100.0 * float((gm["EC"] <= 0.50).mean()), 2),
                    data_otima=data_ot,
                ))

    df_ad_reg = pd.DataFrame(rows_ad_reg)
    df_ad_mun = pd.DataFrame(rows_ad_mun)
    df_ad_reg.to_csv(os.path.join(RES_DIR, "sensibilidade_ad_cad_regional.csv"), index=False, encoding="utf-8-sig")
    df_ad_mun.to_csv(os.path.join(RES_DIR, "sensibilidade_ad_cad_municipios.csv"), index=False, encoding="utf-8-sig")

    # Sensibilidade Cc Milho 2ª safra
    base_m = df_ad_milho[df_ad_milho["cenario"] == "AD_1.0_base"].copy()
    cc_base = 0.35
    rows_cc = []
    for cc in [0.35, 0.40, 0.45, 0.50, 0.55]:
        fator = cc / cc_base
        g = base_m.copy()
        g["PPf"] = g["PPf"] * fator
        g["PA"] = g["PA"] * fator
        g["PA_ajust_geada"] = g["PA_ajust_geada"] * fator
        m_ib = avaliar_cenario_ibge(g, ibge_reg_milho, "Milho_2a", col_pa="PA_ajust_geada")
        pa_base_med = float(base_m["PA"].mean())
        pa_cc_med = float(g["PA"].mean())
        rows_cc.append(dict(
            Cc=cc,
            papel="Base_Aula03" if cc == 0.35 else ("Sensibilidade" if cc <= 0.50 else "Ref_hibrido_alto"),
            PPf_media=round(float(g["PPf"].mean()), 1),
            PA_media=round(pa_cc_med, 1),
            PA_ajust_geada_media=round(float(g["PA_ajust_geada"].mean()), 1),
            delta_PA_kgha=round(pa_cc_med - pa_base_med, 1),
            delta_PA_pct=round(100.0 * (pa_cc_med - pa_base_med) / pa_base_med, 2),
            **m_ib,
        ))
    df_cc = pd.DataFrame(rows_cc)
    df_cc.to_csv(os.path.join(RES_DIR, "sensibilidade_cc_milho2.csv"), index=False, encoding="utf-8-sig")

    # Sensibilidade ky maturação Milho 2ª safra
    df_ky_milho["regime"] = pd.cut(
        df_ky_milho["EC_ky02"], bins=[-0.01, 0.50, 0.80, 1.01],
        labels=["Seca_severa_EC<=0.50", "Deficit_moderado_0.50-0.80", "Favoravel_EC>0.80"]
    )
    rows_ky_res = []
    m_ky_err = metricas_erro(df_ky_milho["PA_ky02"].values, df_ky_milho["PA_ky125"].values)
    m_ib_ky02 = avaliar_cenario_ibge(
        df_ky_milho.rename(columns={"PA_geada_ky02": "PA_ajust_geada"}),
        ibge_reg_milho, "Milho_2a", col_pa="PA_ajust_geada"
    )
    m_ib_ky125 = avaliar_cenario_ibge(
        df_ky_milho.rename(columns={"PA_geada_ky125": "PA_ajust_geada"}),
        ibge_reg_milho, "Milho_2a", col_pa="PA_ajust_geada"
    )
    rows_ky_res.append(dict(
        recorte="Regional_todos_ciclos", grupo="Todos (n=2.250)", n=len(df_ky_milho),
        PA_ky02=round(float(df_ky_milho["PA_ky02"].mean()), 1),
        PA_ky125=round(float(df_ky_milho["PA_ky125"].mean()), 1),
        diff_PA_kgha=round(float(df_ky_milho["diff_PA"].mean()), 1),
        diff_PA_pct=round(100.0 * float(df_ky_milho["diff_PA"].mean()) / float(df_ky_milho["PA_ky02"].mean()), 2),
        p05_diff_kgha=round(float(df_ky_milho["diff_PA"].quantile(0.05)), 1),
        max_perda_kgha=round(float(df_ky_milho["diff_PA"].min()), 1),
        DEF_mat_mm=round(float(df_ky_milho["DEF_mat"].mean()), 1),
        RMSE_vs_ky02=m_ky_err["RMSE"],
        RRMSE_vs_ky02_pct=m_ky_err["RRMSE_pct"],
        r_IPO_ky02=m_ib_ky02["r_IPO"], r_IPO_ky125=m_ib_ky125["r_IPO"],
    ))
    for rec_nome, col_grp in [("Regime_hidrico", "regime"), ("Data_semeadura", "data_sem_mmdd"), ("Municipio", "municipio")]:
        for grp, g in df_ky_milho.groupby(col_grp, observed=False, sort=False):
            me = metricas_erro(g["PA_ky02"].values, g["PA_ky125"].values)
            rows_ky_res.append(dict(
                recorte=rec_nome, grupo=str(grp), n=len(g),
                PA_ky02=round(float(g["PA_ky02"].mean()), 1),
                PA_ky125=round(float(g["PA_ky125"].mean()), 1),
                diff_PA_kgha=round(float(g["diff_PA"].mean()), 1),
                diff_PA_pct=round(100.0 * float(g["diff_PA"].mean()) / float(g["PA_ky02"].mean()), 2),
                p05_diff_kgha=round(float(g["diff_PA"].quantile(0.05)), 1),
                max_perda_kgha=round(float(g["diff_PA"].min()), 1),
                DEF_mat_mm=round(float(g["DEF_mat"].mean()), 1),
                RMSE_vs_ky02=me["RMSE"], RRMSE_vs_ky02_pct=me["RRMSE_pct"],
                r_IPO_ky02=np.nan, r_IPO_ky125=np.nan,
            ))
    df_ky_res = pd.DataFrame(rows_ky_res)
    df_ky_res.to_csv(os.path.join(RES_DIR, "sensibilidade_ky_maturacao_milho_resumo.csv"), index=False, encoding="utf-8-sig")

    # Sensibilidade ETo
    rows_eto_reg, rows_eto_mun = [], []
    for cult_tag, df_e, ibge_reg, col_pa_ibge in [
        ("Soja", df_eto_soja, ibge_reg_soja, "PA"),
        ("Milho_2a", df_eto_milho, ibge_reg_milho, "PA_ajust_geada"),
    ]:
        base = df_e[df_e["fonte_eto"] == "ETo_PM"].set_index(["chave", "ano_sem", "data_sem_mmdd"])
        for fonte, g in df_e.groupby("fonte_eto", sort=False):
            g_idx = g.set_index(["chave", "ano_sem", "data_sem_mmdd"])
            m_err = metricas_erro(base["PA"].values, g_idx.loc[base.index, "PA"].values)
            pa_base_med = float(base["PA"].mean())
            pa_f_med = float(g["PA"].mean())
            m_ib = avaliar_cenario_ibge(g, ibge_reg, cult_tag, col_pa=col_pa_ibge)
            row_r = dict(
                cultura=cult_tag, fonte_eto=fonte, n_ciclos=len(g),
                ETo_ciclo_mm=round(float(g["ETo_ciclo"].mean()), 1),
                delta_ETo_mm=round(float(g["ETo_ciclo"].mean() - base["ETo_ciclo"].mean()), 1),
                DEF_ciclo_mm=round(float(g["DEF_ciclo"].mean()), 1),
                PA_media=round(pa_f_med, 1),
                delta_PA_kgha=round(pa_f_med - pa_base_med, 1),
                delta_PA_pct=round(100.0 * (pa_f_med - pa_base_med) / pa_base_med, 2),
                EC_media=round(float(g["EC"].mean()), 4),
                RMSE_vs_PM=m_err["RMSE"], RRMSE_vs_PM_pct=m_err["RRMSE_pct"],
                R2_vs_PM=m_err["R2"], d_vs_PM=m_err["d_Willmott"],
            )
            row_r.update(m_ib)
            rows_eto_reg.append(row_r)

            for (ch, mun, alt), gm in g.groupby(["chave", "municipio", "alt_m"], sort=False):
                bm = base.loc[ch]
                pa_mb, pa_mf = float(bm["PA"].mean()), float(gm["PA"].mean())
                rows_eto_mun.append(dict(
                    cultura=cult_tag, fonte_eto=fonte, chave=ch, municipio=mun, alt_m=alt,
                    ETo_ciclo_mm=round(float(gm["ETo_ciclo"].mean()), 1),
                    delta_ETo_mm=round(float(gm["ETo_ciclo"].mean() - bm["ETo_ciclo"].mean()), 1),
                    PA_media=round(pa_mf, 1),
                    delta_PA_kgha=round(pa_mf - pa_mb, 1),
                    delta_PA_pct=round(100.0 * (pa_mf - pa_mb) / pa_mb, 2),
                ))

    df_eto_reg = pd.DataFrame(rows_eto_reg)
    df_eto_mun = pd.DataFrame(rows_eto_mun)
    df_eto_reg.to_csv(os.path.join(RES_DIR, "sensibilidade_eto_regional.csv"), index=False, encoding="utf-8-sig")
    df_eto_mun.to_csv(os.path.join(RES_DIR, "sensibilidade_eto_municipios.csv"), index=False, encoding="utf-8-sig")

    # Propagação unificada Qg P1 (Soja + Milho 2ª safra)
    df_qg_soja = pd.read_csv(os.path.join(RES_DIR, "soja_propagacao_qg_p1.csv"))
    rows_qg_unif = []
    for mod in ["CD", "BC", "HG"]:
        m_ppf = metricas_erro(df_qg_soja["PPf_ref"].values, df_qg_soja[f"PPf_{mod}"].values)
        m_pa = metricas_erro(df_qg_soja["PA_ref"].values, df_qg_soja[f"PA_{mod}"].values)
        rows_qg_unif.append(dict(
            cultura="Soja", modelo_qg=mod, n_ciclos=len(df_qg_soja),
            PPf_ref=round(float(df_qg_soja["PPf_ref"].mean()), 1),
            PPf_p1=round(float(df_qg_soja[f"PPf_{mod}"].mean()), 1),
            PPf_RMSE=m_ppf["RMSE"], PPf_RRMSE_pct=m_ppf["RRMSE_pct"],
            PPf_Vies_pct=m_ppf["Vies_pct"], PPf_R2=m_ppf["R2"],
            PA_ref=round(float(df_qg_soja["PA_ref"].mean()), 1),
            PA_p1=round(float(df_qg_soja[f"PA_{mod}"].mean()), 1),
            delta_PA_kgha=round(float(df_qg_soja[f"PA_{mod}"].mean() - df_qg_soja["PA_ref"].mean()), 1),
            delta_PA_pct=round(100.0 * float(df_qg_soja[f"PA_{mod}"].mean() - df_qg_soja["PA_ref"].mean()) / float(df_qg_soja["PA_ref"].mean()), 2),
            PA_RMSE=m_pa["RMSE"], PA_RRMSE_pct=m_pa["RRMSE_pct"],
            PA_Vies_pct=m_pa["Vies_pct"], PA_R2=m_pa["R2"], PA_d=m_pa["d_Willmott"],
        ))
    for mod, g in df_qg_milho.groupby("modelo_qg", sort=False):
        m_ppf = metricas_erro(g["PPf_ref"].values, g["PPf_p1"].values)
        m_pa = metricas_erro(g["PA_ref"].values, g["PA_p1"].values)
        rows_qg_unif.append(dict(
            cultura="Milho_2a", modelo_qg=mod, n_ciclos=len(g),
            PPf_ref=round(float(g["PPf_ref"].mean()), 1),
            PPf_p1=round(float(g["PPf_p1"].mean()), 1),
            PPf_RMSE=m_ppf["RMSE"], PPf_RRMSE_pct=m_ppf["RRMSE_pct"],
            PPf_Vies_pct=m_ppf["Vies_pct"], PPf_R2=m_ppf["R2"],
            PA_ref=round(float(g["PA_ref"].mean()), 1),
            PA_p1=round(float(g["PA_p1"].mean()), 1),
            delta_PA_kgha=round(float(g["PA_p1"].mean() - g["PA_ref"].mean()), 1),
            delta_PA_pct=round(100.0 * float(g["PA_p1"].mean() - g["PA_ref"].mean()) / float(g["PA_ref"].mean()), 2),
            PA_RMSE=m_pa["RMSE"], PA_RRMSE_pct=m_pa["RRMSE_pct"],
            PA_Vies_pct=m_pa["Vies_pct"], PA_R2=m_pa["R2"], PA_d=m_pa["d_Willmott"],
        ))
    df_qg_unif = pd.DataFrame(rows_qg_unif)
    df_qg_unif.to_csv(os.path.join(RES_DIR, "sensibilidade_qg_p1_unificada.csv"), index=False, encoding="utf-8-sig")

    # Ranking Unificado de Incerteza (Diagrama de Tornado)
    rows_rank = []

    def add_rank(cult, eixo, fator, cen_low, pa_low, cen_high, pa_high, pa_base, rrmse_max):
        d_low_pct = round(100.0 * (pa_low - pa_base) / pa_base, 2)
        d_high_pct = round(100.0 * (pa_high - pa_base) / pa_base, 2)
        rows_rank.append(dict(
            cultura=cult, eixo=eixo, fator=fator,
            cenario_min=cen_low, PA_min=round(pa_low, 1), delta_min_pct=d_low_pct,
            cenario_max=cen_high, PA_max=round(pa_high, 1), delta_max_pct=d_high_pct,
            PA_base=round(pa_base, 1),
            amplitude_kgha=round(abs(pa_high - pa_low), 1),
            amplitude_pct=round(abs(d_high_pct - d_low_pct), 2),
            RRMSE_max_vs_base_pct=round(rrmse_max, 2),
        ))

    # SOJA
    pa_s_base = float(df_ad_reg[(df_ad_reg["cultura"] == "Soja") & (df_ad_reg["cenario"] == "AD_1.0_base")]["PA_media"].iloc[0])
    s_base_c = df_ad_soja[df_ad_soja["cenario"] == "AD_1.0_base"]
    add_rank("Soja", "Estrutura_MZA", "Penalização (Produtório vs Etapa única)",
             "Produtório (base)", pa_s_base, "Etapa única (ky=0,85)", float(s_base_c["PA_unica"].mean()),
             pa_s_base, metricas_erro(s_base_c["PA"].values, s_base_c["PA_unica"].values)["RRMSE_pct"])
    es = df_eto_reg[df_eto_reg["cultura"] == "Soja"].set_index("fonte_eto")
    add_rank("Soja", "Clima_P2", "Fonte/método de ETo (PM vs POWER vs HS)",
             es["PA_media"].idxmin(), float(es["PA_media"].min()),
             es["PA_media"].idxmax(), float(es["PA_media"].max()),
             pa_s_base, float(es["RRMSE_vs_PM_pct"].max()))
    ads = df_ad_reg[(df_ad_reg["cultura"] == "Soja") & (df_ad_reg["cenario"].isin(["AD_0.8", "AD_1.2"]))].set_index("cenario")
    add_rank("Soja", "Solo_P3", "Água disponível AD (0,8 vs 1,2 mm/cm)",
             "AD_0.8", float(ads.loc["AD_0.8", "PA_media"]),
             "AD_1.2", float(ads.loc["AD_1.2", "PA_media"]),
             pa_s_base, float(ads["RRMSE_vs_base_pct"].max()))
    ptfs = df_ad_reg[(df_ad_reg["cultura"] == "Soja") & (df_ad_reg["cenario"].str.startswith("PTF_"))].set_index("cenario")
    add_rank("Soja", "Solo_P3", "Tipo de solo PTF Saxton & Rawls (LVdf–CX)",
             ptfs["PA_media"].idxmin(), float(ptfs["PA_media"].min()),
             ptfs["PA_media"].idxmax(), float(ptfs["PA_media"].max()),
             pa_s_base, float(ptfs["RRMSE_vs_base_pct"].max()))
    qs = df_qg_unif[df_qg_unif["cultura"] == "Soja"].set_index("modelo_qg")
    add_rank("Soja", "Radiacao_P1", "Estimativa de Qg da P1 (CD, BC, HG vs Xavier)",
             f"Qg_P1_{qs['PA_p1'].idxmin()}", float(qs["PA_p1"].min()),
             f"Qg_P1_{qs['PA_p1'].idxmax()}", float(qs["PA_p1"].max()),
             pa_s_base, float(qs["PA_RRMSE_pct"].max()))
    c50s = df_ad_reg[(df_ad_reg["cultura"] == "Soja") & (df_ad_reg["cenario"] == "CAD_fixa_50")].iloc[0]
    add_rank("Soja", "Solo_P3", "Formulação de CAD (crescente vs fixa 50 mm)",
             "CAD_crescente (base)", pa_s_base, "CAD_fixa_50mm", float(c50s["PA_media"]),
             pa_s_base, float(c50s["RRMSE_vs_base_pct"]))

    # MILHO 2ª SAFRA
    pa_m_base = float(df_ad_reg[(df_ad_reg["cultura"] == "Milho_2a") & (df_ad_reg["cenario"] == "AD_1.0_base")]["PA_media"].iloc[0])
    cc_df = df_cc.set_index("Cc")
    add_rank("Milho_2a", "Cultura_P3", "Índice de colheita Cc (0,35 vs 0,50)",
             "Cc=0,35 (base)", float(cc_df.loc[0.35, "PA_media"]),
             "Cc=0,50", float(cc_df.loc[0.50, "PA_media"]),
             pa_m_base, round(100.0 * (0.50 - 0.35) / 0.35, 2))
    m_base_c = df_ad_milho[df_ad_milho["cenario"] == "AD_1.0_base"]
    add_rank("Milho_2a", "Estrutura_MZA", "Penalização (Produtório vs Etapa única)",
             "Produtório (base)", pa_m_base, "Etapa única (ky=1,25)", float(m_base_c["PA_unica"].mean()),
             pa_m_base, metricas_erro(m_base_c["PA"].values, m_base_c["PA_unica"].values)["RRMSE_pct"])
    em = df_eto_reg[df_eto_reg["cultura"] == "Milho_2a"].set_index("fonte_eto")
    add_rank("Milho_2a", "Clima_P2", "Fonte/método de ETo (PM vs POWER vs HS)",
             em["PA_media"].idxmin(), float(em["PA_media"].min()),
             em["PA_media"].idxmax(), float(em["PA_media"].max()),
             pa_m_base, float(em["RRMSE_vs_PM_pct"].max()))
    ky_glob = df_ky_res[df_ky_res["recorte"] == "Regional_todos_ciclos"].iloc[0]
    add_rank("Milho_2a", "Cultura_P3", "Coeficiente ky maturação (0,2 vs 1,25)",
             "ky_mat=1,25", float(ky_glob["PA_ky125"]),
             "ky_mat=0,2 (base)", float(ky_glob["PA_ky02"]),
             pa_m_base, float(ky_glob["RRMSE_vs_ky02_pct"]))
    adm = df_ad_reg[(df_ad_reg["cultura"] == "Milho_2a") & (df_ad_reg["cenario"].isin(["AD_0.8", "AD_1.2"]))].set_index("cenario")
    add_rank("Milho_2a", "Solo_P3", "Água disponível AD (0,8 vs 1,2 mm/cm)",
             "AD_0.8", float(adm.loc["AD_0.8", "PA_media"]),
             "AD_1.2", float(adm.loc["AD_1.2", "PA_media"]),
             pa_m_base, float(adm["RRMSE_vs_base_pct"].max()))
    ptfm = df_ad_reg[(df_ad_reg["cultura"] == "Milho_2a") & (df_ad_reg["cenario"].str.startswith("PTF_"))].set_index("cenario")
    add_rank("Milho_2a", "Solo_P3", "Tipo de solo PTF Saxton & Rawls (LVdf–CX)",
             ptfm["PA_media"].idxmin(), float(ptfm["PA_media"].min()),
             ptfm["PA_media"].idxmax(), float(ptfm["PA_media"].max()),
             pa_m_base, float(ptfm["RRMSE_vs_base_pct"].max()))
    qm = df_qg_unif[df_qg_unif["cultura"] == "Milho_2a"].set_index("modelo_qg")
    add_rank("Milho_2a", "Radiacao_P1", "Estimativa de Qg da P1 (CD, BC, HG vs Xavier)",
             f"Qg_P1_{qm['PA_p1'].idxmin()}", float(qm["PA_p1"].min()),
             f"Qg_P1_{qm['PA_p1'].idxmax()}", float(qm["PA_p1"].max()),
             pa_m_base, float(qm["PA_RRMSE_pct"].max()))
    c50m = df_ad_reg[(df_ad_reg["cultura"] == "Milho_2a") & (df_ad_reg["cenario"] == "CAD_fixa_50")].iloc[0]
    add_rank("Milho_2a", "Solo_P3", "Formulação de CAD (crescente vs fixa 50 mm)",
             "CAD_crescente (base)", pa_m_base, "CAD_fixa_50mm", float(c50m["PA_media"]),
             pa_m_base, float(c50m["RRMSE_vs_base_pct"]))

    df_rank = pd.DataFrame(rows_rank).sort_values(["cultura", "amplitude_pct"], ascending=[True, False])
    df_rank.to_csv(os.path.join(RES_DIR, "sensibilidade_ranking_incerteza.csv"), index=False, encoding="utf-8-sig")

    print("\n=== PTF SAXTON & RAWLS (2006) ===")
    print(df_ptf[df_ptf["tipo"] == "Representativo_Sudoeste"][
        ["codigo", "areia_pct", "argila_pct", "MO_pct", "CC_m3m3", "PMP_m3m3", "AD_mm_cm"]
    ].to_string(index=False))

    print("\n=== SENSIBILIDADE AD / CAD / PTF (REGIONAL) ===")
    print(df_ad_reg[[
        "cultura", "cenario", "PA_media", "delta_PA_kgha", "delta_PA_pct",
        "prob_seca_severa_pct", "r_IPO", "RMSE_PO2025", "EA_2016_2025"
    ]].to_string(index=False))

    print("\n=== SENSIBILIDADE Cc MILHO 2ª SAFRA ===")
    print(df_cc[[
        "Cc", "PPf_media", "PA_media", "PA_ajust_geada_media",
        "MBE_PO2025", "RMSE_PO2025", "d_PO2025", "EA_hist", "EA_2016_2025"
    ]].to_string(index=False))

    print("\n=== SENSIBILIDADE ky MATURAÇÃO MILHO 2ª SAFRA (GLOBAL & REGIMES) ===")
    print(df_ky_res[df_ky_res["recorte"].isin(["Regional_todos_ciclos", "Regime_hidrico"])][[
        "grupo", "n", "PA_ky02", "PA_ky125", "diff_PA_kgha", "diff_PA_pct", "max_perda_kgha", "DEF_mat_mm"
    ]].to_string(index=False))

    print("\n=== SENSIBILIDADE ETo (REGIONAL) ===")
    print(df_eto_reg[[
        "cultura", "fonte_eto", "ETo_ciclo_mm", "delta_ETo_mm", "PA_media",
        "delta_PA_kgha", "delta_PA_pct", "RRMSE_vs_PM_pct", "r_IPO", "RMSE_PO2025"
    ]].to_string(index=False))

    print("\n=== PROPAGAÇÃO Qg DA P1 (UNIFICADA SOJA + MILHO 2ª SAFRA) ===")
    print(df_qg_unif[[
        "cultura", "modelo_qg", "PPf_RRMSE_pct", "PA_RRMSE_pct", "delta_PA_kgha", "delta_PA_pct", "PA_R2"
    ]].to_string(index=False))

    print("\n=== RANKING UNIFICADO DE INCERTEZA (DIAGRAMA DE TORNADO) ===")
    print(df_rank[[
        "cultura", "fator", "delta_min_pct", "delta_max_pct", "amplitude_kgha", "amplitude_pct", "RRMSE_max_vs_base_pct"
    ]].to_string(index=False))

    print(f"\nConcluído em {time.time() - t0:.1f}s.", flush=True)


if __name__ == "__main__":
    main()
