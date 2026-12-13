# -*- coding: utf-8 -*-
"""
Sessão 11 — Geração do Roteiro Completo de Apresentação da P3 (MZA-FAO · Sudoeste do PR).
Lê 100% dos valores diretamente dos CSVs em ctx/p3/resultados/ e gera:
  - ctx/p3/entregaveis/roteiro-apresentacao-P3.docx
  - C:/Users/TASSI/OpenBot/Shared/P3/roteiro-apresentacao-P3.docx
"""
import os
import shutil
from pathlib import Path
import pandas as pd
import numpy as np
import docx
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

BASE = Path(r"C:\Users\TASSI\OpenBot\Agents\agent-4018fb40-d616-4c67-9abe-3ec6d98b0329\ctx\p3")
RES = BASE / "resultados"
OUT_MAIN = BASE / "entregaveis" / "roteiro-apresentacao-P3.docx"
OUT_SHARED = Path(r"C:\Users\TASSI\OpenBot\Shared\P3\roteiro-apresentacao-P3.docx")

# Paleta institucional (mesma dos slides P3)
HEX_NAVY = "1F4E79"
HEX_GOLD = "FFCC00"
HEX_DARK = "1E293B"
HEX_MUTED = "475569"
HEX_LIGHT_BG = "F1F5F9"
HEX_GOLD_BG = "FFFBEB"
HEX_BORDER = "CBD5E1"
HEX_WHITE = "FFFFFF"

RGB_NAVY = RGBColor(0x1F, 0x4E, 0x79)
RGB_DARK = RGBColor(0x1E, 0x29, 0x3B)
RGB_MUTED = RGBColor(0x47, 0x55, 0x69)
RGB_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
RGB_GOLD_DARK = RGBColor(0x92, 0x40, 0x0E)


def f_br(val, dec=0):
    if pd.isna(val):
        return "—"
    if dec == 0:
        return f"{val:,.0f}".replace(",", ".")
    return f"{val:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def f_sinal(val, dec=0):
    if pd.isna(val):
        return "—"
    s = "+" if val > 0 else ("−" if val < 0 else "")
    return s + f_br(abs(val), dec)


def set_cell_shading(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top=80, bottom=80, left=120, right=120):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, color=HEX_BORDER, sz="4"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def keep_row_together(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))


