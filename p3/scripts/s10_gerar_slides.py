# -*- coding: utf-8 -*-
r"""
Sessão 10 — Geração da Apresentação Visual P3 (Padrão Limpo / UTFPR-PPGTCA / TCA17)
Gera:
  - ctx/p3/entregaveis/P3_Sudoeste_PR_visual.pptx
  - C:\Users\TASSI\OpenBot\Shared\P3\P3_Sudoeste_PR_visual.pptx
Todos os números são carregados diretamente dos CSVs em ctx/p3/resultados/.
"""

import os
import shutil
import pandas as pd
import numpy as np
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

BASE_DIR = r"C:\Users\TASSI\OpenBot\Agents\agent-4018fb40-d616-4c67-9abe-3ec6d98b0329\ctx\p3"
RES_DIR = os.path.join(BASE_DIR, "resultados")
FIG_DIR = os.path.join(BASE_DIR, "figuras")
ASSET_DIR = os.path.join(BASE_DIR, "assets")
OUT_LOCAL = os.path.join(BASE_DIR, "entregaveis", "P3_Sudoeste_PR_visual.pptx")
OUT_SHARED = r"C:\Users\TASSI\OpenBot\Shared\P3\P3_Sudoeste_PR_visual.pptx"

LOGO_UTFPR = os.path.join(ASSET_DIR, "logo_utfpr.png")
LOGO_PPGTCA = os.path.join(ASSET_DIR, "logo_ppgtca.png")

# Paleta oficial (padrão P2 / UTFPR-PPGTCA)
C_BG       = RGBColor(0xFF, 0xFF, 0xFF)
C_YELLOW   = RGBColor(0xFF, 0xCC, 0x00)
C_NAVY     = RGBColor(0x1F, 0x4E, 0x79)
C_BLUE     = RGBColor(0x2E, 0x86, 0xC1)
C_BLUE_BG  = RGBColor(0xE8, 0xF0, 0xF8)
C_ORANGE   = RGBColor(0xD3, 0x54, 0x00)
C_ORNG_BG  = RGBColor(0xFD, 0xF2, 0xE9)
C_GREEN    = RGBColor(0x1E, 0x84, 0x49)
C_GRN_BG   = RGBColor(0xE9, 0xF7, 0xEF)
C_RED      = RGBColor(0xC0, 0x39, 0x2B)
C_RED_BG   = RGBColor(0xFD, 0xED, 0xEC)
C_PURPLE   = RGBColor(0x70, 0x30, 0xA0)
C_PURP_BG  = RGBColor(0xF4, 0xEC, 0xF7)
C_DARK     = RGBColor(0x1A, 0x1A, 0x1A)
C_GRAY     = RGBColor(0x40, 0x40, 0x40)
C_MUTED    = RGBColor(0x7F, 0x7F, 0x7F)
C_BORDER   = RGBColor(0xD5, 0xDB, 0xE3)
C_LIGHT_BG = RGBColor(0xF7, 0xF9, 0xFB)
C_WHITE    = RGBColor(0xFF, 0xFF, 0xFF)
C_SUB_INV  = RGBColor(0xBF, 0xD3, 0xE6)

FONT_NAME = "Calibri"


def fmt_br(val, dec=0):
    if pd.isna(val):
        return "—"
    if dec == 0:
        return f"{val:,.0f}".replace(",", ".")
    return f"{val:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def load_data():
    d = {}
    d["clima"] = pd.read_csv(os.path.join(RES_DIR, "resumo_clima_10_municipios.csv"))
    d["val_clima"] = pd.read_csv(os.path.join(RES_DIR, "validacao_base_climatica.csv"))
    d["val_mza"] = pd.read_csv(os.path.join(RES_DIR, "validacao_unitaria_mza_fao.csv"))
    d["soja_mun"] = pd.read_csv(os.path.join(RES_DIR, "soja_resumo_municipios.csv"))
    d["soja_data"] = pd.read_csv(os.path.join(RES_DIR, "soja_resumo_por_data_regional.csv"))
    d["soja_met"] = pd.read_csv(os.path.join(RES_DIR, "soja_comparacao_metodos_por_regime.csv"))
    d["soja_qg"] = pd.read_csv(os.path.join(RES_DIR, "soja_propagacao_qg_p1_resumo.csv"))
    d["milho_mun"] = pd.read_csv(os.path.join(RES_DIR, "milho2_resumo_municipios.csv"))
    d["milho_data"] = pd.read_csv(os.path.join(RES_DIR, "milho2_resumo_por_data_regional.csv"))
    d["geada"] = pd.read_csv(os.path.join(RES_DIR, "climatologia_geadas_10_municipios.csv"))
    d["suc_reg"] = pd.read_csv(os.path.join(RES_DIR, "sucessao_resumo_regional.csv"))
    d["suc_mun"] = pd.read_csv(os.path.join(RES_DIR, "sucessao_resumo_municipios.csv"))
    d["grad"] = pd.read_csv(os.path.join(RES_DIR, "estatistica_gradiente_altitude.csv"))
    d["test_data"] = pd.read_csv(os.path.join(RES_DIR, "estatistica_testes_por_data.csv"))
    d["reg_data"] = pd.read_csv(os.path.join(RES_DIR, "estatistica_regressoes_datas_otimas.csv"))
    d["enos_res"] = pd.read_csv(os.path.join(RES_DIR, "enos_resumo_fases.csv"))
    d["mk"] = pd.read_csv(os.path.join(RES_DIR, "estatistica_tendencias_mann_kendall.csv"))
    d["ibge_met"] = pd.read_csv(os.path.join(RES_DIR, "validacao_ibge_metricas_globais.csv"))
    d["ibge_ea"] = pd.read_csv(os.path.join(RES_DIR, "validacao_ibge_ea_yield_gap_municipios.csv"))
    d["zarc"] = pd.read_csv(os.path.join(RES_DIR, "zoneamento_municipal_consolidado_zarc.csv"))
    d["ptf"] = pd.read_csv(os.path.join(RES_DIR, "sensibilidade_ptf_saxton_rawls.csv"))
    d["sens_ad"] = pd.read_csv(os.path.join(RES_DIR, "sensibilidade_ad_cad_regional.csv"))
    d["sens_cc"] = pd.read_csv(os.path.join(RES_DIR, "sensibilidade_cc_milho2.csv"))
    d["sens_ky"] = pd.read_csv(os.path.join(RES_DIR, "sensibilidade_ky_maturacao_milho_resumo.csv"))
    d["sens_eto"] = pd.read_csv(os.path.join(RES_DIR, "sensibilidade_eto_regional.csv"))
    d["sens_qg"] = pd.read_csv(os.path.join(RES_DIR, "sensibilidade_qg_p1_unificada.csv"))
    d["tornado"] = pd.read_csv(os.path.join(RES_DIR, "sensibilidade_ranking_incerteza.csv"))
    return d


def set_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, x, y, w, h, fill_color, line_color=None, line_pt=1.0, rounded=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill_color
    if line_color is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line_color
        sh.line.width = Pt(line_pt)
    if rounded and hasattr(sh, "adjustments") and len(sh.adjustments) > 0:
        sh.adjustments[0] = 0.06
    return sh


def add_text(slide, x, y, w, h, text, size=14, bold=False, color=C_DARK,
             align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, italic=False, line_spacing=1.15):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    lines = text.split("\n")
    for idx, line in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        r = p.add_run()
        r.text = line
        r.font.name = FONT_NAME
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = color
    return tb


def add_bullets(slide, x, y, w, h, items, size=13, color=C_DARK, bold_prefix=True, space_after=6):
    """items: list of str or tuple (prefix, body)"""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.15
        if isinstance(item, tuple):
            pref, body = item
            r0 = p.add_run()
            r0.text = "▪ " + pref + " "
            r0.font.name = FONT_NAME
            r0.font.size = Pt(size)
            r0.font.bold = True
            r0.font.color.rgb = C_NAVY
            r1 = p.add_run()
            r1.text = body
            r1.font.name = FONT_NAME
            r1.font.size = Pt(size)
            r1.font.bold = False
            r1.font.color.rgb = color
        else:
            r = p.add_run()
            r.text = "▪ " + item
            r.font.name = FONT_NAME
            r.font.size = Pt(size)
            r.font.color.rgb = color
    return tb


def add_picture_fit(slide, img_path, box_x, box_y, box_w, box_h, frame=True):
    if frame:
        add_rect(slide, box_x, box_y, box_w, box_h, C_WHITE, line_color=C_BORDER, line_pt=0.75, rounded=False)
    pad = 0.06 if frame else 0.0
    inner_w = box_w - 2 * pad
    inner_h = box_h - 2 * pad
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = iw / ih
    if inner_w / inner_h > ratio:
        ph = inner_h
        pw = ph * ratio
    else:
        pw = inner_w
        ph = pw / ratio
    px = box_x + (box_w - pw) / 2.0
    py = box_y + (box_h - ph) / 2.0
    return slide.shapes.add_picture(img_path, Inches(px), Inches(py), width=Inches(pw), height=Inches(ph))