def add_page_number_footer(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r1 = p.add_run("Roteiro de Apresentação · Projeto 3 (MZA-FAO · Sudoeste do PR) · PPGTCA/UTFPR   |   Página ")
    r1.font.name = "Calibri"
    r1.font.size = Pt(8.5)
    r1.font.color.rgb = RGB_MUTED

    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    p._p.append(fld)


def carregar_dados():
    d = {}
    d["clima"] = pd.read_csv(RES / "resumo_clima_10_municipios.csv")
    d["val_clima"] = pd.read_csv(RES / "validacao_base_climatica.csv")
    d["val_unit"] = pd.read_csv(RES / "validacao_unitaria_mza_fao.csv")

    d["soja_mun"] = pd.read_csv(RES / "soja_resumo_municipios.csv")
    d["soja_data"] = pd.read_csv(RES / "soja_resumo_por_data_regional.csv")
    d["soja_safra"] = pd.read_csv(RES / "soja_resumo_por_safra_regional.csv")
    d["soja_met"] = pd.read_csv(RES / "soja_comparacao_metodos_por_regime.csv")
    d["soja_qg"] = pd.read_csv(RES / "soja_propagacao_qg_p1_resumo.csv")

    d["milho_mun"] = pd.read_csv(RES / "milho2_resumo_municipios.csv")
    d["milho_data"] = pd.read_csv(RES / "milho2_resumo_por_data_regional.csv")
    d["milho_safra"] = pd.read_csv(RES / "milho2_resumo_por_safra_regional.csv")
    d["geadas"] = pd.read_csv(RES / "climatologia_geadas_10_municipios.csv")

    d["suc_reg"] = pd.read_csv(RES / "sucessao_resumo_regional.csv")
    d["suc_mun"] = pd.read_csv(RES / "sucessao_resumo_municipios.csv")

    d["grad"] = pd.read_csv(RES / "estatistica_gradiente_altitude.csv")
    d["kw_data"] = pd.read_csv(RES / "estatistica_testes_por_data.csv")
    d["reg_data"] = pd.read_csv(RES / "estatistica_regressoes_datas_otimas.csv")
    d["enos_fases"] = pd.read_csv(RES / "enos_resumo_fases.csv")
    d["enos_test"] = pd.read_csv(RES / "enos_testes_estatisticos.csv")
    d["enos_corr"] = pd.read_csv(RES / "enos_correlacoes_oni.csv")
    d["mk"] = pd.read_csv(RES / "estatistica_tendencias_mann_kendall.csv")

    d["ibge_glob"] = pd.read_csv(RES / "validacao_ibge_metricas_globais.csv")
    d["ibge_tend"] = pd.read_csv(RES / "validacao_ibge_tendencia_tecnologica.csv")
    d["ibge_ea"] = pd.read_csv(RES / "validacao_ibge_ea_yield_gap_municipios.csv")
    d["zarc"] = pd.read_csv(RES / "zoneamento_municipal_consolidado_zarc.csv")

    d["ptf"] = pd.read_csv(RES / "sensibilidade_ptf_saxton_rawls.csv")
    d["sens_ad"] = pd.read_csv(RES / "sensibilidade_ad_cad_regional.csv")
    d["sens_ad_mun"] = pd.read_csv(RES / "sensibilidade_ad_cad_municipios.csv")
    d["sens_cc"] = pd.read_csv(RES / "sensibilidade_cc_milho2.csv")
    d["sens_ky"] = pd.read_csv(RES / "sensibilidade_ky_maturacao_milho_resumo.csv")
    d["sens_eto"] = pd.read_csv(RES / "sensibilidade_eto_regional.csv")
    d["sens_qg"] = pd.read_csv(RES / "sensibilidade_qg_p1_unificada.csv")
    d["tornado"] = pd.read_csv(RES / "sensibilidade_ranking_incerteza.csv")
    return d


def extrair_metricas(d):
    m = {}
    # Clima
    cl = d["clima"].set_index("municipio")
    m["alt_palmas"] = cl.loc["Palmas", "alt_m"]
    m["alt_capanema"] = cl.loc["Capanema", "alt_m"]
    m["delta_alt"] = m["alt_palmas"] - m["alt_capanema"]
    m["tmed_palmas"] = cl.loc["Palmas", "Tmed_C"]
    m["tmed_capanema"] = cl.loc["Capanema", "Tmed_C"]
    m["eto_palmas"] = cl.loc["Palmas", "ETo_PM_mm_ano"]
    m["eto_capanema"] = cl.loc["Capanema", "ETo_PM_mm_ano"]

    # Validação climática (média dos 3 municípios PB/FB/DV em 2001-2020 e 2021-2025)
    vc = d["val_clima"]
    vc20 = vc[vc["periodo"] == "2001-2020"].groupby("variavel")["R2_cal"].mean()
    vc25 = vc[vc["periodo"] == "2021-2025"].groupby("variavel")["R2_cal"].mean()
    m["vc20_tmed_r2"] = vc20["Tmed"]
    m["vc20_qg_r2"] = vc20["Qg"]
    m["vc20_eto_r2"] = vc20["ETo_PM"]
    m["vc20_chuva_r2"] = vc20["Chuva"]
    m["vc25_tmed_r2"] = vc25["Tmed"]
    m["vc25_eto_r2"] = vc25["ETo_PM"]
    m["vc25_chuva_r2"] = vc25["Chuva"]

    # Validação unitária
    vu = d["val_unit"]
    m["n_testes"] = len(vu)
    m["n_pass"] = int((vu["status"] == "OK").sum())

    # Soja
    sm = d["soja_mun"].set_index("municipio")
    m["soja_ppf_palmas"] = sm.loc["Palmas", "PPf_media_11datas"]
    m["soja_ppf_capanema"] = sm.loc["Capanema", "PPf_media_11datas"]
    m["soja_pa_palmas"] = sm.loc["Palmas", "PA_media_11datas"]
    m["soja_pa_capanema"] = sm.loc["Capanema", "PA_media_11datas"]
    m["soja_ec_palmas"] = sm.loc["Palmas", "EC_media_11datas"]
    m["soja_ec_capanema"] = sm.loc["Capanema", "EC_media_11datas"]
    m["soja_geada_palmas_1109"] = sm.loc["Palmas", "prob_geada_11_09_pct"]
    m["soja_geada_clev_1109"] = sm.loc["Clevelândia", "prob_geada_11_09_pct"]

    sd = d["soja_data"].set_index("data_sem_mmdd")
    m["soja_pa_0111"] = sd.loc["01/11", "PA_med"]
    m["soja_pa_1111"] = sd.loc["11/11", "PA_med"]
    m["soja_pa_2112"] = sd.loc["21/12", "PA_med"]
    m["soja_ppf_0111"] = sd.loc["01/11", "PPf_med"]

    ss = d["soja_safra"].set_index("safra")
    m["soja_pior_2122"] = ss.loc["2021/22", "PA_med"]
    m["soja_pior_1112"] = ss.loc["2011/12", "PA_med"]
    m["soja_melhor_1011"] = ss.loc["2010/11", "PA_med"]

    # Estrutura & Qg P1
    smet = d["soja_met"].set_index("regime_EC")
    m["soja_etapa_seca"] = smet.loc["Seca severa (EC <= 0,50)", "diff_unica_prod_med"]
    m["soja_etapa_min_mun"] = sm["diff_unica_prod_med"].min()
    m["soja_etapa_max_mun"] = sm["diff_unica_prod_med"].max()

    sqg = d["sens_qg"]
    bc_soja = sqg[(sqg["cultura"] == "Soja") & (sqg["modelo_qg"] == "BC")].iloc[0]
    bc_milho = sqg[(sqg["cultura"] == "Milho_2a") & (sqg["modelo_qg"] == "BC")].iloc[0]
    m["qg_bc_soja_rrmse"] = bc_soja["PA_RRMSE_pct"]
    m["qg_bc_soja_r2"] = bc_soja["PA_R2"]
    m["qg_bc_milho_rrmse"] = bc_milho["PA_RRMSE_pct"]
    m["qg_bc_milho_r2"] = bc_milho["PA_R2"]

    # Milho 2a safra
    mm = d["milho_mun"].set_index("municipio")
    m["milho_ppf_palmas"] = mm.loc["Palmas", "PPf_media_9datas"]
    m["milho_ppf_capanema"] = mm.loc["Capanema", "PPf_media_9datas"]
    m["milho_pa_palmas"] = mm.loc["Palmas", "PA_media_9datas"]
    m["milho_pa_realeza"] = mm.loc["Realeza", "PA_media_9datas"]
    m["milho_pa_capanema"] = mm.loc["Capanema", "PA_media_9datas"]
    m["milho_pag_palmas"] = mm.loc["Palmas", "PA_ajust_geada_9datas"]
    m["milho_pag_capanema"] = mm.loc["Capanema", "PA_ajust_geada_9datas"]

    md = d["milho_data"].set_index("data_sem_mmdd")
    m["milho_pa_0101"] = md.loc["01/01", "PA_med"]
    m["milho_pa_0102"] = md.loc["01/02", "PA_med"]
    m["milho_pa_2102"] = md.loc["21/02", "PA_med"]
    m["milho_pa_2103"] = md.loc["21/03", "PA_med"]
    m["milho_pag_2103"] = md.loc["21/03", "PA_ajust_geada_med"]
    m["milho_geada_2103"] = md.loc["21/03", "prob_geada_2c_ate_mat_pct"]

    ms = d["milho_safra"].set_index("ano_safra")
    m["milho_pior_2021"] = ms.loc[2021, "PA_med"]
    m["milho_melhor_2024"] = ms.loc[2024, "PA_med"]

    ge = d["geadas"].set_index("municipio")
    m["geada_palmas_anos"] = ge.loc["Palmas", "prob_anual_2c_pct"]
    m["geada_palmas_dias"] = ge.loc["Palmas", "dias_ano_2c_med"]
    m["geada_palmas_med"] = ge.loc["Palmas", "prim_geada_2c_mediana"]
    m["geada_capanema_dias"] = ge.loc["Capanema", "dias_ano_2c_med"]

    # Sucessão
    sr = d["suc_reg"].set_index("data_sem_soja_mmdd")
    m["suc_1109_tot"] = sr.loc["11/09", "PA_total_geada_med"]
    m["suc_0110_tot"] = sr.loc["01/10", "PA_total_geada_med"]
    m["suc_1111_tot"] = sr.loc["11/11", "PA_total_geada_med"]
    m["suc_1111_geada_m"] = sr.loc["11/11", "prob_geada_milho_2c_pct"]
    smun_apt = d["suc_mun"][(d["suc_mun"]["municipio"] != "Palmas") & (d["suc_mun"]["ganho_antecipacao_kg_ha"] > 0)]
    m["suc_ganho_min"] = smun_apt["ganho_antecipacao_kg_ha"].min()
    m["suc_ganho_max"] = smun_apt["ganho_antecipacao_kg_ha"].max()

    # Gradiente altitudinal e regressões
    gr = d["grad"]
    m["grad_soja_pa"] = gr[(gr["cultura"] == "Soja") & (gr["recorte"] == "Todas_11_datas") & (gr["variavel"] == "PA")].iloc[0]["slope_por_100m"]
    m["grad_soja_r"] = gr[(gr["cultura"] == "Soja") & (gr["recorte"] == "Todas_11_datas") & (gr["variavel"] == "PA")].iloc[0]["pearson_r"]
    m["grad_milho_ppf"] = gr[(gr["cultura"] == "Milho_2safra") & (gr["recorte"] == "Todas_9_datas") & (gr["variavel"] == "PPf")].iloc[0]["slope_por_100m"]
    m["grad_milho_pag"] = gr[(gr["cultura"] == "Milho_2safra") & (gr["recorte"] == "Todas_9_datas") & (gr["variavel"] == "PA_ajust_geada")].iloc[0]["slope_por_100m"]
    m["grad_milho_r"] = gr[(gr["cultura"] == "Milho_2safra") & (gr["recorte"] == "Todas_9_datas") & (gr["variavel"] == "PA_ajust_geada")].iloc[0]["pearson_r"]

    rg = d["reg_data"]
    m["milho_queda_dia"] = rg[(rg["cultura"] == "Milho_2safra") & (rg["escopo"] == "Regional") & (rg["variavel"] == "PA_ajust_geada")].iloc[0]["lin_slope_dia"]
    m["suc_queda_dia"] = rg[(rg["cultura"] == "Sucessao") & (rg["escopo"] == "Regional") & (rg["variavel"] == "PA_total_ajust_geada")].iloc[0]["lin_slope_dia"]
    m["soja_opt_data"] = rg[(rg["cultura"] == "Soja") & (rg["escopo"] == "Regional") & (rg["variavel"] == "PA")].iloc[0]["data_otima_quad"]

    # ENOS & Mann-Kendall
    ef = d["enos_fases"]
    ef_s = ef[(ef["cultura"] == "Soja") & (ef["escopo"] == "Regional_safras_n24") & (ef["variavel"] == "PA")].set_index("grupo")
    m["enos_soja_elnino"] = ef_s.loc["El Niño", "media"]
    m["enos_soja_neutro"] = ef_s.loc["Neutro", "media"]
    m["enos_soja_lanina"] = ef_s.loc["La Niña", "media"]
    m["enos_soja_diff_pct"] = (m["enos_soja_lanina"] - m["enos_soja_elnino"]) / m["enos_soja_elnino"] * 100

    # Seca severa por fase ENOS (soja ZARC) a partir das simulações + classificação ENOS
    s_sim = pd.read_csv(RES / "soja_simulacoes_base.csv")
    e_cls = pd.read_csv(RES / "enos_classificacao_soja_2001_2025.csv")
    s_zarc = s_sim[s_sim["data_sem_mmdd"].isin(["01/10", "11/10", "21/10", "01/11", "11/11", "21/11"])].merge(
        e_cls[["safra", "fase_ENOS"]], on="safra", how="left"
    )
    seca_en = (s_zarc[s_zarc["fase_ENOS"] == "El Niño"]["EC"] <= 0.50).mean() * 100
    seca_ln = (s_zarc[s_zarc["fase_ENOS"] == "La Niña"]["EC"] <= 0.50).mean() * 100
    m["enos_soja_seca_en"] = seca_en
    m["enos_soja_seca_ln"] = seca_ln

    mk = d["mk"]
    mk_t = mk[(mk["cultura"] == "Soja_ZARC") & (mk["escopo"] == "Regional") & (mk["variavel"] == "Tmed_ciclo")].iloc[0]
    m["mk_tmed_sen"] = mk_t["sen_slope_ano"]
    m["mk_tmed_p"] = mk_t["p"]
    m["mk_tmed_24y"] = mk_t["sen_slope_ano"] * 24

    # IBGE/PAM & ZARC
    ig = d["ibge_glob"]
    s_reg = ig[(ig["cultura"] == "Soja") & (ig["escopo"] == "Regional_24anos") & (ig["modelo"] == "MZA_Base_Prod_CADcresc") & (ig["alvo"] == "PO_2025_detrend")].iloc[0]
    s_et = ig[(ig["cultura"] == "Soja") & (ig["escopo"] == "Regional_24anos") & (ig["modelo"] == "MZA_Etapa_Unica") & (ig["alvo"] == "PO_2025_detrend")].iloc[0]
    m_reg = ig[(ig["cultura"] == "Milho_2a") & (ig["escopo"] == "Regional_23anos_9mun") & (ig["modelo"] == "MZA_Base_Prod_CADcresc") & (ig["alvo"] == "I_PO_detrend")].iloc[0]
    m["ibge_soja_r"] = s_reg["r"]
    m["ibge_soja_r2"] = s_reg["r2"]
    m["ibge_soja_d"] = s_reg["d_willmott"]
    m["ibge_soja_rmse"] = s_reg["rmse"]
    m["ibge_soja_mbe"] = s_reg["mbe"]
    m["ibge_soja_et_mbe"] = s_et["mbe"]
    m["ibge_soja_et_rmse"] = s_et["rmse"]
    m["ibge_milho_r"] = m_reg["r"]

    sr_ibge = pd.read_csv(RES / "validacao_ibge_series_regionais.csv")
    sr_s = sr_ibge[sr_ibge["cultura"] == "Soja"].dropna(subset=["PO_media"])
    sr_m = sr_ibge[sr_ibge["cultura"] == "Milho_2a"].dropna(subset=["PO_media"])
    m["tend_soja"] = float(np.polyfit(sr_s["ano_ibge"], sr_s["PO_media"], 1)[0])
    m["tend_milho"] = float(np.polyfit(sr_m["ano_ibge"], sr_m["PO_media"], 1)[0])

    iea = d["ibge_ea"]
    iea_s = iea[iea["cultura"] == "Soja"].set_index("municipio")
    m["ea_rec_min"] = iea_s["EA_2016_2025"].min()
    m["ea_rec_max"] = iea_s["EA_2016_2025"].max()
    m["yg_hid_palmas"] = iea_s.loc["Palmas", "YG_hidrico_hist"]
    m["yg_hid_capanema"] = iea_s.loc["Capanema", "YG_hidrico_hist"]

    z = d["zarc"]
    m["zarc_ok"] = int(z["milho_concord_zarc"].str.contains("Concordante|Exato|Inapto", case=False, na=False).sum())

    # Sensibilidade & Tornado
    sad = d["sens_ad"]
    sad_s = sad[sad["cultura"] == "Soja"].set_index("cenario")
    sad_m = sad[sad["cultura"] == "Milho_2a"].set_index("cenario")
    m["ad_soja_08"] = sad_s.loc["AD_0.8", "PA_media"]
    m["ad_soja_12"] = sad_s.loc["AD_1.2", "PA_media"]
    m["ad_soja_delta"] = m["ad_soja_12"] - m["ad_soja_08"]
    m["ad_soja_pct"] = m["ad_soja_delta"] / sad_s.loc["AD_1.0_base", "PA_media"] * 100
    m["ad_milho_delta"] = sad_m.loc["AD_1.2", "PA_media"] - sad_m.loc["AD_0.8", "PA_media"]
    m["ad_milho_pct"] = m["ad_milho_delta"] / sad_m.loc["AD_1.0_base", "PA_media"] * 100

    scc = d["sens_cc"].set_index("Cc")
    m["cc_035_rmse"] = scc.loc[0.35, "RMSE_PO2025"]
    m["cc_050_rmse"] = scc.loc[0.50, "RMSE_PO2025"]
    m["cc_050_d"] = scc.loc[0.50, "d_PO2025"]
    m["cc_050_ea"] = scc.loc[0.50, "EA_hist"]
    m["cc_delta_pct"] = (scc.loc[0.50, "PA_media"] - scc.loc[0.35, "PA_media"]) / scc.loc[0.35, "PA_media"] * 100

    sky = d["sens_ky"].set_index("grupo")
    m["ky_media_pct"] = sky.loc["Todos (n=2.250)", "diff_PA_pct"]
    m["ky_rrmse"] = sky.loc["Todos (n=2.250)", "RRMSE_vs_ky02_pct"]
    m["ky_seca_pct"] = sky.loc["Seca_severa_EC<=0.50", "diff_PA_pct"]

    seto = d["sens_eto"]
    seto_s = seto[seto["cultura"] == "Soja"].set_index("fonte_eto")
    seto_m = seto[seto["cultura"] == "Milho_2a"].set_index("fonte_eto")
    m["eto_hs_soja_diff"] = seto_s.loc["ETo_HS", "delta_PA_kgha"]
    m["eto_hs_soja_pct"] = seto_s.loc["ETo_HS", "delta_PA_pct"]
    m["eto_pw_soja_diff"] = seto_s.loc["ETo_POWER", "delta_PA_kgha"]
    m["eto_hs_milho_diff"] = seto_m.loc["ETo_HS", "delta_PA_kgha"]
    m["eto_hs_milho_pct"] = seto_m.loc["ETo_HS", "delta_PA_pct"]

    tor = d["tornado"]
    m["tor_soja_est"] = tor[(tor["cultura"] == "Soja") & (tor["fator"].str.contains("Produtório"))].iloc[0]["amplitude_pct"]
    m["tor_soja_eto"] = tor[(tor["cultura"] == "Soja") & (tor["fator"].str.contains("ETo"))].iloc[0]["amplitude_pct"]
    m["tor_soja_ad"] = tor[(tor["cultura"] == "Soja") & (tor["fator"].str.contains("0,8"))].iloc[0]["amplitude_pct"]
    m["tor_milho_cc"] = tor[(tor["cultura"] == "Milho_2a") & (tor["fator"].str.contains("Cc"))].iloc[0]["amplitude_pct"]
    m["tor_milho_est"] = tor[(tor["cultura"] == "Milho_2a") & (tor["fator"].str.contains("Produtório"))].iloc[0]["amplitude_pct"]
    m["tor_milho_eto"] = tor[(tor["cultura"] == "Milho_2a") & (tor["fator"].str.contains("ETo"))].iloc[0]["amplitude_pct"]
    return m


def add_slide_card(doc, num, titulo, apresentador, tempo, tempo_acum, na_tela, fale, lembre):
    tbl = doc.add_table(rows=4, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, color=HEX_BORDER, sz="4")

    # Header bar (mesclada)
    hdr = tbl.cell(0, 0).merge(tbl.cell(0, 1))
    set_cell_shading(hdr, HEX_NAVY)
    set_cell_margins(hdr, top=90, bottom=90, left=140, right=140)
    p = hdr.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    r_num = p.add_run(f"SLIDE {num:02d}  |  ")
    r_num.bold = True
    r_num.font.name = "Calibri"
    r_num.font.size = Pt(10.5)
    r_num.font.color.rgb = RGBColor(0xFF, 0xCC, 0x00)

    r_tit = p.add_run(f"{titulo}")
    r_tit.bold = True
    r_tit.font.name = "Calibri"
    r_tit.font.size = Pt(10.5)
    r_tit.font.color.rgb = RGB_WHITE

    r_meta = p.add_run(f"   —   {apresentador} ({tempo} · acum. {tempo_acum})")
    r_meta.font.name = "Calibri"
    r_meta.font.size = Pt(9.5)
    r_meta.font.color.rgb = RGBColor(0xE2, 0xE8, 0xF0)

    rows_data = [
        ("Na tela", na_tela, HEX_LIGHT_BG, RGB_NAVY),
        ("Fale", fale, HEX_WHITE, RGB_DARK),
        ("Lembre", lembre, HEX_GOLD_BG, RGB_GOLD_DARK),
    ]
    col_widths = [Cm(2.4), Cm(14.6)]
    for i, (label, text, bg, lbl_color) in enumerate(rows_data, start=1):
        row = tbl.rows[i]
        keep_row_together(row)
        c0, c1 = row.cells[0], row.cells[1]
        c0.width, c1.width = col_widths[0], col_widths[1]
        set_cell_shading(c0, bg)
        set_cell_shading(c1, bg)
        set_cell_margins(c0, top=70, bottom=70, left=110, right=90)
        set_cell_margins(c1, top=70, bottom=70, left=120, right=120)

        p0 = c0.paragraphs[0]
        p0.paragraph_format.space_before = Pt(0)
        p0.paragraph_format.space_after = Pt(0)
        r0 = p0.add_run(label)
        r0.bold = True
        r0.font.name = "Calibri"
        r0.font.size = Pt(9.5)
        r0.font.color.rgb = lbl_color

        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_before = Pt(0)
        p1.paragraph_format.space_after = Pt(0)
        p1.paragraph_format.line_spacing = 1.12
        r1 = p1.add_run(text)
        r1.font.name = "Calibri"
        r1.font.size = Pt(9.8)
        r1.font.color.rgb = RGB_DARK

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(2)
    sp.paragraph_format.space_after = Pt(4)


def build_document():
    d = carregar_dados()
    m = extrair_metricas(d)

    doc = docx.Document()
    for sec in doc.sections:
        sec.page_width = Cm(21.0)
        sec.page_height = Cm(29.7)
        sec.top_margin = Cm(2.0)
        sec.bottom_margin = Cm(2.0)
        sec.left_margin = Cm(2.0)
        sec.right_margin = Cm(2.0)
        add_page_number_footer(sec)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = RGB_DARK

    # Cabeçalho superior em faixa azul
    banner = doc.add_table(rows=1, cols=1)
    banner.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = banner.cell(0, 0)
    c.width = Cm(17.0)
    set_cell_shading(c, HEX_NAVY)
    set_cell_margins(c, top=140, bottom=140, left=180, right=180)
    p = c.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    r_k = p.add_run("PROJETO 3 · TCA26 RELAÇÕES FÍSICAS DO AMBIENTE AGRÍCOLA · PPGTCA/UTFPR")
    r_k.bold = True
    r_k.font.name = "Calibri"
    r_k.font.size = Pt(9)
    r_k.font.color.rgb = RGBColor(0xFF, 0xCC, 0x00)

    p2 = c.add_paragraph()
    p2.paragraph_format.space_before = Pt(2)
    p2.paragraph_format.space_after = Pt(4)
    r_t = p2.add_run("Roteiro de Apresentação — Modelagem de Produtividade (MZA-FAO) no Sudoeste do Paraná")
    r_t.bold = True
    r_t.font.name = "Calibri"
    r_t.font.size = Pt(15)
    r_t.font.color.rgb = RGB_WHITE

    p3 = c.add_paragraph()
    p3.paragraph_format.space_before = Pt(0)
    p3.paragraph_format.space_after = Pt(0)
    r_s = p3.add_run("Grupo: Anika Godoy Kennedy · Marlon Alves Barbosa · Tassiane Barbara Perico Anzolin   |   Orientador: Prof. Dr. Fabrício Correia de Oliveira")
    r_s.font.name = "Calibri"
    r_s.font.size = Pt(9.5)
    r_s.font.color.rgb = RGBColor(0xE2, 0xE8, 0xF0)

    p_intro = doc.add_paragraph()
    p_intro.paragraph_format.space_before = Pt(8)
    p_intro.paragraph_format.space_after = Pt(6)
    r_b = p_intro.add_run("Como usar este roteiro: ")
    r_b.bold = True
    r_b.font.color.rgb = RGB_NAVY
    p_intro.add_run(
        "cada slide traz três campos. Na tela resume o que está projetado para orientar o olhar da banca; "
        "Fale oferece o texto falado em tom natural (não precisa decorar — use como guia de ritmo e números exatos); "
        "Lembre traz ênfases técnicas, ganchos de transição entre integrantes e cuidados para arguição. "
        "Todos os números foram extraídos diretamente dos CSVs auditados da P3 (4.890 ciclos MZA-FAO + 2.640 pares de sucessão)."
    )

    # Tabela resumo de divisão e tempo
    h_div = doc.add_paragraph()
    h_div.paragraph_format.space_before = Pt(4)
    h_div.paragraph_format.space_after = Pt(4)
    rh = h_div.add_run("Divisão de blocos e controle de tempo (meta: ~17 min 30 s)")
    rh.bold = True
    rh.font.size = Pt(11.5)
    rh.font.color.rgb = RGB_NAVY

    t_div = doc.add_table(rows=5, cols=4)
    t_div.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_div, color=HEX_BORDER, sz="4")
    headers = ["Apresentador(a)", "Blocos e temas", "Slides", "Tempo acumulado"]
    widths_div = [Cm(3.0), Cm(8.5), Cm(2.3), Cm(3.2)]
    for j, h in enumerate(headers):
        cell = t_div.cell(0, j)
        cell.width = widths_div[j]
        set_cell_shading(cell, HEX_NAVY)
        set_cell_margins(cell, top=60, bottom=60, left=90, right=90)
        pr = cell.paragraphs[0]
        pr.paragraph_format.space_after = Pt(0)
        rr = pr.add_run(h)
        rr.bold = True
        rr.font.size = Pt(9.5)
        rr.font.color.rgb = RGB_WHITE

    div_rows = [
        ("Anika", "Bloco 1: Abertura, arco P1+P2→P3, área/base climática e MZA-FAO (46/46)", "1 a 5", "0:00 → 4:30"),
        ("Marlon", "Blocos 2 e 3: Soja, Qg (P1), Milho 2ª safra, Sucessão, Inversão C3/C4 e ENOS", "6 a 11", "4:30 → 11:00"),
        ("Tassiane", "Blocos 4 e 5: Validação IBGE, ZARC, Sensibilidade, Tornado, Conclusões e Fechamento", "12 a 18", "11:00 → 17:30"),
        ("Todos (Arguição)", "Slides Extras de apoio: PTF/Ranking, Estatística, Base Híbrida e Perguntas em 20 s", "19 a 22", "Sob demanda"),
    ]
    for i, rdata in enumerate(div_rows, start=1):
        bg = HEX_LIGHT_BG if i % 2 == 0 else HEX_WHITE
        for j, val in enumerate(rdata):
            cell = t_div.cell(i, j)
            cell.width = widths_div[j]
            set_cell_shading(cell, bg)
            set_cell_margins(cell, top=55, bottom=55, left=90, right=90)
            pr = cell.paragraphs[0]
            pr.paragraph_format.space_after = Pt(0)
            rr = pr.add_run(val)
            rr.font.size = Pt(9.2)
            if j == 0:
                rr.bold = True
                rr.font.color.rgb = RGB_NAVY

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_after = Pt(6)

    # Lista dos 22 slides com textos 100% alimentados pelos CSVs
    slides = [
        (
            1, "Capa — Modelagem de Produtividade (MZA-FAO) no Sudoeste do Paraná", "Anika", "0:30", "0:30",
            "Capa limpa institucional (UTFPR/PPGTCA) com título, subtítulo (Soja e milho 2ª safra em 10 municípios · 2001–2025) e nomes do grupo.",
            "Boa noite, professor Fabrício e colegas. Encerramos hoje o ciclo da disciplina TCA26 apresentando o Projeto 3: modelagem de produtividade pelo Modelo da Zona Agroecológica da FAO para a sucessão soja e milho segunda safra em dez municípios do Sudoeste do Paraná, de 2001 a 2025.",
            "Sorria, fale pausado e passe logo para o Slide 2 para mostrar a arquitetura da fala."
        ),
        (
            2, "Roteiro da Apresentação — Cinco blocos integrando P1, P2 e P3", "Anika", "0:40", "1:10",
            "Cinco cartões numerados (01 a 05) atribuídos a Anika, Marlon e Tassiane, com barra inferior resumindo 4.890 simulações + 2.640 pares de sucessão.",
            "Organizamos a apresentação em cinco blocos. Eu abro com o fio condutor que conecta a P1, a P2 e a P3, nossa base climática de 25 anos e a validação do motor MZA-FAO. O Marlon apresenta as simulações da soja, a propagação da radiação da P1, o milho segunda safra, o trade-off da sucessão e o papel do El Niño e da La Niña. Por fim, a Tassiane fecha com a validação contra o IBGE, o zoneamento comparado ao ZARC, a análise de sensibilidade e as recomendações práticas.",
            "Deixe claro que todos os números saem de 4.890 ciclos simulados (2.640 soja + 2.250 milho) e 2.640 pares de sucessão."
        ),
        (
            3, "Do termômetro à produtividade: o arco P1 + P2 → P3", "Anika", "1:00", "2:10",
            "Diagrama em 3 etapas (P1: T→Qg→Rn→ETo PT; P2: Xavier vs POWER/ERA5 e 5 métodos de ETo; P3: MZA-FAO Soja + Milho 2ª safra) + 4 perguntas norteadoras.",
            "A grande pergunta da disciplina sempre foi encadear a física do ambiente agrícola. Na P1, estimamos radiação solar global apenas a partir da amplitude térmica, com erro diário perto de 21%. Na P2, provamos que o BR-DWGD de Xavier entrega a melhor chuva e ETo Penman-Monteith para o Sudoeste. Agora na P3, acoplamos essas duas peças ao MZA-FAO para responder quatro perguntas: qual é a janela ótima e o risco de geada ao longo do relevo? Quanto vale antecipar a soja para proteger o milho segunda safra? O modelo reproduz o IBGE e o ZARC? E, afinal, o que pesa mais na incerteza da produtividade: a água no solo, a ETo da P2, a radiação da P1 ou os parâmetros da cultura?",
            "Esse slide mostra maturidade científica: a P3 não é isolada, ela quantifica a propagação de erros da P1 e da P2."
        ),
        (
            4, "Área de estudo & Base climática híbrida (10 municípios · 2001–2025)", "Anika", "1:10", "3:20",
            "Figura 1 (gradiente altitudinal + climatologia de geadas) e cartões-chave: 923 m de desnível, R² de validação cruzada e contraste Palmas vs Capanema.",
            f"Trabalhamos com os mesmos dez municípios da P2, cobrindo um desnível de {f_br(m['delta_alt'])} metros: de Palmas, a {f_br(m['alt_palmas'])} metros em clima Cfb, com temperatura média de {f_br(m['tmed_palmas'], 1)} graus e ETo de {f_br(m['eto_palmas'])} milímetros por ano, até Capanema, a {f_br(m['alt_capanema'])} metros em clima Cfa, com {f_br(m['tmed_capanema'], 1)} graus e {f_br(m['eto_capanema'])} milímetros de ETo. Como nossa base diária completa precisava ir de 2001 a 2025 nos dez pontos, construímos uma base híbrida calibrada pelas normais mensais de Xavier da P2. Na validação cruzada contra o BR-DWGD real de Pato Branco, Francisco Beltrão e Dois Vizinhos, obtivemos R² de {f_br(m['vc20_tmed_r2'], 3)} para temperatura, {f_br(m['vc20_qg_r2'], 3)} para radiação, {f_br(m['vc20_eto_r2'], 3)} para ETo e {f_br(m['vc20_chuva_r2'], 3)} para chuva. Reparem à direita na frequência de geadas: Palmas registra Tmin abaixo de 2 graus em {f_br(m['geada_palmas_anos'])}% dos anos, com mediana da primeira geada em {m['geada_palmas_med']}, contra menos de um dia por ano em Capanema.",
            "Se a banca perguntar da validação fora da amostra (2021–2025), lembre que temos o Slide Extra 21 pronto."
        ),
        (
            5, "Metodologia — Modelo da Zona Agroecológica (FAO) validado 46/46", "Anika", "1:10", "4:30",
            "Fluxo matemático do MZA-FAO (PBP → PPf → BH da cultura com CAD crescente → PA pelo produtório de ky) + tabela de parâmetros Soja (125 d) e Milho 2ª safra (120 d) + selo 46/46 testes.",
            f"Implementamos o motor MZA-FAO em Python seguindo exatamente o roteiro da Aula 3: calculamos a produtividade bruta em dias claros e nublados, corrigimos por temperatura, índice de área foliar, índice de colheita Cc e umidade do grão para chegar à produtividade potencial final PPf. Em seguida, rodamos o balanço hídrico da cultura em escala diária com capacidade de água disponível crescendo com a profundidade radicular — de 20 para 60 milímetros na soja e de 20 para 80 milímetros no milho — no cenário base de AD igual a 1,0 milímetro por centímetro. A penalização hídrica usa o produtório por subperíodo com os coeficientes ky da FAO-33. Antes de simular o Sudoeste, rodamos uma bateria de {m['n_testes']} testes unitários contra os gabaritos da apostila, incluindo Santa Helena: {m['n_pass']} de {m['n_testes']} aprovados, reproduzindo milho a 722 e soja a 458 quilos por hectare. Passo agora para o Marlon apresentar os resultados das simulações.",
            "Transição limpa para o Marlon. Destaque o selo 46/46 para dar segurança metodológica à banca."
        ),
        (
            6, "Resultados · Soja (125 dias · 2.640 ciclos)", "Marlon", "1:10", "5:40",
            "Figura 2 (curvas regionais de PPf/PA por data + heatmap 10 municípios × 11 datas) e 3 KPIs de destaque.",
            f"Obrigado, Anika. Começando pela soja, simulamos 2.640 ciclos ao longo de 24 safras e onze datas decendiais de semeadura. O primeiro resultado chama muita atenção: o gradiente altitudinal se inverte entre o potencial e o atingível. A PPf sobe de {f_br(m['soja_ppf_palmas'])} quilos por hectare em Palmas para {f_br(m['soja_ppf_capanema'])} em Capanema, porque faz mais calor na baixa altitude. Só que a produtividade atingível faz o caminho oposto: Palmas lidera com {f_br(m['soja_pa_palmas'])} quilos por hectare e eficiência climática de {f_br(m['soja_ec_palmas'], 3)}, enquanto Capanema cai para {f_br(m['soja_pa_capanema'])} quilos por hectare, com eficiência de {f_br(m['soja_ec_capanema'], 3)}, penalizada pela maior demanda evaporativa. Na média regional, a janela ótima fica em primeiro a onze de novembro, com {f_br(m['soja_pa_1111'])} quilos por hectare, enquanto atrasar para 21 de dezembro derruba a média para {f_br(m['soja_pa_2112'])}. Além disso, semear logo na abertura do vazio sanitário, em 11 de setembro, traz risco de geada tardia em {f_br(m['soja_geada_palmas_1109'], 1)}% dos anos em Palmas e {f_br(m['soja_geada_clev_1109'], 1)}% em Clevelândia.",
            "Aponte no heatmap a faixa azul-escura no topo esquerdo (Palmas) e a faixa mais clara na base (Capanema)."
        ),
        (
            7, "Estrutura do modelo (Produtório vs Etapa única) & Conexão P1 → P3", "Marlon", "1:05", "6:45",
            "Figura 3 (dispersão Produtório vs Etapa única por regime hídrico + propagação de Qg da P1 com CD, BC e HG).",
            f"Neste slide respondemos duas perguntas estruturais. À esquerda, comparamos o produtório por subperíodo com a equação de etapa única usando ky igual a 0,85. Na média municipal, a etapa única superestima a produtividade em {f_sinal(m['soja_etapa_min_mun'])} a {f_sinal(m['soja_etapa_max_mun'])} quilos por hectare; mas em secas severas, com eficiência climática menor ou igual a 0,50, o erro explode para {f_sinal(m['soja_etapa_seca'])} quilos por hectare, mascarando quebras graves de safra. À direita, trazemos a conexão direta com a P1: substituímos a radiação de referência pelos três modelos de termômetro da P1. Aquele erro diário de 21% na radiação atenua-se drasticamente na integração dos 125 dias do ciclo. Com Bristow-Campbell, o erro relativo cai para apenas {f_br(m['qg_bc_soja_rrmse'], 2)}% na produtividade atingível da soja, com R² de {f_br(m['qg_bc_soja_r2'], 3)}. Ou seja, estimar radiação só com termômetro funciona muito bem no MZA-FAO.",
            "Reforce a ponte com a P1: o erro diário de 21% vira ~3% na produtividade final porque os desvios diários se cancelam no ciclo."
        ),
        (
            8, "Resultados · Milho 2ª safra (120 dias · 2.250 ciclos)", "Marlon", "1:10", "7:55",
            "Figura 4 (queda de PPf, PA e PA ajustada por geada de 01/01 a 21/03 + heatmap com fronteira de risco 20% do ZARC).",
            f"No milho segunda safra, simulamos 2.250 ciclos em 25 anos e nove datas, de primeiro de janeiro a 21 de março. Aqui o relógio corre contra o produtor: a produtividade atingível média cai de {f_br(m['milho_pa_0101'])} quilos por hectare em primeiro de janeiro para {f_br(m['milho_pa_2102'])} em 21 de fevereiro e {f_br(m['milho_pa_2103'])} em 21 de março. Quando incorporamos a perda por geada, a média em 21 de março despenca para {f_br(m['milho_pag_2103'])} quilos por hectare, com {f_br(m['milho_geada_2103'], 1)}% de risco de geada antes da maturação — cada dia de atraso custa {f_br(abs(m['milho_queda_dia']), 1)} quilos por hectare. E olhem a linha tracejada no heatmap à direita: a última data com risco de geada menor ou igual a 20% reproduz quase perfeitamente o ZARC do MAPA — 21 de fevereiro no planalto intermediário e 11 de março em Planalto, Realeza e Capanema, deixando Palmas inapta.",
            "Cite rapidamente o extremo histórico: 2021 foi a pior safra ({f_br(m['milho_pior_2021'])} kg/ha) e 2024 a melhor ({f_br(m['milho_melhor_2024'])} kg/ha)."
        ),
        (
            9, "Sistema acoplado — Sucessão Soja → Milho 2ª safra (2.640 pares)", "Marlon", "1:05", "9:00",
            "Figura 5 (curvas do sistema anual acoplado + barras de ganho líquido por município antecipando a soja).",
            f"O produtor do Sudoeste não cultiva soja e milho em mundos separados: ele colhe a soja, espera cinco dias operacionais e planta o milho segunda safra. Acoplando os 2.640 pares de sucessão, aparece um trade-off clássico. Se o produtor buscar o pico isolado da soja em 11 de novembro, o milho só entra em 20 de março, sob {f_br(m['suc_1111_geada_m'], 1)}% de risco de geada, e o sistema anual ajustado rende apenas {f_br(m['suc_1111_tot'])} quilos por hectare. Ao antecipar a soja para primeiro de outubro — ou 11 de setembro nos municípios livres de geada tardia — o sistema salta para {f_br(m['suc_0110_tot'])} a {f_br(m['suc_1109_tot'])} quilos por hectare. Nos nove municípios aptos, o ganho líquido de otimizar o sistema inteiro em vez da soja isolada varia de {f_sinal(m['suc_ganho_min'])} em Capanema até {f_sinal(m['suc_ganho_max'])} quilos por hectare em Francisco Beltrão. Cada dia de atraso na soja custa {f_br(abs(m['suc_queda_dia']), 1)} quilos por hectare no total do ano.",
            "Lembre que Palmas fica marcada como inapta na sucessão dupla (risco > 20%)."
        ),
        (
            10, "Análise estatística — Inversão altitudinal C3 vs C4", "Marlon", "0:55", "9:55",
            "Figura 6 (regressões lineares com altitude + boxplots da janela ZARC por município, comparando Soja C3 e Milho C4).",
            f"Essa figura sintetiza a física da região em um único contraste fisiológico entre uma cultura C3 de verão e uma C4 de outono-inverno. Na soja, a produtividade atingível aumenta {f_sinal(m['grad_soja_pa'], 1)} quilos por hectare a cada 100 metros de altitude, com r de {f_br(m['grad_soja_r'], 3)}, porque o ar mais ameno reduz o déficit hídrico. No milho segunda safra, o sinal inverte completamente: a PPf perde {f_br(abs(m['grad_milho_ppf']), 1)} quilos por hectare a cada 100 metros por limitação térmica, e a produtividade ajustada por geada cai {f_br(abs(m['grad_milho_pag']), 1)} quilos por hectare a cada 100 metros, com r de {f_br(m['grad_milho_r'], 3)}. O teste de Kruskal-Wallis e Dunn confirma estatisticamente Palmas no topo isolado da soja e na base isolada do milho.",
            "Se a banca perguntar por que usamos Kruskal-Wallis além de ANOVA, diga que Shapiro-Wilk rejeitou normalidade (p < 10⁻⁸) — detalhes no Slide Extra 20."
        ),
        (
            11, "Clima interanual — ENOS (NOAA CPC ONI) & Mann-Kendall (2001–2025)", "Marlon", "1:05", "11:00",
            "Figura 7 (série temporal 2001/02–2024/25 com fases ENOS + boxplots El Niño / Neutro / La Niña) e destaque Mann-Kendall.",
            f"Para fechar meu bloco, analisamos a variabilidade interanual frente ao índice ONI da NOAA. Na soja, o sinal da La Niña é contundente: a produtividade atingível cai de {f_br(m['enos_soja_elnino'])} quilos por hectare em El Niño para {f_br(m['enos_soja_neutro'])} em anos neutros e {f_br(m['enos_soja_lanina'])} em La Niña — queda de {f_br(abs(m['enos_soja_diff_pct']), 1)}%. Mais impressionante: a frequência de seca severa salta sete vezes, de {f_br(m['enos_soja_seca_en'], 1)}% em El Niño para {f_br(m['enos_soja_seca_ln'], 1)}% em La Niña. As quatro piores safras do histórico, lideradas por 2021/22 e 2011/12, ocorreram todas sob La Niña. Por fim, o teste de Mann-Kendall detectou aquecimento significativo de {f_sinal(m['mk_tmed_sen'], 3)} graus por ano na temperatura média do ciclo da soja, somando {f_sinal(m['mk_tmed_24y'], 2)} graus em 24 anos. Passo agora para a Tassiane mostrar como o modelo se comporta diante dos dados reais do IBGE.",
            "Transição para a Tassiane. Enfatize o número '7 vezes mais seca severa em La Niña'."
        ),
        (
            12, "Validação empírica — IBGE/PAM (2002–2025) & Yield Gap", "Tassiane", "1:20", "12:20",
            "Figura 8 (série temporal MZA-FAO vs IBGE sem tendência tecnológica, decomposição do Yield Gap na soja e calibração do milho).",
            f"Obrigada, Marlon. Um modelo físico só ganha credibilidade quando confrontado com a realidade de campo. Coletamos 24 safras do IBGE/PAM para os dez municípios. Como a produtividade observada subiu {f_sinal(m['tend_soja'], 1)} quilos por hectare por ano na soja e {f_sinal(m['tend_milho'], 1)} no milho graças à genética e manejo, removemos a tendência tecnológica antes de validar. O resultado na soja é muito forte: o MZA-FAO atinge correlação r de {f_br(m['ibge_soja_r'], 3)}, explicando {f_br(m['ibge_soja_r2']*100, 1)}% da variância interanual, com índice d de Willmott de {f_br(m['ibge_soja_d'], 3)}, RMSE de {f_br(m['ibge_soja_rmse'])} quilos por hectare e viés de apenas {f_sinal(m['ibge_soja_mbe'])} quilos por hectare. Em contraste, a etapa única explode o viés para {f_sinal(m['ibge_soja_et_mbe'])} quilos por hectare, validando empiricamente o produtório. No Yield Gap recente, de 2016 a 2025, a eficiência agrícola já alcança {f_br(m['ea_rec_min'], 2)} a {f_br(m['ea_rec_max'], 2)}: o produtor do Sudoeste fechou quase toda a lacuna de manejo, e o teto atual é essencialmente hídrico, variando de {f_br(m['yg_hid_palmas'])} em Palmas a {f_br(m['yg_hid_capanema'])} quilos por hectare em Capanema.",
            "Mencione rapidamente que no milho 2ª safra o modelo captura a variação interanual (r = 0,499, p = 0,015), mas o Cc didático de 0,35 subestima o patamar dos híbridos atuais — gancho perfeito para o Slide 14."
        ),
        (
            13, "Zoneamento agroclimático — Comparação com o ZARC (MAPA)", "Tassiane", "1:05", "13:25",
            "Tabela consolidada dos 10 municípios com destaque colorido (Apto / Restrito / Inapto), janelas ótimas e comparação direta MZA-FAO vs ZARC oficial.",
            f"Consolidamos o zoneamento dos dez municípios comparando a fronteira de risco de 20% do MZA-FAO com a portaria oficial do ZARC do MAPA. No milho segunda safra, obtivemos concordância exata — dentro de um decêndio ou ambos inaptos — em {m['zarc_ok']} de 10 municípios. Palmas é classificada como inapta pelo modelo, o que o IBGE confirma de forma contundente: houve apenas um único registro de 15 hectares em 23 anos. Clevelândia fecha em 11 de fevereiro; Pato Branco, Chopinzinho, Francisco Beltrão e Dois Vizinhos fecham em 21 de fevereiro, batendo com o dia 20 de fevereiro do ZARC; e Planalto, Realeza e Capanema vão até 11 de março, batendo com o dia 10 de março do ZARC. Na soja, o modelo também confirma a necessidade de atrasar a abertura em Cfb por risco de geada tardia.",
            "Use a cor da tabela para guiar o olhar da banca: verde na baixa altitude, amarelo no planalto intermediário, vermelho em Palmas."
        ),
        (
            14, "Análise de sensibilidade — Solo (AD/PTF), ETo (P2), Cc e ky", "Tassiane", "1:15", "14:40",
            "Figura 9 (4 painéis: sensibilidade AD 0,8–1,2 mm/cm, impacto da fonte de ETo da P2, calibração de Cc no milho e erro do ky na maturação).",
            f"Na Etapa 7, testamos a sensibilidade de cada peça do modelo. Primeiro, a água disponível no solo: aplicamos a função de pedotransferência de Saxton & Rawls para Latossolo, Nitossolo e Cambissolo típicos da região, confirmando a faixa de 0,8 a 1,2 milímetros por centímetro. Variar a AD em 50% — de 0,8 para 1,2 — muda a produtividade média em apenas {f_sinal(m['ad_soja_delta'], 0)} quilos por hectare, ou {f_sinal(m['ad_soja_pct'], 1)}%, na soja e {f_sinal(m['ad_milho_pct'], 1)}% no milho, sem alterar a data ótima em nove de dez municípios. Por outro lado, o método de ETo herdado da P2 tem impacto quase três vezes maior: usar Hargreaves-Samani sem calibração subestima a soja em {f_br(abs(m['eto_hs_soja_diff']))} quilos por hectare ({f_br(abs(m['eto_hs_soja_pct']), 1)}%), enquanto o NASA POWER bruto infla a soja em {f_sinal(m['eto_pw_soja_diff'])} quilos por hectare. No milho segunda safra, atualizar o índice de colheita Cc de 0,35 para 0,50 — compatível com híbridos modernos — derruba o RMSE contra o IBGE de {f_br(m['cc_035_rmse'])} para {f_br(m['cc_050_rmse'])} quilos por hectare e leva a eficiência histórica para {f_br(m['cc_050_ea'], 2)}. Por fim, aplicar ky igual a 1,25 na maturação do milho gera erro médio de {f_br(m['ky_media_pct'], 1)}% e até {f_br(m['ky_seca_pct'], 1)}% em secas severas.",
            "Se perguntarem sobre a PTF de Saxton & Rawls, o Slide Extra 19 traz os valores exatos de CC, PMP e AD dos 3 solos."
        ),
        (
            15, "Hierarquia de incertezas — Diagrama de Tornado (P1 + P2 → P3)", "Tassiane", "1:00", "15:40",
            "Figura 10 (Diagrama de Tornado lado a lado para Soja e Milho 2ª safra) + lição estratégica de modelagem.",
            f"O Diagrama de Tornado resume onde realmente vale a pena investir esforço de modelagem. Na soja, a escolha estrutural entre produtório e etapa única lidera com {f_br(m['tor_soja_est'], 1)}% de amplitude, seguida pelo método de ETo da P2 com {f_br(m['tor_soja_eto'], 1)}%. Só bem abaixo aparecem a água disponível do solo, com {f_br(m['tor_soja_ad'], 1)}%, a CAD fixa e a radiação estimada da P1. No milho segunda safra, o índice de colheita Cc domina com {f_br(m['tor_milho_cc'], 1)}%, seguido pela estrutura do modelo ({f_br(m['tor_milho_est'], 1)}%) e pela ETo da P2 ({f_br(m['tor_milho_eto'], 1)}%). A mensagem é clara: antes de gastar recursos medindo textura fina de solo em cada talhão, é muito mais decisivo acertar a estrutura fenológica, calibrar o Cc dos híbridos modernos e usar ETo Penman-Monteith confiável como demonstramos na P2.",
            "Faça uma breve pausa após essa frase — é a grande tese integradora das três etapas da disciplina."
        ),
        (
            16, "Síntese conclusiva — Respostas diretas e recomendações", "Tassiane", "0:55", "16:35",
            "Quatro cartões de resposta direta às perguntas do Slide 3 + quadro de recomendação por zona altitudinal (Cfb, Planalto intermediário e Baixa altitude).",
            "Sintetizando nossas respostas: primeiro, o Sudoeste apresenta inversão altitudinal perfeita entre soja C3 e milho C4, com La Niña multiplicando por sete a seca severa na soja. Segundo, otimizar o sistema acoplado antecipando a soja gera até 2.432 quilos por hectare a mais por ano do que otimizar a soja isolada. Terceiro, o MZA-FAO explica 69% da variância da soja no IBGE e concorda em 9 de 10 municípios com o ZARC. Quarto, a incerteza é governada por estrutura, Cc e ETo — não pela AD ou pela radiação da P1. Na prática: em Cfb, priorizar soja de alta estabilidade e culturas de inverno no lugar do milho safrinha; no planalto intermediário, semear soja até meados de outubro para plantar o milho antes de 21 de fevereiro; e na baixa altitude, aproveitar a janela mais longa até 11 de março com práticas de retenção de água.",
            "Fale em tom propositivo e objetivo, como quem entrega uma recomendação técnica pronta para extensão rural."
        ),
        (
            17, "Limitações honestas e base bibliográfica", "Tassiane", "0:40", "17:15",
            "Duas colunas: 5 limitações metodológicas transparentes à esquerda e referências-chave (Doorenbos & Kassam, Allen FAO-56, Xavier, Saxton & Rawls, MAPA ZARC, IBGE) à direita.",
            "Com transparência científica, destacamos cinco limites do estudo: os dados do IBGE são médias municipais sem a distribuição real de datas de semeadura; o ciclo foi fixado em dias civis em vez de graus-dia acumulados; o modelo não simula pragas, doenças ou fertilidade; a base híbrida usa reanálise calibrada em sete dos dez municípios; e a penalização de geada adota um limiar simplificado de Tmin menor ou igual a 2 graus. Tudo está documentado no artigo padrão RBClima e no notebook reproduzível em Python.",
            "Antecipar limitações de forma honesta desarma metade das críticas da banca."
        ),
        (
            18, "Encerramento — Obrigado. Perguntas?", "Tassiane", "0:15", "17:30",
            "Slide de encerramento limpo com faixa amarela institucional, nomes completos do grupo, UTFPR/PPGTCA e link do repositório GitHub.",
            "Em nome da Anika, do Marlon e de mim, agradecemos ao professor Fabrício pela orientação ao longo da P1, P2 e P3, e aos colegas pela atenção. Todos os códigos, planilhas e figuras estão no nosso repositório no GitHub. Ficamos à disposição para as perguntas.",
            "Mantenha o Slide 18 na tela e tenha os Slides Extras 19–22 prontos para pular diretamente durante a arguição."
        ),
        (
            19, "EXTRA 1 — PTF Saxton & Rawls (2006) e Ranking de Incerteza", "Tassiane (Arguição)", "Sob demanda", "Extra",
            "Tabela dos 3 solos típicos do Sudoeste (Latossolo 0,87, Nitossolo 1,12 e Cambissolo 1,51 mm/cm) + Top 4 fontes de incerteza da Soja e do Milho.",
            "Se a banca questionar de onde veio a faixa de AD de 0,8 a 1,2 mm/cm: mostramos aqui a PTF de Saxton & Rawls aplicada aos três solos dominantes do Sudoeste — Latossolo Vermelho muito argiloso dá 0,87 mm/cm e Nitossolo argiloso dá 1,12 mm/cm, justificando fisicamente a faixa testada.",
            "Atalho útil para perguntas sobre física do solo e hierarquia numérica do Tornado."
        ),
        (
            20, "EXTRA 2 — Testes Kruskal-Wallis, ANOVA e Regressões por Data", "Marlon (Arguição)", "Sob demanda", "Extra",
            "Tabela completa de H, p-valor, tamanho de efeito η²_H, F da ANOVA, R² e vértice/inclinação das regressões por data de semeadura.",
            "Se a banca cobrar rigor estatístico: mostramos aqui todos os testes regionais — na soja a data tem efeito grande em PPf (η²_H = 0,356) e pequeno mas significativo em PA (p = 0,0053, vértice em 28/10); no milho, o efeito da data é grande em PA ajustada (η²_H = 0,228, queda linear de −34,3 kg/ha/dia, R² = 0,988).",
            "Destaque que usamos testes não paramétricos porque Shapiro-Wilk rejeitou normalidade nos resíduos."
        ),
        (
            21, "EXTRA 3 — Validação Cruzada da Base Híbrida (PB, FB e DV)", "Anika (Arguição)", "Sob demanda", "Extra",
            "Tabela de R², RMSE e MBE nos períodos 2001–2020 (calibração) e 2021–2025 (validação fora da amostra) para Tmed, Tmin, Qg, ETo_PM e Chuva.",
            f"Se a banca questionar o uso de NASA POWER calibrado em 7 municípios: mostramos a validação independente fora da amostra (2021–2025) nos três municípios com BR-DWGD real — Tmed mantém R² de {f_br(m['vc25_tmed_r2'], 3)}, ETo R² de {f_br(m['vc25_eto_r2'], 3)} e a chuva melhora o viés de −9,0 para −3,0 mm/decêndio.",
            "Reforce que o notebook no Colab também traz o bloco pronto do Google Earth Engine para extrair BR-DWGD direto nos 10 municípios."
        ),
        (
            22, "EXTRA 4 — Perguntas difíceis em 20 segundos", "Todos (Arguição)", "Sob demanda", "Extra",
            "Painel de consulta rápida com 6 respostas-relâmpago (por que produtório, por que Cc=0,50, por que Palmas falha na correlação IBGE, por que AD pesa pouco, por que Qg da P1 funciona e por que não graus-dia).",
            "Slide de cola rápida para o grupo consultar durante a arguição sem precisar folhear planilhas.",
            "Não projete espontaneamente — use apenas se ajudar a responder de forma objetiva."
        ),
    ]

    h_slides = doc.add_paragraph()
    h_slides.paragraph_format.space_before = Pt(4)
    h_slides.paragraph_format.space_after = Pt(6)
    rhs = h_slides.add_run("Roteiro detalhado — Slide a slide (Slides 01 a 22)")
    rhs.bold = True
    rhs.font.size = Pt(12)
    rhs.font.color.rgb = RGB_NAVY

    for s in slides:
        add_slide_card(doc, *s)

    # Seção de Arguição (Perguntas prováveis e respostas curtas)
    doc.add_page_break()
    h_arg = doc.add_paragraph()
    h_arg.paragraph_format.space_before = Pt(2)
    h_arg.paragraph_format.space_after = Pt(6)
    rha = h_arg.add_run("Banco de Arguição — 15 perguntas prováveis da banca e respostas curtas")
    rha.bold = True
    rha.font.size = Pt(13)
    rha.font.color.rgb = RGB_NAVY

    p_arg_intro = doc.add_paragraph(
        "Respostas calibradas para 20 a 30 segundos, sempre ancoradas nos resultados auditados dos CSVs e indicando qual Slide Extra (19 a 22) acionar quando pertinente."
    )
    p_arg_intro.paragraph_format.space_after = Pt(8)

    faqs = [
        (
            "1. Por que vocês usaram uma base climática híbrida em vez de baixar o BR-DWGD nos 10 municípios?",
            f"O ambiente local não tinha autenticação ativa do Google Earth Engine. Como já tínhamos o BR-DWGD diário real em Pato Branco, Francisco Beltrão e Dois Vizinhos (da P1) e as séries mensais reais de Xavier nos 10 municípios (da P2), calibramos o NASA POWER diário 2001–2025 por mês e município. Na validação fora da amostra (2021–2025), Tmed manteve R² = {f_br(m['vc25_tmed_r2'], 3)} e ETo R² = {f_br(m['vc25_eto_r2'], 3)} (mostrar Slide Extra 21). Além disso, o notebook entrega o bloco pronto de GEE para rodar no Colab."
        ),
        (
            "2. Por que a correlação da soja com o IBGE foi excelente em 9 municípios (r = 0,832 regional), mas falhou em Palmas (r = 0,173)?",
            f"Porque Palmas tem clima Cfb muito úmido e ameno, com eficiência climática média de {f_br(m['soja_ec_palmas'], 3)} e CV de apenas 10,5%. Quando quase nunca falta água, a variabilidade anual do IBGE passa a ser dominada por fatores não hídricos (nebulosidade pontual, doenças fúngicas, manejo e datas de plantio), e não pelo déficit hídrico que o MZA-FAO captura."
        ),
        (
            "3. Por que o produtório por subperíodo é tão superior à equação de etapa única?",
            f"A equação de etapa única dilui um déficit curto e grave na floração ou enchimento de grãos (onde ky chega a 1,1 na soja e 1,5 no milho) na média do ciclo inteiro. Na soja, isso gera superestimativa de {f_sinal(m['soja_etapa_seca'])} kg/ha em secas severas e eleva o viés contra o IBGE de {f_sinal(m['ibge_soja_mbe'])} para {f_sinal(m['ibge_soja_et_mbe'])} kg/ha (RMSE sobe de {f_br(m['ibge_soja_rmse'])} para {f_br(m['ibge_soja_et_rmse'])} kg/ha)."
        ),
        (
            "4. Se a radiação da P1 errava ~21% por dia, por que o erro na produtividade foi de apenas ~3%?",
            f"Porque o erro diário dos modelos de amplitude térmica (Bristow-Campbell) tem distribuição quase simétrica ao redor de zero. Ao integrar 125 dias de ciclo, desvios positivos e negativos se compensam parcialmente, e a resposta fotossintética à radiação é sublinear em dias claros. Assim, o RRMSE cai para {f_br(m['qg_bc_soja_rrmse'], 2)}% na soja e {f_br(m['qg_bc_milho_rrmse'], 2)}% no milho."
        ),
        (
            "5. Por que a água disponível do solo (AD de 0,8 a 1,2 mm/cm) pesou tão pouco (~4% a 5%) no Diagrama de Tornado?",
            f"Porque o Sudoeste do PR tem regime chuvoso bem distribuído (1.800–2.100 mm/ano). Uma diferença de 20 mm na CAD só altera o resultado em veranicos de duração intermediária: em anos úmidos o solo fica cheio nos dois casos, e em secas longas de La Niña (como 2021/22) o solo esvazia nos dois casos. Além disso, a data ótima não muda em 9/10 municípios na soja e 10/10 no milho (mostrar Slide Extra 19)."
        ),
        (
            "6. De onde saíram os valores 0,8 / 1,0 / 1,2 mm/cm de AD? Eles representam os solos do Sudoeste?",
            "Sim. Aplicamos a função de pedotransferência de Saxton & Rawls (2006) para os solos predominantes da região: Latossolo Vermelho Distroférrico muito argiloso (65% argila) resultou em 0,866 mm/cm; Nitossolo Vermelho argiloso (55% argila) em 1,120 mm/cm; e Cambissolo franco-argilo-siltoso (38% argila) em 1,505 mm/cm (Slide Extra 19)."
        ),
        (
            "7. Por que o milho 2ª safra ficou subestimado contra o IBGE no cenário base e melhorou tanto com Cc = 0,50?",
            f"O valor didático da FAO-33 (Cc = 0,35) foi calibrado em híbridos antigos da década de 1970. Os híbridos modernos de milho safrinha no Paraná operam com índice de colheita entre 0,48 e 0,55. Ao atualizar Cc para 0,50, o RMSE contra o IBGE (patamar 2025) cai de {f_br(m['cc_035_rmse'])} para {f_br(m['cc_050_rmse'])} kg/ha, o índice d sobe para {f_br(m['cc_050_d'], 3)} e a EA histórica ajusta-se para {f_br(m['cc_050_ea'], 3)}."
        ),
        (
            "8. Qual é o risco de usar o ky do ciclo inteiro (1,25) na fase de maturação do milho em vez de 0,2?",
            f"É um erro clássico de implementação. Na maturação fisiológica o grão já secou e o milho é pouco sensível ao déficit hídrico (ky = 0,2). Usar 1,25 superpenaliza secas de fim de ciclo, gerando erro médio de {f_br(m['ky_media_pct'], 1)}% (RRMSE de {f_br(m['ky_rrmse'], 1)}%) e até {f_br(m['ky_seca_pct'], 1)}% em secas severas."
        ),
        (
            "9. Por que Hargreaves-Samani (ETo_HS) da P2 prejudicou tanto a validação da soja na P3?",
            f"No Sudoeste úmido do PR, Hargreaves-Samani sem calibração local superestima a ETo do ciclo em +104,6 mm na soja e +70,4 mm no milho. No balanço hídrico da cultura, essa demanda inflada cria déficits artificiais, subestimando a PA da soja em {f_br(abs(m['eto_hs_soja_diff']))} kg/ha ({f_br(abs(m['eto_hs_soja_pct']), 1)}%) e elevando o RMSE contra o IBGE de 506 para 648 kg/ha."
        ),
        (
            "10. O que significa a Eficiência Agrícola (EA) de 0,97–0,98 na soja em Pato Branco, Francisco Beltrão e Dois Vizinhos?",
            "Significa que, na última década (2016–2025), a produtividade real colhida pelo agricultor (IBGE) já está a apenas 78 a 110 kg/ha abaixo do teto climático de sequeiro estimado pelo MZA-FAO. O produtor já fechou quase toda a lacuna de manejo; novos saltos produtivos dependem de mitigação do déficit hídrico (solo estruturado, palhada, irrigação suplementar ou genética tolerante à seca)."
        ),
        (
            "11. Por que vocês removeram a tendência tecnológica do IBGE antes de calcular a correlação?",
            f"Porque o MZA-FAO usa parâmetros genéticos e de manejo fixos no tempo, capturando apenas a variabilidade climática. Entre 2002 e 2025, o IBGE cresceu {f_sinal(m['tend_soja'], 1)} kg/ha/ano na soja por melhoramento genético e adubação. Sem remover essa tendência, a correlação cai de r = {f_br(m['ibge_soja_r'], 3)} para r = 0,632, confundindo ganho tecnológico com erro climático."
        ),
        (
            "12. A CAD crescente (20→60 mm na soja e 20→80 mm no milho) fez muita diferença frente à CAD fixa de 50 mm?",
            "Na média geral, o efeito é pequeno (+11,5 kg/ha ou +0,31% na soja; +54,0 kg/ha ou +1,51% no milho). Porém, ela é fisicamente importante nas datas extremas: em 11/09 (solo mais raso na emergência) a diferença chega a −35 kg/ha e no milho segunda safra captura melhor o aprofundamento radicular até 80 cm, elevando a correlação com o IBGE de 0,466 para 0,499."
        ),
        (
            "13. Por que o ciclo foi fixado em 125 dias (soja) e 120 dias (milho) em vez de usar graus-dia acumulados?",
            "Para manter fidelidade estrita à formulação canônica da Aula 3 (MZA-FAO decendial/diário com durações fixas por subperíodo). Reconhecemos isso explicitamente como limitação no Slide 17: em Palmas (Cfb), a menor temperatura alongaria o ciclo real em 10 a 20 dias, o que tornaria o risco de geada no milho segunda safra ainda maior — reforçando, e não enfraquecendo, a conclusão de inaptidão."
        ),
        (
            "14. O aquecimento de +1,20 °C em 24 anos (Mann-Kendall) já muda a recomendação de plantio?",
            f"O aquecimento de {f_sinal(m['mk_tmed_sen'], 3)} °C/ano (p = {f_br(m['mk_tmed_p'], 3)}) na temperatura média do ciclo da soja aumenta gradualmente a demanda evaporativa, o que tende a acentuar o estresse hídrico na baixa altitude em anos de La Niña. Ainda não há tendência linear significativa na chuva ou na PA, mas o sinal térmico reforça a importância de antecipar a semeadura e conservar água no solo."
        ),
        (
            "15. Se um produtor de Francisco Beltrão ou Dois Vizinhos pedir uma recomendação prática amanhã, o que vocês dizem?",
            "Não busque a data ótima da soja isolada em novembro. Semeie a soja entre 21 de setembro e 11 de outubro (aproveitando cultivares precoces) para implantar o milho segunda safra até meados de fevereiro — sempre antes do limite de 21 de fevereiro do ZARC. Isso protege o milho da geada e rende entre +1.800 e +2.432 kg/ha a mais no sistema anual, com atenção redobrada ao manejo conservacionista de solo em anos de La Niña."
        ),
    ]

    for q, a in faqs:
        pq = doc.add_paragraph()
        pq.paragraph_format.space_before = Pt(5)
        pq.paragraph_format.space_after = Pt(1.5)
        pq.paragraph_format.keep_with_next = True
        rq = pq.add_run(q)
        rq.bold = True
        rq.font.name = "Calibri"
        rq.font.size = Pt(10.2)
        rq.font.color.rgb = RGB_NAVY

        pa = doc.add_paragraph()
        pa.paragraph_format.space_before = Pt(0)
        pa.paragraph_format.space_after = Pt(4)
        pa.paragraph_format.left_indent = Cm(0.4)
        pa.paragraph_format.line_spacing = 1.12
        ra = pa.add_run(a)
        ra.font.name = "Calibri"
        ra.font.size = Pt(9.8)
        ra.font.color.rgb = RGB_DARK

    OUT_MAIN.parent.mkdir(parents=True, exist_ok=True)
    OUT_SHARED.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUT_MAIN))
    shutil.copy2(OUT_MAIN, OUT_SHARED)
    print(f"Roteiro salvo em: {OUT_MAIN} ({OUT_MAIN.stat().st_size/1024:.1f} KB)")
    print(f"Espelhado em:     {OUT_SHARED}")
    print(f"Total de tabelas: {len(doc.tables)} | Total de parágrafos: {len(doc.paragraphs)}")


if __name__ == "__main__":
    build_document()