def add_chrome(slide, kicker, title, slide_num, extra=False):
    set_bg(slide, C_BG)
    # Barra vertical amarela UTFPR (ou roxa se Extra)
    bar_color = C_PURPLE if extra else C_YELLOW
    add_rect(slide, 0.40, 0.34, 0.14, 0.72, bar_color)
    # Kicker + Título
    add_text(slide, 0.65, 0.24, 11.40, 0.28, kicker.upper(),
             size=10.5, bold=True, color=C_PURPLE if extra else C_MUTED)
    add_text(slide, 0.65, 0.48, 11.50, 0.62, title,
             size=26, bold=True, color=C_DARK)
    # Selo PPGTCA no canto superior direito
    if os.path.exists(LOGO_PPGTCA):
        slide.shapes.add_picture(LOGO_PPGTCA, Inches(12.38), Inches(0.16), width=Inches(0.62))
    # Linha fina divisória do cabeçalho
    add_rect(slide, 0.40, 1.15, 12.53, 0.015, C_BORDER)
    # Rodapé padrão P2
    if os.path.exists(LOGO_UTFPR):
        slide.shapes.add_picture(LOGO_UTFPR, Inches(0.40), Inches(7.00), width=Inches(0.84))
    add_text(slide, 1.38, 7.03, 9.50, 0.28,
             "PPGTCA  |  TCA26 Relações Físicas do Ambiente Agrícola  |  Projeto 3 — MZA-FAO Sudoeste do PR",
             size=9.5, color=C_MUTED)
    add_text(slide, 12.00, 7.02, 0.93, 0.28, str(slide_num),
             size=11, bold=True, color=C_MUTED, align=PP_ALIGN.RIGHT)


def add_kpi_card(slide, x, y, w, h, big_val, label, sub="", bg=C_BLUE_BG, accent=C_NAVY):
    add_rect(slide, x, y, w, h, bg, line_color=None, rounded=True)
    # Faixa esquerda de destaque
    add_rect(slide, x, y + 0.08, 0.07, h - 0.16, accent)
    add_text(slide, x + 0.16, y + 0.08, w - 0.22, 0.42, big_val,
             size=20, bold=True, color=accent)
    add_text(slide, x + 0.16, y + 0.48, w - 0.22, 0.30, label,
             size=11.5, bold=True, color=C_DARK)
    if sub:
        add_text(slide, x + 0.16, y + 0.76, w - 0.22, h - 0.80, sub,
                 size=10, color=C_GRAY, line_spacing=1.10)


def add_takeaway_bar(slide, x, y, w, h, title, text, bg=C_LIGHT_BG, accent=C_NAVY):
    add_rect(slide, x, y, w, h, bg, line_color=C_BORDER, line_pt=0.75, rounded=False)
    add_rect(slide, x, y, 0.09, h, accent)
    tb = slide.shapes.add_textbox(Inches(x + 0.18), Inches(y + 0.06), Inches(w - 0.26), Inches(h - 0.10))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.line_spacing = 1.12
    r0 = p.add_run()
    r0.text = title + ": "
    r0.font.name = FONT_NAME
    r0.font.size = Pt(11.5)
    r0.font.bold = True
    r0.font.color.rgb = accent
    r1 = p.add_run()
    r1.text = text
    r1.font.name = FONT_NAME
    r1.font.size = Pt(11.5)
    r1.font.color.rgb = C_DARK


def add_table(slide, x, y, w, h, headers, rows, col_widths=None, font_size=10,
              header_bg=C_NAVY, highlight_col=None):
    n_rows = len(rows) + 1
    n_cols = len(headers)
    tbl_shape = slide.shapes.add_table(n_rows, n_cols, Inches(x), Inches(y), Inches(w), Inches(h))
    tbl = tbl_shape.table
    if col_widths:
        for i, cw in enumerate(col_widths):
            tbl.columns[i].width = Inches(cw)
    # Header
    for c, htxt in enumerate(headers):
        cell = tbl.cell(0, c)
        cell.fill.solid()
        cell.fill.fore_color.rgb = header_bg
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER if c > 0 else PP_ALIGN.LEFT
        r = p.add_run()
        r.text = str(htxt)
        r.font.name = FONT_NAME
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = C_WHITE
    # Body
    for r_idx, row in enumerate(rows):
        bg = C_WHITE if r_idx % 2 == 0 else C_LIGHT_BG
        for c, val in enumerate(row):
            cell = tbl.cell(r_idx + 1, c)
            cell.fill.solid()
            sval = str(val)
            cell_bg = bg
            txt_color = C_DARK
            bold = (c == 0)
            if highlight_col is not None and c == highlight_col:
                low = sval.lower()
                if "inapt" in low:
                    cell_bg = C_RED_BG
                    txt_color = C_RED
                    bold = True
                elif "restrit" in low or "marginal" in low or "desvio" in low:
                    cell_bg = C_ORNG_BG
                    txt_color = C_ORANGE
                    bold = True
                elif "apt" in low or "exata" in low or "sim" in low:
                    cell_bg = C_GRN_BG
                    txt_color = C_GREEN
                    bold = True
            cell.fill.fore_color.rgb = cell_bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if c > 0 else PP_ALIGN.LEFT
            r = p.add_run()
            r.text = sval
            r.font.name = FONT_NAME
            r.font.size = Pt(font_size)
            r.font.bold = bold
            r.font.color.rgb = txt_color
    return tbl_shape


def build_deck():
    d = load_data()
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.500)
    blank = prs.slide_layouts[6]

    # Extrair números-chave reais dos CSVs
    clima = d["clima"]
    palmas_c = clima[clima["municipio"] == "Palmas"].iloc[0]
    capanema_c = clima[clima["municipio"] == "Capanema"].iloc[0]

    soja_mun = d["soja_mun"]
    soja_pal = soja_mun[soja_mun["municipio"] == "Palmas"].iloc[0]
    soja_cap = soja_mun[soja_mun["municipio"] == "Capanema"].iloc[0]
    soja_data = d["soja_data"]
    soja_opt_row = soja_data.loc[soja_data["PA_med"].idxmax()]
    soja_met = d["soja_met"]
    soja_seca_sev = soja_met[soja_met["regime_EC"].str.contains("Seca", case=False)].iloc[0]
    soja_qg_bc = d["soja_qg"][(d["soja_qg"]["grupo"] == "Sudoeste_10mun") &
                              (d["soja_qg"]["modelo_qg"] == "BC") &
                              (d["soja_qg"]["variavel"] == "PA")].iloc[0]

    milho_mun = d["milho_mun"]
    milho_pal = milho_mun[milho_mun["municipio"] == "Palmas"].iloc[0]
    milho_rea = milho_mun[milho_mun["municipio"] == "Realeza"].iloc[0]
    milho_cap = milho_mun[milho_mun["municipio"] == "Capanema"].iloc[0]
    milho_data = d["milho_data"]
    milho_d1 = milho_data[milho_data["data_sem_mmdd"] == "01/01"].iloc[0]
    milho_d9 = milho_data[milho_data["data_sem_mmdd"] == "21/03"].iloc[0]

    suc_reg = d["suc_reg"]
    suc_1109 = suc_reg[suc_reg["data_sem_soja_mmdd"] == "11/09"].iloc[0]
    suc_0110 = suc_reg[suc_reg["data_sem_soja_mmdd"] == "01/10"].iloc[0]
    suc_1111 = suc_reg[suc_reg["data_sem_soja_mmdd"] == "11/11"].iloc[0]
    suc_mun = d["suc_mun"]
    suc_valid = suc_mun[(suc_mun["municipio"] != "Palmas") & (suc_mun["ganho_antecipacao_kg_ha"] > 0)]
    ganho_min = suc_valid["ganho_antecipacao_kg_ha"].min()
    ganho_max = suc_valid["ganho_antecipacao_kg_ha"].max()

    enos_soja = d["enos_res"][(d["enos_res"]["cultura"] == "Soja") &
                              (d["enos_res"]["escopo"] == "Regional_safras_n24") &
                              (d["enos_res"]["variavel"] == "PA")]
    enos_el = enos_soja[enos_soja["grupo"] == "El Niño"].iloc[0]
    enos_la = enos_soja[enos_soja["grupo"] == "La Niña"].iloc[0]

    ibge_met = d["ibge_met"]
    ibge_soja_det = ibge_met[(ibge_met["cultura"] == "Soja") &
                             (ibge_met["modelo"] == "MZA_Base_Prod_CADcresc") &
                             (ibge_met["alvo"] == "PO_2025_detrend") &
                             (ibge_met["escopo"] == "Regional_24anos")].iloc[0]

    sens_ad = d["sens_ad"]
    ad_soja_08 = sens_ad[(sens_ad["cultura"] == "Soja") & (sens_ad["cenario"] == "AD_0.8")].iloc[0]
    ad_soja_12 = sens_ad[(sens_ad["cultura"] == "Soja") & (sens_ad["cenario"] == "AD_1.2")].iloc[0]
    ad_milho_08 = sens_ad[(sens_ad["cultura"] == "Milho_2a") & (sens_ad["cenario"] == "AD_0.8")].iloc[0]
    ad_milho_12 = sens_ad[(sens_ad["cultura"] == "Milho_2a") & (sens_ad["cenario"] == "AD_1.2")].iloc[0]

    sens_eto = d["sens_eto"]
    eto_hs_soja = sens_eto[(sens_eto["cultura"] == "Soja") & (sens_eto["fonte_eto"] == "ETo_HS")].iloc[0]
    eto_pw_soja = sens_eto[(sens_eto["cultura"] == "Soja") & (sens_eto["fonte_eto"] == "ETo_POWER")].iloc[0]

    # =========================================================================
    # SLIDE 1 — CAPA
    # =========================================================================
    s = prs.slides.add_slide(blank)
    set_bg(s, C_BG)
    # Painel amarelo direito (padrão P2)
    add_rect(s, 9.95, 0.00, 3.383, 7.50, C_YELLOW)
    if os.path.exists(LOGO_UTFPR):
        s.shapes.add_picture(LOGO_UTFPR, Inches(0.80), Inches(0.55), width=Inches(2.55))
    if os.path.exists(LOGO_PPGTCA):
        s.shapes.add_picture(LOGO_PPGTCA, Inches(10.35), Inches(1.85), width=Inches(2.55))

    add_text(s, 0.80, 1.95, 8.80, 0.35,
             "PROJETO 3 · TCA26 RELAÇÕES FÍSICAS DO AMBIENTE AGRÍCOLA",
             size=12.5, bold=True, color=C_ORANGE)
    add_text(s, 0.80, 2.35, 8.85, 1.60,
             "Modelagem de produtividade (MZA-FAO)\nno Sudoeste do Paraná",
             size=34, bold=True, color=C_DARK, line_spacing=1.10)
    add_text(s, 0.80, 4.00, 8.80, 0.65,
             "Soja e milho 2ª safra em 10 municípios (2001–2025): risco climático,\nvalidação IBGE/ZARC e propagação de incertezas (P1 + P2 → P3)",
             size=16.5, color=C_GRAY, line_spacing=1.20)

    # Badges dos componentes (padrão P2)
    badges = [
        ("Soja 125 d", C_GREEN),
        ("Milho 2ª 120 d", C_ORANGE),
        ("MZA-FAO", C_NAVY),
        ("IBGE + ZARC", C_BLUE),
        ("Sensibilidade AD", C_PURPLE),
    ]
    bx = 0.80
    for lbl, col in badges:
        bw = 1.65
        add_rect(s, bx, 4.92, bw, 0.42, col, rounded=True)
        add_text(s, bx, 4.96, bw, 0.34, lbl, size=11.5, bold=True, color=C_WHITE,
                 align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        bx += bw + 0.14

    add_rect(s, 0.80, 5.75, 8.60, 0.02, C_BORDER)
    add_text(s, 0.80, 5.90, 8.80, 0.40,
             "Anika Godoy Kennedy  ·  Marlon Alves Barbosa  ·  Tassiane Barbara Perico Anzolin",
             size=14, bold=True, color=C_DARK)
    add_text(s, 0.80, 6.32, 8.80, 0.35,
             "Orientação: Prof. Dr. Fabrício Correia de Oliveira  |  PPGTCA · UTFPR Medianeira  |  2026",
             size=12, color=C_MUTED)

    # =========================================================================
    # SLIDE 2 — AGENDA & ROTEIRO DA APRESENTAÇÃO
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_chrome(s, "ROTEIRO DA APRESENTAÇÃO", "Cinco blocos integrando P1, P2 e P3", 2)

    blocos = [
        ("01", "Contexto & Base Climática", "Anika · Slides 3–5",
         "Arco P1+P2→P3, base híbrida calibrada (2001–2025) e validação unitária 46/46 do MZA-FAO.",
         C_NAVY, C_BLUE_BG),
        ("02", "Soja & Propagação Qg (P1)", "Marlon · Slides 6–7",
         "2.640 ciclos, janelas ótimas, produtório vs. etapa única e propagação de Qg (Bristow-Campbell).",
         C_GREEN, C_GRN_BG),
        ("03", "Milho 2ª Safra, Sucessão & ENOS", "Marlon · Slides 8–11",
         "2.250 ciclos, geadas, trade-off da sucessão, inversão altitudinal C3/C4 e efeito La Niña.",
         C_ORANGE, C_ORNG_BG),
        ("04", "Validação IBGE/PAM & ZARC", "Tassiane · Slides 12–13",
         "24 safras IBGE, remoção de tendência tecnológica, Yield Gap e concordância 9/10 com o ZARC.",
         C_BLUE, C_BLUE_BG),
        ("05", "Sensibilidade & Recomendações", "Tassiane · Slides 14–17",
         "AD (0,8–1,2 mm/cm), PTF Saxton & Rawls, ETo (P2), Cc, ky e Diagrama de Tornado.",
         C_PURPLE, C_PURP_BG),
    ]
    cw = 2.34
    gap = 0.16
    x0 = 0.48
    for num, tit, resp, desc, acc, bg in blocos:
        add_rect(s, x0, 1.55, cw, 4.35, bg, rounded=True)
        add_rect(s, x0, 1.55, cw, 0.12, acc)
        add_text(s, x0 + 0.16, 1.82, 0.70, 0.50, num, size=28, bold=True, color=acc)
        add_text(s, x0 + 0.16, 2.40, cw - 0.30, 0.72, tit, size=15.5, bold=True, color=C_DARK)
        add_rect(s, x0 + 0.16, 3.16, cw - 0.32, 0.32, C_WHITE, line_color=acc, line_pt=0.75, rounded=True)
        add_text(s, x0 + 0.16, 3.18, cw - 0.32, 0.28, resp, size=10.5, bold=True, color=acc,
                 align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        add_text(s, x0 + 0.16, 3.65, cw - 0.30, 2.05, desc, size=12, color=C_GRAY, line_spacing=1.25)
        x0 += cw + gap

    add_takeaway_bar(
        s, 0.48, 6.10, 12.37, 0.72,
        "Fio condutor",
        "Todos os resultados, tabelas e figuras saem de 4.890 simulações MZA-FAO (2.640 soja + 2.250 milho 2ª safra) + 2.640 pares de sucessão, auditados diretamente dos CSVs."
    )

    # =========================================================================
    # SLIDE 3 — PROBLEMA DE PESQUISA & ARCO P1 + P2 -> P3
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_chrome(s, "PROBLEMA DE PESQUISA · INTEGRAÇÃO DA DISCIPLINA", "Do termômetro à produtividade: o arco P1 + P2 → P3", 3)

    # Diagrama de 3 blocos conectados no topo
    boxes = [
        ("PROJETO 1 (P1)", "Radiação Solar (Qg)", "Estimativa empírica de Qg a partir de Tmax e Tmin (Bristow-Campbell, Chen-Dudhia, Hargreaves).\nErro diário ~21–22%.", C_ORANGE, C_ORNG_BG),
        ("PROJETO 2 (P2)", "Chuva, ETo e Balanço Hídrico", "BR-DWGD (Xavier) + Penman-Monteith validados frente a POWER, ERA5, CHIRPS, ANA e INMET.\nMétodo de ETo pesa mais que a base.", C_BLUE, C_BLUE_BG),
        ("PROJETO 3 (P3)", "MZA-FAO: Soja + Milho 2ª Safra", "Simulação da produtividade (PPf → PA), sucessão, risco de geada, ENOS, validação IBGE/ZARC e hierarquia de incertezas.", C_NAVY, C_GRN_BG),
    ]
    bx = 0.50
    for i, (tag, tit, txt, acc, bg) in enumerate(boxes):
        bw = 3.82
        add_rect(s, bx, 1.45, bw, 2.25, bg, line_color=acc, line_pt=1.25, rounded=True)
        add_text(s, bx + 0.18, 1.56, bw - 0.36, 0.28, tag, size=11, bold=True, color=acc)
        add_text(s, bx + 0.18, 1.84, bw - 0.36, 0.38, tit, size=16, bold=True, color=C_DARK)
        add_text(s, bx + 0.18, 2.28, bw - 0.36, 1.32, txt, size=11.5, color=C_GRAY, line_spacing=1.20)
        if i < 2:
            add_text(s, bx + bw + 0.02, 2.30, 0.38, 0.50, "→", size=28, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER)
        bx += bw + 0.42

    # 4 perguntas centrais abaixo (grid 2x2)
    add_text(s, 0.50, 3.92, 12.30, 0.34, "QUATRO PERGUNTAS CENTRAIS DA P3", size=12, bold=True, color=C_NAVY)
    qs = [
        ("1. Gradiente & Datas Ótimas", "Como a altitude (276–1.199 m) e a data de semeadura governam o potencial (PPf) e a produtividade atingível (PA) da soja e do milho 2ª safra?"),
        ("2. Sucessão & Clima (ENOS)", "Qual é o trade-off da sucessão Soja → Milho 2ª safra frente ao risco de geada e qual o impacto real do ENOS (El Niño / La Niña)?"),
        ("3. Validação Empírica (IBGE & ZARC)", "O MZA-FAO reproduz a variabilidade interanual do IBGE/PAM (2002–2025) e as fronteiras de risco 20% do ZARC oficial do MAPA?"),
        ("4. Hierarquia de Incertezas", "O que pesa mais na PA simulada: água disponível no solo (AD 0,8–1,2 mm/cm), estrutura do modelo (produtório vs. etapa única), ETo (P2), Qg (P1) ou Cc?"),
    ]
    for idx, (qt, qb) in enumerate(qs):
        col = idx % 2
        row = idx // 2
        qx = 0.50 + col * 6.28
        qy = 4.30 + row * 1.28
        add_rect(s, qx, qy, 6.08, 1.15, C_LIGHT_BG, line_color=C_BORDER, line_pt=0.75, rounded=True)
        add_rect(s, qx, qy + 0.12, 0.08, 0.91, C_YELLOW if col == 0 else C_NAVY)
        add_text(s, qx + 0.20, qy + 0.10, 5.75, 0.30, qt, size=13, bold=True, color=C_NAVY)
        add_text(s, qx + 0.20, qy + 0.40, 5.75, 0.68, qb, size=11.5, color=C_GRAY, line_spacing=1.15)

    # =========================================================================
    # SLIDE 4 — ÁREA DE ESTUDO, BASE CLIMÁTICA HÍBRIDA & GEADAS (fig01)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_chrome(s, "ÁREA DE ESTUDO & BASE CLIMÁTICA · 10 MUNICÍPIOS (2001–2025)", "Gradiente de 923 m define o regime térmico, hídrico e de geadas", 4)

    add_picture_fit(s, os.path.join(FIG_DIR, "fig01_gradiente_climatico_geadas.png"), 0.48, 1.32, 9.10, 4.45)
    add_text(s, 0.50, 5.80, 9.05, 0.25, "Fonte: Elaborado pelo grupo (2026), base híbrida BR-DWGD + NASA POWER calibrada (2001–2025).", size=9.5, color=C_MUTED)

    add_kpi_card(s, 9.75, 1.32, 3.12, 1.36, "R² 0,975–0,983", "Base híbrida validada",
                 "Tmed, Tmin, Qg e ETo_PM calibrados pelas séries BR-DWGD (P2).", C_BLUE_BG, C_NAVY)
    add_kpi_card(s, 9.75, 2.84, 3.12, 1.36, "+5,84 °C", "Amplitude térmica regional",
                 f"Palmas ({fmt_br(palmas_c['alt_m'])} m, {fmt_br(palmas_c['Tmed_C'],1)} °C) → Capanema ({fmt_br(capanema_c['alt_m'])} m, {fmt_br(capanema_c['Tmed_C'],1)} °C).",
                 C_ORNG_BG, C_ORANGE)
    add_kpi_card(s, 9.75, 4.36, 3.12, 1.40, "100% vs. 52%", "Anos com geada (Tmin ≤ 2 °C)",
                 "Palmas: 16,3 dias/ano (1ª geada 20/05) vs. Capanema: 0,88 dias/ano.", C_RED_BG, C_RED)

    add_takeaway_bar(
        s, 0.48, 6.12, 12.39, 0.72,
        "Implicação agronômica",
        f"Enquanto a chuva anual oscila em 1.880–2.100 mm, a ETo sobe de {fmt_br(palmas_c['ETo_PM_mm_ano'])} mm/ano (Palmas) para {fmt_br(capanema_c['ETo_PM_mm_ano'])} mm/ano (Capanema), criando forte contraste hídrico no verão e térmico no outono."
    )

    # =========================================================================
    # SLIDE 5 — FLUXO METODOLÓGICO DO MZA-FAO & VALIDAÇÃO UNITÁRIA
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_chrome(s, "METODOLOGIA · MODELO DA ZONA AGROECOLÓGICA (FAO)", "Do potencial radiativo à produtividade atingível — 46/46 testes validados", 5)

    # 4 passos horizontais do MZA-FAO
    steps = [
        ("1. PPb (FAO)", "Produtividade Bruta", "Fração nublada (F), taxa fotossintética C3/C4 corrigida por Tmed (cL, cH) e radiação Qg.", C_ORANGE),
        ("2. PPf", "Produtividade Potencial", "PPf = PPb × IAF × cR × Cc × cU × D\nCorreções de área foliar, respiração, colheita e umidade.", C_BLUE),
        ("3. BH da Cultura", "Thornthwaite-Mather", "Escala decendial, CAD = AD × Zr crescente (20→60 mm soja; 20→80 mm milho), ETr/ETc por fase.", C_GREEN),
        ("4. PA & Risco", "Produtório Multiplicativo", "PA = PPf × ∏[1 − ky,i(1 − ETr,i/ETc,i)]\nPenaliza déficit na floração + ajuste por geada (Tmin ≤ 2 °C).", C_NAVY),
    ]
    sx = 0.48
    for i, (st, tit, body, acc) in enumerate(steps):
        sw = 2.86
        add_rect(s, sx, 1.40, sw, 2.15, C_LIGHT_BG, line_color=acc, line_pt=1.25, rounded=True)
        add_rect(s, sx, 1.40, sw, 0.36, acc)
        add_text(s, sx + 0.12, 1.44, sw - 0.24, 0.28, st, size=12, bold=True, color=C_WHITE)
        add_text(s, sx + 0.12, 1.84, sw - 0.24, 0.30, tit, size=13.5, bold=True, color=C_DARK)
        add_text(s, sx + 0.12, 2.18, sw - 0.24, 1.28, body, size=11, color=C_GRAY, line_spacing=1.18)
        if i < 3:
            add_text(s, sx + sw + 0.02, 2.22, 0.28, 0.40, "→", size=22, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER)
        sx += sw + 0.32

    # Tabela de parâmetros (esquerda) + Selo de validação unitária (direita)
    add_text(s, 0.48, 3.74, 7.60, 0.30, "PARÂMETROS FENOLÓGICOS E CENÁRIOS SIMULADOS", size=11.5, bold=True, color=C_NAVY)
    add_table(
        s, 0.48, 4.08, 7.75, 2.65,
        ["Parâmetro", "Soja (C3 · 125 d)", "Milho 2ª safra (C4 · 120 d)"],
        [
            ["Fases (d) e Kc", "Est 20 (0,40) · Veg 35 (0,80) · Flor 45 (1,15) · Mat 25 (0,50)", "Est 20 (0,40) · Veg 35 (0,80) · Flor 35 (1,20) · Mat 30 (0,60)"],
            ["ky por fase (FAO 33)", "0,20 · 0,40 · 0,80 · 0,20  (ciclo = 0,85)", "0,40 · 0,40 · 1,50 · 0,20  (ciclo = 1,25)"],
            ["Cc / Umidade / Zr", "Cc = 0,35 · U = 13% · Zr = 20→60 cm", "Cc = 0,35 (sens. 0,45–0,55) · U = 13% · Zr = 20→80 cm"],
            ["Janelas & Ciclos", "11 datas (11/09–21/12) × 24 safras = 2.640 ciclos", "9 datas (01/01–21/03) × 25 safras = 2.250 ciclos"],
            ["Sensibilidade Solo", "AD = 0,8 / 1,0 / 1,2 mm/cm + CAD fixa 50 mm + PTF", "AD = 0,8 / 1,0 / 1,2 mm/cm + CAD fixa 50 mm + PTF"],
        ],
        col_widths=[1.85, 2.95, 2.95], font_size=9.5
    )

    # Card de Validação Unitária (direita)
    add_rect(s, 8.48, 3.74, 4.38, 2.99, C_GRN_BG, line_color=C_GREEN, line_pt=1.25, rounded=True)
    add_text(s, 8.68, 3.88, 4.00, 0.34, "VALIDAÇÃO UNITÁRIA DO MOTOR PYTHON", size=11.5, bold=True, color=C_GREEN)
    add_text(s, 8.68, 4.22, 4.00, 0.55, "46 / 46 testes aprovados", size=24, bold=True, color=C_DARK)
    add_bullets(s, 8.68, 4.82, 4.00, 1.80, [
        ("Santa Helena (aula_03):", "Milho 722,2 vs. 722 kg/ha; Soja 457,5 vs. 458 kg/ha."),
        ("Produtório vs. Etapa única:", "0,489 vs. 0,780 (exato Seção 7.2)."),
        ("Identidade numérica:", "divergência < 10⁻⁶ entre motor base e sensibilidade."),
    ], size=11, space_after=5)

    # =========================================================================
    # SLIDE 6 — SOJA: CURVAS POR DATA E GRADIENTE (fig02)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_chrome(s, "RESULTADOS · SOJA (125 DIAS · 2.640 CICLOS)", "Na soja, a maior altitude compensa o potencial e lidera em PA", 6)

    add_picture_fit(s, os.path.join(FIG_DIR, "fig02_soja_datas_gradiente.png"), 0.48, 1.32, 9.10, 4.45)
    add_text(s, 0.50, 5.80, 9.05, 0.25, "Fonte: Elaborado pelo grupo (2026), MZA-FAO cenário base AD = 1,0 mm/cm, CAD crescente (20→60 mm).", size=9.5, color=C_MUTED)

    add_kpi_card(s, 9.75, 1.32, 3.12, 1.36, f"{fmt_br(soja_opt_row['PA_med'])} kg/ha", f"Pico regional em {soja_opt_row['data_sem_mmdd']}",
                 f"PPf máxima em 21/10–01/11 (5.394 kg/ha); 21/12 cai para 3.447 kg/ha.", C_GRN_BG, C_GREEN)
    add_kpi_card(s, 9.75, 2.84, 3.12, 1.36, f"{fmt_br(soja_pal['PA_media_11datas'])} vs. {fmt_br(soja_cap['PA_media_11datas'])}", "Palmas vs. Capanema (kg/ha)",
                 f"EC cai de {fmt_br(soja_pal['EC_media_11datas'],3)} (CV 10,5%) para {fmt_br(soja_cap['EC_media_11datas'],3)} (CV 29,7%).", C_BLUE_BG, C_NAVY)
    add_kpi_card(s, 9.75, 4.36, 3.12, 1.40, "37,5% e 25,0%", "Geada tardia em 11/09",
                 "Risco em Palmas e Clevelândia (0% na baixa altitude), validando o atraso do ZARC em Cfb.", C_RED_BG, C_RED)

    add_takeaway_bar(
        s, 0.48, 6.12, 12.39, 0.72,
        "Síntese da Soja",
        "Embora a PPf cresça com o calor da baixa altitude (5.159 → 5.386 kg/ha), o menor déficit hídrico do planalto inverte o gradiente na PA (+776 kg/ha em Palmas sobre Capanema). Piores safras: 2021/22 (1.794 kg/ha) e 2011/12 (2.032 kg/ha)."
    )

    # =========================================================================
    # SLIDE 7 — SOJA: ESTRUTURA DO MODELO & PROPAGAÇÃO Qg P1->P3 (fig03)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_chrome(s, "ESTRUTURA DO MODELO & CONEXÃO P1 → P3", "Etapa única mascara secas severas; Qg da P1 atenua-se no ciclo", 7)

    add_picture_fit(s, os.path.join(FIG_DIR, "fig03_soja_estrutura_e_qg_p1.png"), 0.48, 1.32, 9.10, 4.45)
    add_text(s, 0.50, 5.80, 9.05, 0.25, "Fonte: Elaborado pelo grupo (2026), comparação Produtório vs. Etapa única (ky=0,85) e 3 modelos de Qg da P1.", size=9.5, color=C_MUTED)

    add_kpi_card(s, 9.75, 1.32, 3.12, 1.36, f"+{fmt_br(soja_seca_sev['diff_unica_prod_med'])} kg/ha", "Viés da etapa única na seca",
                 "Em seca severa (EC ≤ 0,50; n=527), etapa única superestima até +2.644 kg/ha (p95).", C_RED_BG, C_RED)
    add_kpi_card(s, 9.75, 2.84, 3.12, 1.36, f"{fmt_br(soja_qg_bc['RRMSE_pct'],2)}%", "RRMSE de PA com Qg (BC)",
                 f"Erro diário de ~21% na P1 atenua-se para 108,9 kg/ha (R² = 0,993) nos 10 municípios.", C_GRN_BG, C_GREEN)
    add_kpi_card(s, 9.75, 4.36, 3.12, 1.40, "+11,5 kg/ha", "CAD crescente vs. fixa 50 mm",
                 "Efeito médio discreto (+0,31%), mas relevante na abertura (11/09: −35 kg/ha).", C_BLUE_BG, C_NAVY)

    add_takeaway_bar(
        s, 0.48, 6.12, 12.39, 0.72,
        "Lição metodológica (P1 → P3)",
        "A integração decendial filtra o ruído diário de Qg (termômetro → MZA-FAO funciona bem com Bristow-Campbell), mas simplificar o modelo hídrico para etapa única destrói a sensibilidade às secas na floração."
    )

    # =========================================================================
    # SLIDE 8 — MILHO 2ª SAFRA: DATAS, GEADA & ZARC (fig04)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_chrome(s, "RESULTADOS · MILHO 2ª SAFRA (120 DIAS · 2.250 CICLOS)", "Cada dia de atraso custa 34,3 kg/ha e o MZA-FAO reproduz o ZARC", 8)

    add_picture_fit(s, os.path.join(FIG_DIR, "fig04_milho2_datas_geada_zarc.png"), 0.48, 1.32, 9.10, 4.45)
    add_text(s, 0.50, 5.80, 9.05, 0.25, "Fonte: Elaborado pelo grupo (2026), MZA-FAO Milho 2ª safra (Cc = 0,35 base; AD = 1,0 mm/cm; CAD 20→80 mm).", size=9.5, color=C_MUTED)

    add_kpi_card(s, 9.75, 1.32, 3.12, 1.36, "−34,3 kg/ha/dia", "Queda monotônica (R²=0,988)",
                 f"PA_geada cai de {fmt_br(milho_d1['PA_ajust_geada_med'])} kg/ha (01/01) para {fmt_br(milho_d9['PA_ajust_geada_med'])} kg/ha (21/03).", C_ORNG_BG, C_ORANGE)
    add_kpi_card(s, 9.75, 2.84, 3.12, 1.36, "9 / 10 municípios", "Concordância exata com ZARC",
                 "Limite risco ≤ 20%: 21/02 no planalto médio e 11/03 na baixa altitude (vs. 20/02 e 10/03 MAPA).", C_GRN_BG, C_GREEN)
    add_kpi_card(s, 9.75, 4.36, 3.12, 1.40, "931 kg/ha (2021)", "Pior safra do período",
                 "EC = 0,15 (chuva 312 mm); melhores safras: 2024 (5.548 kg/ha) e 2014 (5.429 kg/ha).", C_RED_BG, C_RED)

    add_takeaway_bar(
        s, 0.48, 6.12, 12.39, 0.72,
        "Contraste térmico C4",
        f"A PPf do milho cai −37,5% com a altitude ({fmt_br(milho_cap['PPf_media_9datas'])} kg/ha em Capanema → {fmt_br(milho_pal['PPf_media_9datas'])} kg/ha em Palmas), e a PA ajustada por geada quase dobra ({fmt_br(milho_pal['PA_ajust_geada_9datas'])} → {fmt_br(milho_rea['PA_ajust_geada_9datas'])} kg/ha em Realeza)."
    )

    # =========================================================================
    # SLIDE 9 — SUCESSÃO SOJA -> MILHO 2ª SAFRA (fig05)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_chrome(s, "SISTEMA ACOPLADO · 2.640 PARES DE SUCESSÃO (2001/02–2024/25)", "Antecipar a soja maximiza o sistema anual em até +2.432 kg/ha", 9)

    add_picture_fit(s, os.path.join(FIG_DIR, "fig05_sucessao_soja_milho2.png"), 0.48, 1.32, 9.10, 4.45)
    add_text(s, 0.50, 5.80, 9.05, 0.25, "Fonte: Elaborado pelo grupo (2026), sucessão Soja (125 d) + 5 d operacionais → Milho 2ª safra (120 d).", size=9.5, color=C_MUTED)

    add_kpi_card(s, 9.75, 1.32, 3.12, 1.36, f"{fmt_br(suc_0110['PA_total_geada_med'])} kg/ha", "Soja em 01/10 → Milho 07/02",
                 f"Risco 0% soja / 6,7% milho (vs. {fmt_br(suc_1111['PA_total_geada_med'])} kg/ha na soja em 11/11).", C_GRN_BG, C_GREEN)
    add_kpi_card(s, 9.75, 2.84, 3.12, 1.36, f"+{fmt_br(ganho_min)} a +{fmt_br(ganho_max)}", "Ganho líquido anual (kg/ha)",
                 "De Capanema (+692) a Francisco Beltrão (+2.432 kg/ha) sobre a data ótima da soja isolada.", C_BLUE_BG, C_NAVY)
    add_kpi_card(s, 9.75, 4.36, 3.12, 1.40, "−30,5 kg/ha/dia", "Custo do atraso na soja",
                 "R² = 0,977 no total ajustado; Palmas é inapta (risco > 20% em ambas as pontas).", C_ORNG_BG, C_ORANGE)

    add_takeaway_bar(
        s, 0.48, 6.12, 12.39, 0.72,
        "Decisão de manejo",
        f"Semear soja em 11/11 maximiza a soja isolada (3.826 kg/ha), mas empurra o milho para 20/03 (risco de geada 49,2%). Antecipar para 11/09–01/10 eleva o sistema para {fmt_br(suc_1109['PA_total_geada_med'])}–{fmt_br(suc_0110['PA_total_geada_med'])} kg/ha."
    )

    # =========================================================================
    # SLIDE 10 — INVERSÃO ALTITUDINAL C3 vs C4 (fig06)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_chrome(s, "ANÁLISE ESTATÍSTICA · GRADIENTE ALTITUDINAL (10 MUNICÍPIOS)", "Inversão altitudinal perfeita entre soja (C3) e milho 2ª safra (C4)", 10)

    add_picture_fit(s, os.path.join(FIG_DIR, "fig06_inversao_altitudinal_soja_milho.png"), 0.48, 1.32, 9.10, 4.45)
    add_text(s, 0.50, 5.80, 9.05, 0.25, "Fonte: Elaborado pelo grupo (2026), regressão linear sobre os 10 municípios e testes Kruskal-Wallis / Dunn-Holm.", size=9.5, color=C_MUTED)

    add_kpi_card(s, 9.75, 1.32, 3.12, 1.36, "+80,6 kg/ha/100 m", "Soja: PA sobe com a altitude",
                 "r = +0,878 (p < 0,001); DEF cai −7,2 mm/100 m. Palmas (grupo a) > baixa altitude (c/d).", C_GRN_BG, C_GREEN)
    add_kpi_card(s, 9.75, 2.84, 3.12, 1.36, "−180,8 kg/ha/100 m", "Milho 2ª: PA_geada cai forte",
                 "r = −0,911 (p < 0,001); PPf cai −244,9 kg/ha/100 m. Palmas isolada no grupo b.", C_ORNG_BG, C_ORANGE)
    add_kpi_card(s, 9.75, 4.36, 3.12, 1.40, "η²H = 0,228 vs. 0,006", "Peso da data de semeadura",
                 "Data domina o milho 2ª safra (H=517,8), mas tem efeito pequeno na PA da soja (H=25,0).", C_BLUE_BG, C_NAVY)

    add_takeaway_bar(
        s, 0.48, 6.12, 12.39, 0.72,
        "Significado fisiológico",
        "No verão (soja C3), a menor demanda evaporativa do planalto protege a cultura contra estiagens. No outono/inverno (milho C4), o resfriamento e a geada invertem completamente a vantagem para o oeste mais baixo."
    )

    # =========================================================================
    # SLIDE 11 — VARIABILIDADE INTERANUAL, ENOS & TENDÊNCIA (fig07)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_chrome(s, "CLIMA INTERANUAL · NOAA CPC ONI & MANN-KENDALL (2001–2025)", "La Niña reduz a soja em 20,6% e multiplica por 7x a seca severa", 11)

    add_picture_fit(s, os.path.join(FIG_DIR, "fig07_variabilidade_interanual_enos.png"), 0.48, 1.32, 9.10, 4.45)
    add_text(s, 0.50, 5.80, 9.05, 0.25, "Fonte: Elaborado pelo grupo (2026), cruzamento MZA-FAO com índice ONI (NOAA CPC, 2001–2025).", size=9.5, color=C_MUTED)

    add_kpi_card(s, 9.75, 1.32, 3.12, 1.36, "−860 kg/ha (−20,6%)", "Soja: El Niño vs. La Niña",
                 f"{fmt_br(enos_el['media'])} (El Niño) vs. {fmt_br(enos_la['media'])} kg/ha (La Niña); H=119,5 (p < 10⁻²⁵).", C_RED_BG, C_RED)
    add_kpi_card(s, 9.75, 2.84, 3.12, 1.36, "5,2% → 35,0%", "Seca severa (EC ≤ 0,50)",
                 "As 4 piores safras de soja (2021/22, 2011/12, 2005/06, 2008/09) foram todas La Niña.", C_ORNG_BG, C_ORANGE)
    add_kpi_card(s, 9.75, 4.36, 3.12, 1.40, "+1,20 °C em 24 anos", "Tendência Mann-Kendall (p=0,011)",
                 "+0,050 °C/ano na Tmed do ciclo da soja (τ=+0,377); sem tendência linear em chuva/PA.", C_PURP_BG, C_PURPLE)

    add_takeaway_bar(
        s, 0.48, 6.12, 12.39, 0.72,
        "Sinal ENOS no Milho 2ª safra",
        "No outono (FMA/MAM), o milho 2ª safra mantém o mesmo sinal (4.385 kg/ha em El Niño vs. 3.319 em La Niña; ciclos individuais p < 10⁻⁹), mas com maior variabilidade regional (2021 foi a quebra extrema)."
    )

    # =========================================================================
    # SLIDE 12 — VALIDAÇÃO IBGE/PAM & YIELD GAP (fig08 — ratio 1.32)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_chrome(s, "VALIDAÇÃO EMPÍRICA · IBGE/PAM (2002–2025) & YIELD GAP", "MZA-FAO explica 69% da variância da soja e confirma teto hídrico", 12)

    add_picture_fit(s, os.path.join(FIG_DIR, "fig08_validacao_ibge_yield_gap.png"), 0.48, 1.32, 7.15, 5.45)
    add_text(s, 0.50, 6.78, 7.15, 0.22, "Fonte: Elaborado pelo grupo (2026), MZA-FAO vs. IBGE/PAM (SIDRA, 2002–2025).", size=9.0, color=C_MUTED)

    add_kpi_card(s, 7.82, 1.32, 5.05, 1.24, f"r = {fmt_br(ibge_soja_det['r'],3)} · d = {fmt_br(ibge_soja_det['d_willmott'],3)}",
                 "Soja regional (detrended · c = 0,735 Muito Bom)",
                 f"RMSE = {fmt_br(ibge_soja_det['rmse'])} kg/ha, viés +151 kg/ha vs. PO_2025. Etapa única explode viés para +1.030 kg/ha.",
                 C_GRN_BG, C_GREEN)
    add_kpi_card(s, 7.82, 2.70, 5.05, 1.24, "EA recente = 0,83 a 0,98",
                 "Produtor já fechou a lacuna de manejo na soja",
                 "Em PB, FB e DV (2016–2025), YG_manejo é apenas 78–110 kg/ha vs. YG_hídrico de 981–1.977 kg/ha.",
                 C_BLUE_BG, C_NAVY)
    add_kpi_card(s, 7.82, 4.08, 5.05, 1.24, "Milho 2ª: r = 0,499 (p = 0,015)",
                 "Captura variabilidade; Cc = 0,50 calibra híbridos atuais",
                 "Ganho tecnológico IBGE = +113,6 kg/ha/ano; Cc = 0,50 traz EA_hist de 1,38 para 0,965 e reduz RMSE para 1.562 kg/ha.",
                 C_ORNG_BG, C_ORANGE)
    add_kpi_card(s, 7.82, 5.46, 5.05, 1.24, "Palmas: 1 registro em 23 anos",
                 "Validação empírica da inaptidão do Milho 2ª safra",
                 "Apenas 15 ha colhidos em 23 safras no IBGE (vs. 6.815 ha/ano em Capanema). Na soja, r=0,173 reflete alta estabilidade (EC=0,82).",
                 C_RED_BG, C_RED)

    # =========================================================================
    # SLIDE 13 — ZONEAMENTO MUNICIPAL CONSOLIDADO (MZA-FAO x ZARC)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_chrome(s, "ZONEAMENTO AGROCLIMÁTICO · COMPARAÇÃO COM O ZARC (MAPA)", "Concordância de 9/10 municípios na fronteira de risco do Milho 2ª safra", 13)

    z = d["zarc"]
    rows_z = []
    for _, r in z.iterrows():
        m_mza = str(r["milho_mza_lim20"])
        m_zarc = str(r["milho_zarc_lim20"])
        conc = str(r["milho_concord_zarc"])
        rows_z.append([
            r["municipio"],
            fmt_br(r["alt_m"]),
            r["koppen"],
            f"{r['soja_data_otima_mza']} ({fmt_br(r['soja_PA_comercial'])})",
            f"{m_mza} vs. {m_zarc}",
            conc,
            r["milho_aptidao_sucessao"],
        ])

    add_table(
        s, 0.48, 1.35, 12.39, 4.55,
        ["Município", "Alt. (m)", "Köppen", "Soja Ótima (kg/ha)", "Milho 2ª Lim. 20% (MZA vs. ZARC)", "ZARC", "Aptidão Sucessão"],
        rows_z,
        col_widths=[2.15, 0.85, 0.85, 2.25, 2.85, 1.30, 2.14],
        font_size=10,
        highlight_col=6
    )

    add_takeaway_bar(
        s, 0.48, 6.08, 12.39, 0.75,
        "Validação territorial",
        "Sem qualquer calibração territorial prévia, o MZA-FAO reproduziu a fronteira oficial do ZARC (risco ≤ 20%) em 9 de 10 municípios (desvio de apenas 1 decêndio em Coronel Vivida), separando o bloco Cfb (Palmas inapta; Clevelândia restrita), o planalto médio (até 21/02) e a baixa altitude (até 11/03)."
    )

    # =========================================================================
    # SLIDE 14 — SENSIBILIDADE: AD/PTF, ETo (P2), Cc e ky (fig09 — ratio 1.37)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_chrome(s, "ANÁLISE DE SENSIBILIDADE · SOLO, ETo (P2), Cc E ky", "ETo (P2) e Cc superam amplamente a sensibilidade da água no solo (AD)", 14)

    add_picture_fit(s, os.path.join(FIG_DIR, "fig09_sensibilidade_ad_eto_cc_ky.png"), 0.48, 1.32, 7.35, 5.45)
    add_text(s, 0.50, 6.78, 7.35, 0.22, "Fonte: Elaborado pelo grupo (2026), 2.640 ciclos/cenário (Soja) e 2.250 ciclos/cenário (Milho 2ª safra).", size=9.0, color=C_MUTED)

    d_ad_soja = ad_soja_12["PA_media"] - ad_soja_08["PA_media"]
    d_ad_milho = ad_milho_12["PA_media"] - ad_milho_08["PA_media"]

    add_kpi_card(s, 8.02, 1.32, 4.85, 1.24, f"+{fmt_br(d_ad_soja)} / +{fmt_br(d_ad_milho)} kg/ha",
                 "AD 0,8 → 1,2 mm/cm (+5,2% soja; +4,2% milho)",
                 "PTF Saxton & Rawls valida faixa (0,866–1,120 mm/cm em Latossolo/Nitossolo). Data ótima inalterada em 9/10 mun.",
                 C_BLUE_BG, C_NAVY)
    add_kpi_card(s, 8.02, 2.70, 4.85, 1.24, f"{fmt_br(eto_hs_soja['delta_PA_pct'],1)}% / +{fmt_br(eto_pw_soja['delta_PA_pct'],1)}%",
                 "ETo (P2 → P3): Hargreaves vs. POWER na soja",
                 "HS superestima ETo em +105 mm (−400 kg/ha) e piora validação IBGE (RMSE 506→648 kg/ha). Confirma recomendação da P2.",
                 C_RED_BG, C_RED)
    add_kpi_card(s, 8.02, 4.08, 4.85, 1.24, "+42,9% (+1.536 kg/ha)",
                 "Cc no Milho 2ª safra (0,35 → 0,50)",
                 "Maior sensibilidade absoluta: híbridos modernos exigem Cc = 0,45–0,50 para refletir o patamar real (5.739 kg/ha).",
                 C_ORNG_BG, C_ORANGE)
    add_kpi_card(s, 8.02, 5.46, 4.85, 1.24, "−7,24% (RRMSE 17,6%)",
                 "ky na maturação do milho (0,2 vs. 1,25)",
                 "Usar ky=1,25 na maturação gera perdas artificiais de até −4.361 kg/ha em estiagens de fim de ciclo.",
                 C_PURP_BG, C_PURPLE)

    # =========================================================================
    # SLIDE 15 — DIAGRAMA DE TORNADO UNIFICADO (fig10)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_chrome(s, "HIERARQUIA DE INCERTEZAS · SÍNTESE P1 + P2 → P3", "Diagrama de Tornado: onde concentrar esforço de modelagem", 15)

    add_picture_fit(s, os.path.join(FIG_DIR, "fig10_diagrama_tornado_incerteza.png"), 0.48, 1.32, 12.39, 4.28)
    add_text(s, 0.50, 5.63, 12.35, 0.24, "Fonte: Elaborado pelo grupo (2026), amplitude relativa (%) de variação em PA média regional por fonte de incerteza.", size=9.5, color=C_MUTED)

    # 3 cards compactos embaixo
    add_kpi_card(s, 0.48, 5.92, 4.00, 0.96, "1º: Estrutura & Cc", "23,7% (soja) · 42,9% (milho)", "", C_RED_BG, C_RED)
    add_kpi_card(s, 4.68, 5.92, 4.00, 0.96, "2º: Método/Base de ETo (P2)", "14,6% (soja) · 14,0% (milho)", "", C_ORNG_BG, C_ORANGE)
    add_kpi_card(s, 8.88, 5.92, 4.00, 0.96, "3º: Solo (AD/PTF) > Qg (P1)", "4,2–6,9% (solo) · 0,5–0,9% viés Qg", "", C_GRN_BG, C_GREEN)

    # =========================================================================
    # SLIDE 16 — SÍNTESE CONCLUSIVA & RECOMENDAÇÕES PRÁTICAS
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_chrome(s, "SÍNTESE CONCLUSIVA", "Respostas diretas às perguntas e recomendações para o Sudoeste do PR", 16)

    cards = [
        ("1. Soja (1ª safra · C3)", C_GREEN, C_GRN_BG, [
            ("Janela ótima:", "01/11–11/11 regional (3.822–3.826 kg/ha); 11/09 exige cautela em Cfb (37,5% geada em Palmas)."),
            ("Gradiente:", "PA cresce +80,6 kg/ha/100 m com a altitude; La Niña reduz PA em −20,6% e eleva seca severa para 35%."),
            ("Manejo:", "EA recente já é 0,83–0,98; o teto atual é hídrico (YG_hídrico de 981 a 1.977 kg/ha)."),
        ]),
        ("2. Milho 2ª Safra & Sucessão", C_ORANGE, C_ORNG_BG, [
            ("Urgência de janela:", "perda de −34,3 kg/ha/dia de atraso; fronteira ≤ 20% geada em 21/02 (planalto) e 11/03 (baixa altitude)."),
            ("Trade-off anual:", "antecipar a soja para 11/09–01/10 gera +692 a +2.432 kg/ha/ano no sistema acoplado."),
            ("Zoneamento:", "Palmas é inapta (confirmado por 1 registro IBGE/23 anos); Clevelândia é restrita."),
        ]),
        ("3. Integração P1 + P2 → P3", C_NAVY, C_BLUE_BG, [
            ("Radiação (P1):", "Bristow-Campbell propaga apenas 3,0% (soja) e 5,0% (milho) de RRMSE na PA — viável sem piranômetro."),
            ("ETo e Chuva (P2):", "Penman-Monteith + BR-DWGD é indispensável; Hargreaves subestima PA em −10,9% e degrada validação."),
            ("Estrutura FAO:", "usar sempre produtório por fase com ky da maturação = 0,2 e Cc calibrado (0,45–0,50 no milho)."),
        ]),
        ("4. Sensibilidade de Solo (AD)", C_PURPLE, C_PURP_BG, [
            ("Faixa física:", "PTF Saxton & Rawls confirma 0,87–1,12 mm/cm para Latossolos/Nitossolos do Sudoeste."),
            ("Impacto moderado:", "AD 0,8→1,2 mm/cm muda PA em +4,2% a +5,2%, mas mantém a data ótima intacta em 9/10 municípios."),
            ("Prioridade:", "melhorar ETo, estrutura hídrica e Cc traz 3× a 8× mais ganho do que refinar AD isoladamente."),
        ]),
    ]
    for idx, (tit, acc, bg, bullets) in enumerate(cards):
        col = idx % 2
        row = idx // 2
        cx = 0.48 + col * 6.28
        cy = 1.38 + row * 2.75
        add_rect(s, cx, cy, 6.10, 2.58, bg, line_color=acc, line_pt=1.0, rounded=True)
        add_rect(s, cx, cy, 6.10, 0.40, acc)
        add_text(s, cx + 0.16, cy + 0.06, 5.78, 0.30, tit, size=13.5, bold=True, color=C_WHITE)
        add_bullets(s, cx + 0.16, cy + 0.50, 5.78, 2.00, bullets, size=11.5, space_after=6)

    # =========================================================================
    # SLIDE 17 — LIMITAÇÕES & REFERÊNCIAS PRINCIPAIS
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_chrome(s, "RIGOR METODOLÓGICO & BASE BIBLIOGRÁFICA", "Limitações honestas do estudo e referências-chave", 17)

    # Coluna esquerda: Limitações
    add_rect(s, 0.48, 1.38, 5.95, 5.38, C_ORNG_BG, line_color=C_ORANGE, line_pt=1.0, rounded=True)
    add_text(s, 0.68, 1.52, 5.55, 0.36, "LIMITAÇÕES E PRÓXIMOS PASSOS", size=13.5, bold=True, color=C_ORANGE)
    add_bullets(s, 0.68, 1.96, 5.55, 4.65, [
        ("Ciclo fixo em dias:", "125 d (soja) e 120 d (milho) não incorporam graus-dia acumulados (GDD), que alongam o ciclo em Palmas/Clevelândia."),
        ("Escala decendial:", "atenua veranicos curtos de 5–7 dias dentro do mesmo decêndio; simulação diária refinaria eventos extremos."),
        ("Base híbrida 2021–2025:", "NASA POWER calibrado por quantil/razão frente ao BR-DWGD; notebook traz bloco GEE pronto para BR-DWGD nativo."),
        ("Fatores não climáticos:", "pragas, doenças (ferrugem/cigarrinha), fertilidade e manejo de cobertura não entram no MZA-FAO."),
        ("Solo espacializado:", "próximo passo natural é acoplar mapas de argila/AD (MapBiomas Solos / Embrapa) pixel a pixel."),
    ], size=11.5, space_after=8)

    # Coluna direita: Referências
    add_rect(s, 6.68, 1.38, 6.18, 5.38, C_LIGHT_BG, line_color=C_BORDER, line_pt=1.0, rounded=True)
    add_text(s, 6.88, 1.52, 5.80, 0.36, "REFERÊNCIAS PRINCIPAIS", size=13.5, bold=True, color=C_NAVY)
    refs = [
        "ALLEN, R. G. et al. Crop evapotranspiration (FAO Irrigation and Drainage Paper 56). Rome: FAO, 1998.",
        "BRISTOW, K. L.; CAMPBELL, G. S. On the relationship between incoming solar radiation and daily maximum and minimum temperature. Agric. For. Meteorol., v. 31, 1984.",
        "DOORENBOS, J.; KASSAM, A. H. Yield response to water (FAO Irrigation and Drainage Paper 33). Rome: FAO, 1979.",
        "IBGE. Produção Agrícola Municipal (PAM / SIDRA). Séries municipais 2002–2025. Rio de Janeiro: IBGE, 2026.",
        "MAPA. Portarias ZARC — Soja e Milho 2ª safra (Paraná). Brasília: Ministério da Agricultura e Pecuária, 2024–2025.",
        "NOAA CPC. Oceanic Niño Index (ONI · ERSSTv5, 2000–2026). College Park: Climate Prediction Center, 2026.",
        "SAXTON, K. E.; RAWLS, W. J. Soil water characteristic estimates by texture and organic matter. SSSAJ, v. 70, p. 1569–1578, 2006.",
        "XAVIER, A. C. et al. New improved Brazilian daily weather gridded data (1961–2020). Int. J. Climatol., v. 42, 2022.",
    ]
    add_bullets(s, 6.88, 1.96, 5.80, 4.65, refs, size=10.5, color=C_GRAY, space_after=6)

    # =========================================================================
    # SLIDE 18 — ENCERRAMENTO (Padrão P2: fundo azul institucional + faixa amarela)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    set_bg(s, C_NAVY)
    add_rect(s, 9.72, 0.00, 3.613, 7.50, C_YELLOW)
    if os.path.exists(LOGO_PPGTCA):
        s.shapes.add_picture(LOGO_PPGTCA, Inches(10.32), Inches(1.85), width=Inches(2.45))

    # Caixa branca para logo UTFPR
    add_rect(s, 0.75, 0.60, 2.85, 1.15, C_WHITE, rounded=True)
    if os.path.exists(LOGO_UTFPR):
        s.shapes.add_picture(LOGO_UTFPR, Inches(0.88), Inches(0.72), width=Inches(2.58))

    add_text(s, 0.75, 2.55, 8.40, 1.15, "Obrigado. Perguntas?", size=48, bold=True, color=C_WHITE)
    add_rect(s, 0.78, 3.78, 1.25, 0.08, C_YELLOW)
    add_text(s, 0.75, 4.10, 8.50, 0.65,
             "Anika Godoy Kennedy  ·  Marlon Alves Barbosa  ·  Tassiane Barbara Perico Anzolin",
             size=16, bold=True, color=C_WHITE)
    add_text(s, 0.75, 4.78, 8.50, 0.45,
             "PPGTCA  |  UTFPR Medianeira  |  TCA26 Relações Físicas do Ambiente Agrícola  |  Projeto 3 · 2026",
             size=13, color=C_SUB_INV)

    # Badges de dados no rodapé
    bases_end = ["BR-DWGD", "NASA POWER", "IBGE / PAM", "NOAA ONI", "ZARC / MAPA"]
    ex = 0.75
    for b in bases_end:
        add_rect(s, ex, 5.75, 1.56, 0.40, RGBColor(0x28, 0x62, 0x94), rounded=True)
        add_text(s, ex, 5.79, 1.56, 0.32, b, size=11, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        ex += 1.70

    # =========================================================================
    # SLIDE 19 — EXTRA 1: TABELA DE SENSIBILIDADE & PTF SAXTON & RAWLS
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_chrome(s, "SLIDE EXTRA · APOIO PARA ARGUIÇÃO", "Extra 1: PTF Saxton & Rawls (2006) e Ranking de Incerteza", 19, extra=True)

    add_text(s, 0.48, 1.32, 12.30, 0.28, "FUNÇÕES DE PEDOTRANSFERÊNCIA (SAXTON & RAWLS, 2006) — SOLOS REPRESENTATIVOS DO SUDOESTE DO PR", size=11, bold=True, color=C_PURPLE)
    ptf_rows = []
    for _, r in d["ptf"].head(3).iterrows():
        ptf_rows.append([
            r["descricao"],
            f"{fmt_br(r['argila_pct'])} / {fmt_br(r['areia_pct'])} / {fmt_br(r['MO_pct'],1)}",
            fmt_br(r["CC_m3m3"], 3),
            fmt_br(r["PMP_m3m3"], 3),
            fmt_br(r["AD_mm_cm"], 3),
            fmt_br(r["CAD_soja_60cm_mm"], 1),
            fmt_br(r["CAD_milho_80cm_mm"], 1),
        ])
    add_table(
        s, 0.48, 1.65, 12.39, 1.50,
        ["Solo representativo", "Argila / Areia / MO (%)", "CC (cm³/cm³)", "PMP (cm³/cm³)", "AD (mm/cm)", "CAD Soja 60 cm", "CAD Milho 80 cm"],
        ptf_rows,
        col_widths=[3.65, 2.00, 1.30, 1.35, 1.25, 1.42, 1.42],
        font_size=10, header_bg=C_PURPLE
    )

    add_text(s, 0.48, 3.38, 12.30, 0.28, "RANKING UNIFICADO DE INCERTEZA EM PA MÉDIA REGIONAL (TOP 4 SOJA + TOP 4 MILHO 2ª SAFRA)", size=11, bold=True, color=C_NAVY)
    t_top = pd.concat([
        d["tornado"][d["tornado"]["cultura"] == "Soja"].head(4),
        d["tornado"][d["tornado"]["cultura"] == "Milho_2a"].head(4),
    ], ignore_index=True)
    t_rows = []
    for _, r in t_top.iterrows():
        t_rows.append([
            "Milho 2ª" if r["cultura"] == "Milho_2a" else r["cultura"],
            r["fator"],
            f"{fmt_br(r['amplitude_kgha'])} kg/ha",
            f"{fmt_br(r['amplitude_pct'], 2)}%",
            f"{r['cenario_min']} → {r['cenario_max']}",
        ])
    add_table(
        s, 0.48, 3.70, 12.39, 3.05,
        ["Cultura", "Fonte de incerteza", "Amplitude (kg/ha)", "Amplitude (%)", "Faixa / Cenários comparados"],
        t_rows,
        col_widths=[1.45, 3.75, 1.65, 1.40, 4.14],
        font_size=9.5, header_bg=C_NAVY
    )

    # =========================================================================
    # SLIDE 20 — EXTRA 2: ESTATÍSTICA INFERENCIAL & REGRESSÕES
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_chrome(s, "SLIDE EXTRA · APOIO PARA ARGUIÇÃO", "Extra 2: Testes Kruskal-Wallis, ANOVA e Regressões por Data", 20, extra=True)

    add_text(s, 0.48, 1.32, 12.30, 0.28, "EFEITO DA DATA DE SEMEADURA — ESCALA REGIONAL (KRUSKAL-WALLIS E TAMANHO DE EFEITO η²H)", size=11, bold=True, color=C_PURPLE)
    td_reg = d["test_data"][d["test_data"]["escopo"] == "Regional"]
    td_rows = []
    for _, r in td_reg.head(7).iterrows():
        td_rows.append([
            r["cultura"], r["variavel"], fmt_br(r["n_total"]),
            fmt_br(r["kruskal_H"], 1), f"{r['kruskal_p']:.2e}", fmt_br(r["kruskal_eta2H"], 3),
            fmt_br(r["anova_F"], 1)
        ])
    add_table(
        s, 0.48, 1.64, 12.39, 2.45,
        ["Cultura", "Variável", "n", "Kruskal-Wallis H", "p-valor", "η²H", "ANOVA F"],
        td_rows,
        col_widths=[2.20, 2.50, 1.00, 1.75, 1.65, 1.50, 1.79],
        font_size=9.5, header_bg=C_PURPLE
    )

    add_text(s, 0.48, 4.28, 12.30, 0.28, "REGRESSÕES REGIONAIS EM FUNÇÃO DO DIA JULIANO DE SEMEADURA", size=11, bold=True, color=C_NAVY)
    reg_reg = d["reg_data"][d["reg_data"]["escopo"] == "Regional"]
    reg_rows = []
    for _, r in reg_reg.head(6).iterrows():
        reg_rows.append([
            r["cultura"], r["variavel"],
            fmt_br(r["lin_slope_dia"], 1),
            fmt_br(r["quad_r2"], 3), f"{r['quad_p_modelo']:.2e}",
            str(r["data_otima_quad"]),
            f"{fmt_br(r['y_opt_estimado'], 0)}"
        ])
    add_table(
        s, 0.48, 4.60, 12.39, 2.15,
        ["Cultura", "Variável", "Taxa linear (kg/ha/d)", "R² quad.", "p-valor", "Data ótima quad.", "Pico est. (kg/ha)"],
        reg_rows,
        col_widths=[2.05, 2.25, 1.80, 1.10, 1.45, 1.85, 1.89],
        font_size=9.5, header_bg=C_NAVY
    )

    # =========================================================================
    # SLIDE 21 — EXTRA 3: VALIDAÇÃO DA BASE CLIMÁTICA HÍBRIDA
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_chrome(s, "SLIDE EXTRA · APOIO PARA ARGUIÇÃO", "Extra 3: Validação Cruzada da Base Híbrida (PB, FB e DV)", 21, extra=True)

    vc = d["val_clima"][d["val_clima"]["periodo"].isin(["2001-2020", "2021-2025"])].groupby(
        ["periodo", "variavel"], as_index=False
    )[["R2_cal", "RMSE_cal", "Vies_cal", "R2_power_bruto", "RMSE_power_bruto", "Vies_power_bruto"]].mean()
    vc_rows = []
    for _, r in vc.iterrows():
        vc_rows.append([
            r["periodo"], r["variavel"],
            fmt_br(r["R2_cal"], 3), fmt_br(r["RMSE_cal"], 2), fmt_br(r["Vies_cal"], 3),
            fmt_br(r["R2_power_bruto"], 3), fmt_br(r["Vies_power_bruto"], 2)
        ])
    add_table(
        s, 0.48, 1.42, 12.39, 4.45,
        ["Período", "Variável (média PB/FB/DV)", "R² Calibrada", "RMSE Cal.", "Viés Cal.", "R² POWER Bruto", "Viés POWER Bruto"],
        vc_rows,
        col_widths=[1.85, 2.65, 1.55, 1.55, 1.55, 1.62, 1.62],
        font_size=10, header_bg=C_NAVY
    )

    add_takeaway_bar(
        s, 0.48, 6.08, 12.39, 0.72,
        "Rigor fora da amostra (2021–2025)",
        "Mesmo no período fora da janela de calibração (2021–2025), a base híbrida mantém R² = 0,962 (Tmed), 0,969 (Qg), 0,944 (ETo_PM) e 0,807 (Chuva), reduzindo o viés de chuva do POWER de −9,01 para −3,01 mm/decêndio."
    )

    # =========================================================================
    # SLIDE 22 — EXTRA 4: PERGUNTAS DIFÍCEIS EM 20 SEGUNDOS
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_chrome(s, "SLIDE EXTRA · CONSULTA RÁPIDA PARA ARGUIÇÃO", "Extra 4: Perguntas difíceis em 20 segundos", 22, extra=True)

    qas = [
        ("Por que o produtório vence a etapa única?",
         "Na etapa única, o déficit na floração se dilui na média do ciclo. No IBGE/PAM da soja, o produtório atinge d = 0,884 e viés +151 kg/ha, enquanto a etapa única explode o viés para +1.030 kg/ha e superestima em +1.974 kg/ha nas secas severas.",
         C_NAVY, C_BLUE_BG),
        ("Por que o milho 2ª safra ficou abaixo do IBGE no cenário base?",
         "O roteiro didático usa Cc = 0,35 (índice de colheita conservador), mas híbridos modernos atingem Cc = 0,45–0,55 (ganho IBGE de +113,6 kg/ha/ano). Ao calibrar Cc = 0,50, o RMSE cai de 2.314 para 1.562 kg/ha e a EA histórica vai para 0,965.",
         C_ORANGE, C_ORNG_BG),
        ("Por que variar AD (0,8→1,2 mm/cm) não mudou a data ótima?",
         "Porque AD atua como um amortecedor simétrico ao longo da estação chuvosa: eleva o nível de PA em +4,2% a +5,2%, mas o formato da curva de risco é comandado pela radiação (PPf), pela distribuição das chuvas e pelas geadas.",
         C_GREEN, C_GRN_BG),
        ("Por que Palmas teve baixa correlação com o IBGE na soja (r = 0,173)?",
         "Justamente porque quase não sofre estresse hídrico (EC média = 0,816; CV de apenas 10,5%). Quando a água não limita a lavoura, a variância interanual observada no IBGE passa a ser dominada por manejo, doenças e temperatura, não por déficit hídrico.",
         C_PURPLE, C_PURP_BG),
    ]
    for idx, (q, a, acc, bg) in enumerate(qas):
        col = idx % 2
        row = idx // 2
        qx = 0.48 + col * 6.28
        qy = 1.38 + row * 2.75
        add_rect(s, qx, qy, 6.10, 2.58, bg, line_color=acc, line_pt=1.0, rounded=True)
        add_rect(s, qx, qy + 0.14, 0.09, 2.30, acc)
        add_text(s, qx + 0.24, qy + 0.16, 5.72, 0.56, q, size=14, bold=True, color=acc)
        add_text(s, qx + 0.24, qy + 0.78, 5.72, 1.68, a, size=12, color=C_DARK, line_spacing=1.22)

    os.makedirs(os.path.dirname(OUT_LOCAL), exist_ok=True)
    os.makedirs(os.path.dirname(OUT_SHARED), exist_ok=True)
    prs.save(OUT_LOCAL)
    shutil.copy2(OUT_LOCAL, OUT_SHARED)
    print(f"PPTX salvo com sucesso: {OUT_LOCAL} ({os.path.getsize(OUT_LOCAL)/1e6:.2f} MB, {len(prs.slides)} slides)")
    print(f"Espelhado em: {OUT_SHARED}")


if __name__ == "__main__":
    build_deck()
