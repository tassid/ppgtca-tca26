# -*- coding: utf-8 -*-
"""
Sessao 8 - Geracao de todas as figuras padronizadas em 300 dpi para a P3
(MZA-FAO: Soja + Milho 2a safra no Sudoeste do Parana)

Todas as figuras leem diretamente os CSVs calculados em ctx/p3/resultados/
e salvam PNGs em ctx/p3/figuras/ em 300 dpi.
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RES_DIR = os.path.join(BASE_DIR, "resultados")
FIG_DIR = os.path.join(BASE_DIR, "figuras")
os.makedirs(FIG_DIR, exist_ok=True)

# Estilo academico padronizado (coeso com P2 / RBClima / TCA17)
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.5,
    "axes.titlesize": 11,
    "axes.titleweight": "bold",
    "axes.labelsize": 9.5,
    "axes.labelweight": "bold",
    "xtick.labelsize": 8.5,
    "ytick.labelsize": 8.5,
    "legend.fontsize": 8.5,
    "figure.titlesize": 12.5,
    "figure.titleweight": "bold",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "grid.linestyle": "--",
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
    "savefig.facecolor": "white",
})

# Paleta institucional limpa
NAVY = "#1B365D"
BLUE = "#2563EB"
TEAL = "#0F766E"
GREEN = "#2E7D32"
LIME = "#65A30D"
AMBER = "#D97706"
ORANGE = "#EA580C"
RED = "#B91C1C"
SLATE = "#475569"
LIGHT_GRAY = "#CBD5E1"
BG_LIGHT = "#F8FAFC"

MUN_ORDER = [
    "Palmas", "Clevelândia", "Coronel Vivida", "Pato Branco", "Chopinzinho",
    "Francisco Beltrão", "Dois Vizinhos", "Planalto", "Realeza", "Capanema",
]
MUN_SHORT = {
    "Palmas": "Palmas",
    "Clevelândia": "Clevel.",
    "Coronel Vivida": "C. Vivida",
    "Pato Branco": "P. Branco",
    "Chopinzinho": "Chopin.",
    "Francisco Beltrão": "F. Beltrão",
    "Dois Vizinhos": "D. Vizinhos",
    "Planalto": "Planalto",
    "Realeza": "Realeza",
    "Capanema": "Capanema",
}


def load_csv(name):
    return pd.read_csv(os.path.join(RES_DIR, name))


def save_fig(fig, filename):
    path = os.path.join(FIG_DIR, filename)
    fig.savefig(path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"[OK] {filename} ({os.path.getsize(path)/1024:.0f} KB)")


# =====================================================================
# FIG 01 - Gradiente Climatico Altitudinal e Climatologia de Geadas
# =====================================================================
def fig01_gradiente_climatico_geadas():
    clima = load_csv("resumo_clima_10_municipios.csv")
    geada = load_csv("climatologia_geadas_10_municipios.csv")
    clima["municipio"] = pd.Categorical(clima["municipio"], categories=MUN_ORDER, ordered=True)
    clima = clima.sort_values("municipio")
    geada["municipio"] = pd.Categorical(geada["municipio"], categories=MUN_ORDER, ordered=True)
    geada = geada.sort_values("municipio")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.2), gridspec_kw={"wspace": 0.28})
    x = np.arange(len(MUN_ORDER))
    labels = [f"{MUN_SHORT[m]}\n({int(a)} m)" for m, a in zip(clima["municipio"], clima["alt_m"])]

    # Painel A: Chuva e ETo anual + Tmed no eixo secundario
    w = 0.36
    b1 = ax1.bar(x - w/2, clima["Chuva_mm_ano"], w, color=BLUE, alpha=0.85, label="Precipitação anual (mm)")
    b2 = ax1.bar(x + w/2, clima["ETo_PM_mm_ano"], w, color=AMBER, alpha=0.88, label="ETo PM anual (mm)")
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels, fontsize=7.5, rotation=28, ha="right")
    ax1.set_ylabel("Lâmina anual (mm ano⁻¹)")
    ax1.set_ylim(0, 2450)
    ax1.set_title("(A) Gradiente altitudinal de chuva, ETo e temperatura (2001–2025)")

    ax1b = ax1.twinx()
    ax1b.spines["top"].set_visible(False)
    ax1b.grid(False)
    l1 = ax1b.plot(x, clima["Tmed_C"], color=RED, marker="o", lw=2.2, ms=6, label="T média (°C)")
    ax1b.set_ylabel("Temperatura média anual (°C)", color=RED)
    ax1b.tick_params(axis="y", labelcolor=RED)
    ax1b.set_ylim(14, 25)
    for xi, tm in zip(x, clima["Tmed_C"]):
        ax1b.annotate(f"{tm:.1f}°", (xi, tm), textcoords="offset points", xytext=(0, 7),
                      ha="center", fontsize=7.5, color=RED, fontweight="bold")

    # Combinar legendas
    h1, lb1 = ax1.get_legend_handles_labels()
    h2, lb2 = ax1b.get_legend_handles_labels()
    ax1.legend(h1 + h2, lb1 + lb2, loc="upper left", frameon=True, facecolor="white", framealpha=0.9)

    # Painel B: Geadas (dias/ano Tmin <= 2 C e probabilidade anual %)
    colors_g = [NAVY if p >= 90 else (BLUE if p >= 75 else TEAL) for p in geada["prob_anual_2c_pct"]]
    bars = ax2.bar(x, geada["dias_ano_2c_med"], color=colors_g, alpha=0.88, width=0.58,
                   label="Dias/ano com Tmin ≤ 2 °C")
    ax2.set_xticks(x)
    ax2.set_xticklabels(labels, fontsize=7.5, rotation=28, ha="right")
    ax2.set_ylabel("Frequência média (dias ano⁻¹)")
    ax2.set_ylim(0, 20.5)
    ax2.set_title("(B) Climatologia de geadas (Tmin ≤ 2 °C) e 1ª ocorrência mediana")

    for xi, d_ano, p_ano, med_dt in zip(x, geada["dias_ano_2c_med"], geada["prob_anual_2c_pct"], geada["prim_geada_2c_mediana"]):
        ax2.annotate(f"{d_ano:.1f} d\n({p_ano:.0f}%)", (xi, d_ano),
                     textcoords="offset points", xytext=(0, 4), ha="center", fontsize=7.4, fontweight="bold", color=NAVY)

    ax2b = ax2.twinx()
    ax2b.spines["top"].set_visible(False)
    ax2b.grid(False)
    ax2b.plot(x, geada["Tmin_abs_25anos"], color=RED, marker="s", lw=1.8, ls="--", ms=5,
              label="Tmin absoluta 25 anos (°C)")
    ax2b.axhline(0, color=SLATE, lw=0.9, ls=":")
    ax2b.set_ylabel("Temperatura mínima absoluta (°C)", color=RED)
    ax2b.tick_params(axis="y", labelcolor=RED)
    ax2b.set_ylim(-7.5, 3.0)

    # Caixa com 1a geada mediana nos extremos
    txt_box = (
        f"1ª geada mediana (Tmin ≤ 2 °C):\n"
        f"• Palmas (Cfb): {geada.iloc[0]['prim_geada_2c_mediana']} (Tmin abs {geada.iloc[0]['Tmin_abs_25anos']:.1f} °C)\n"
        f"• P. Branco/F. Beltrão: {geada.iloc[3]['prim_geada_2c_mediana']}–{geada.iloc[5]['prim_geada_2c_mediana']}\n"
        f"• Capanema (Cfa): {geada.iloc[-1]['prim_geada_2c_mediana']} (Tmin abs +{geada.iloc[-1]['Tmin_abs_25anos']:.1f} °C)"
    )
    ax2.text(0.98, 0.96, txt_box, transform=ax2.transAxes, ha="right", va="top", fontsize=7.6,
             bbox=dict(boxstyle="round,pad=0.4", facecolor=BG_LIGHT, edgecolor=LIGHT_GRAY))

    h1, lb1 = ax2.get_legend_handles_labels()
    h2, lb2 = ax2b.get_legend_handles_labels()
    ax2.legend(h1 + h2, lb1 + lb2, loc="upper center", bbox_to_anchor=(0.45, 0.78),
               frameon=True, facecolor="white", framealpha=0.95)

    fig.suptitle("Caracterização Climática e Risco Térmico nos 10 Municípios do Sudoeste do Paraná", y=1.02)
    save_fig(fig, "fig01_gradiente_climatico_geadas.png")


# =====================================================================
# FIG 02 - Soja: Curvas Regionais por Data + Heatmap 10x11
# =====================================================================
def fig02_soja_datas_gradiente():
    reg = load_csv("soja_resumo_por_data_regional.csv")
    md = load_csv("soja_resumo_mun_data.csv")
    sim = load_csv("soja_simulacoes_base.csv")
    datas = list(reg["data_sem_mmdd"])
    x = np.arange(len(datas))
    q_df = sim.groupby("data_sem_mmdd")["PA"].agg(
        PA_p20=lambda s: np.percentile(s, 20),
        PA_p80=lambda s: np.percentile(s, 80),
    ).reindex(datas)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.0, 5.4), gridspec_kw={"width_ratios": [1.05, 1.15], "wspace": 0.25})

    # Painel A: PPf, PA produtorio (P20-P80), PA etapa unica
    ax1.fill_between(x, q_df["PA_p20"].values, q_df["PA_p80"].values, color=GREEN, alpha=0.18,
                     label="PA faixa interquantílica (P20–P80)")
    ax1.plot(x, reg["PPf_med"], color=NAVY, marker="o", lw=2.2, ms=5.5, label="PPf (Potencial)")
    ax1.plot(x, reg["PA_unica_med"], color=AMBER, marker="^", lw=1.8, ls="--", ms=5, label="PA Etapa única (ky = 0,85)")
    ax1.plot(x, reg["PA_med"], color=GREEN, marker="s", lw=2.5, ms=6, label="PA Produtório (Base AD=1,0)")

    # Destacar data otima regional (01/11-11/11)
    idx_opt = int(reg["PA_med"].idxmax())
    ax1.axvline(idx_opt, color=GREEN, ls=":", lw=1.2, alpha=0.7)
    ax1.annotate(f"Pico PA: {reg.loc[idx_opt, 'data_sem_mmdd']}\n({reg.loc[idx_opt, 'PA_med']:.0f} kg/ha)\nVértice quad.: 28/10",
                 xy=(idx_opt, reg.loc[idx_opt, "PA_med"]),
                 xytext=(idx_opt - 3.6, reg.loc[idx_opt, "PA_med"] - 950),
                 arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.2),
                 fontsize=8.0, fontweight="bold", color=GREEN,
                 bbox=dict(boxstyle="round,pad=0.35", facecolor="white", edgecolor=GREEN, alpha=0.92))

    ax1.set_xticks(x)
    ax1.set_xticklabels(datas, rotation=35, ha="right")
    ax1.set_xlabel("Data decendial de semeadura")
    ax1.set_ylabel("Produtividade (kg ha⁻¹)")
    ax1.set_ylim(2000, 5850)
    ax1.set_title("(A) Soja — Produtividade regional por data (24 safras)")
    ax1.legend(loc="lower left", frameon=True, facecolor="white", framealpha=0.92, fontsize=8.0)

    # Painel B: Heatmap PA (10 municipios x 11 datas)
    piv_pa = md.pivot(index="municipio", columns="data_sem_mmdd", values="PA_med").reindex(index=MUN_ORDER, columns=datas)
    piv_g = md.pivot(index="municipio", columns="data_sem_mmdd", values="prob_geada_2c_pct").reindex(index=MUN_ORDER, columns=datas)

    im = ax2.imshow(piv_pa.values, cmap="YlGn", aspect="auto", vmin=3000, vmax=4450)
    ax2.set_xticks(np.arange(len(datas)))
    ax2.set_xticklabels(datas, rotation=35, ha="right", fontsize=8.2)
    ax2.set_yticks(np.arange(len(MUN_ORDER)))
    ax2.set_yticklabels([f"{m}" for m in MUN_ORDER], fontsize=8.5)
    ax2.set_xlabel("Data decendial de semeadura")
    ax2.set_title("(B) PA média da Soja (kg ha⁻¹) por município × data")
    ax2.grid(False)

    for i in range(len(MUN_ORDER)):
        row_vals = piv_pa.values[i]
        best_j = int(np.nanargmax(row_vals))
        for j in range(len(datas)):
            val = row_vals[j]
            g_pct = piv_g.values[i, j]
            txt_color = "white" if val > 4000 else "#1E293B"
            lbl = f"{val:.0f}"
            if j == best_j:
                lbl = f"★{val:.0f}"
            ax2.text(j, i, lbl, ha="center", va="center", fontsize=6.9,
                     fontweight="bold" if j == best_j else "normal", color=txt_color)
            if g_pct > 20.0:
                ax2.plot(j + 0.34, i - 0.30, marker="^", color=RED, ms=4.5)

    cbar = fig.colorbar(im, ax=ax2, fraction=0.042, pad=0.02)
    cbar.set_label("PA média (kg ha⁻¹)", fontsize=8.5)
    ax2.text(0.0, -0.19, "★ Data ótima por município   ▲ Risco de geada tardia > 20% (Tmin ≤ 2 °C)",
             transform=ax2.transAxes, fontsize=7.8, color=SLATE)

    fig.suptitle("Simulação MZA-FAO para a Soja (Ciclo 125 d · AD = 1,0 mm/cm · 2001/02–2024/25)", y=1.02)
    save_fig(fig, "fig02_soja_datas_gradiente.png")


# =====================================================================
# FIG 03 - Soja: Produtorio vs Etapa Unica & Propagacao de Qg da P1
# =====================================================================
def fig03_soja_estrutura_e_qg_p1():
    sim = load_csv("soja_simulacoes_base.csv")
    prop = load_csv("soja_propagacao_qg_p1.csv")
    qg_unif = load_csv("sensibilidade_qg_p1_unificada.csv")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.2), gridspec_kw={"wspace": 0.28})

    # Painel A: Produtorio vs Etapa Unica
    sc = ax1.scatter(sim["PA"], sim["PA_unica"], c=sim["EC"], cmap="viridis_r",
                     s=10, alpha=0.55, edgecolors="none", vmin=0.1, vmax=1.0)
    lim = [0, 6000]
    ax1.plot(lim, lim, color=RED, ls="--", lw=1.4, label="Linha 1:1")
    ax1.set_xlim(0, 5900)
    ax1.set_ylim(0, 5900)
    ax1.set_xlabel("PA — Produtório por estádios (kg ha⁻¹)")
    ax1.set_ylabel("PA — Etapa única ky = 0,85 (kg ha⁻¹)")
    ax1.set_title("(A) Superestimativa da Etapa única frente ao Produtório")
    cbar = fig.colorbar(sc, ax=ax1, fraction=0.046, pad=0.02)
    cbar.set_label("Eficiência Climática (EC = PA/PPf)", fontsize=8.5)

    seca = sim[sim["EC"] <= 0.50]
    diff_med = (sim["PA_unica"] - sim["PA"]).mean()
    diff_seca = (seca["PA_unica"] - seca["PA"]).mean()
    ax1.text(0.04, 0.95,
             f"n = {len(sim):,} ciclos\n"
             f"Viés médio: +{diff_med:.0f} kg ha⁻¹\n"
             f"Seca severa (EC ≤ 0,50; n={len(seca)}):\n"
             f"  Viés = +{diff_seca:.0f} kg ha⁻¹",
             transform=ax1.transAxes, va="top", ha="left", fontsize=8.2,
             bbox=dict(boxstyle="round,pad=0.4", facecolor="white", edgecolor=LIGHT_GRAY, alpha=0.95))
    ax1.legend(loc="lower right", frameon=True, facecolor="white")

    # Painel B: Propagacao de Qg da P1 (dispersao BC + inset/barras de RRMSE)
    ax2.scatter(prop["PA_ref"], prop["PA_BC"], color=TEAL, s=9, alpha=0.35, edgecolors="none",
                label="Bristow-Campbell (BC)")
    ax2.plot([0, 5900], [0, 5900], color=RED, ls="--", lw=1.3, label="Linha 1:1")
    ax2.set_xlim(0, 5900)
    ax2.set_ylim(0, 5900)
    ax2.set_xlabel("PA referência — Qg BR-DWGD/calibrada (kg ha⁻¹)")
    ax2.set_ylabel("PA estimada — Qg Bristow-Campbell P1 (kg ha⁻¹)")
    ax2.set_title("(B) Conexão P1 → P3: Atenuação do erro de Qg no MZA-FAO")

    soja_qg = qg_unif[qg_unif["cultura"] == "Soja"].set_index("modelo_qg")
    txt_qg = (
        "Erro diário Qg (P1) ≈ 21–22%\n"
        "Erro propagado em PA da Soja (10 mun.):\n"
        f"• BC: RRMSE = {soja_qg.loc['BC', 'PA_RRMSE_pct']:.2f}% | R² = {soja_qg.loc['BC', 'PA_R2']:.4f}\n"
        f"• HG: RRMSE = {soja_qg.loc['HG', 'PA_RRMSE_pct']:.2f}% | R² = {soja_qg.loc['HG', 'PA_R2']:.4f}\n"
        f"• CD: RRMSE = {soja_qg.loc['CD', 'PA_RRMSE_pct']:.2f}% | R² = {soja_qg.loc['CD', 'PA_R2']:.4f}"
    )
    ax2.text(0.04, 0.95, txt_qg, transform=ax2.transAxes, va="top", ha="left", fontsize=8.0,
             bbox=dict(boxstyle="round,pad=0.4", facecolor=BG_LIGHT, edgecolor=TEAL, alpha=0.95))
    ax2.legend(loc="lower right", frameon=True, facecolor="white")

    fig.suptitle("Estrutura do Modelo MZA-FAO e Propagação da Radiação Solar Estimada (P1 → P3)", y=1.02)
    save_fig(fig, "fig03_soja_estrutura_e_qg_p1.png")


# =====================================================================
# FIG 04 - Milho 2a Safra: Curvas Regionais + Heatmap & Limite ZARC
# =====================================================================
def fig04_milho2_datas_geada_zarc():
    reg = load_csv("milho2_resumo_por_data_regional.csv")
    md = load_csv("milho2_resumo_mun_data.csv")
    zon = load_csv("zoneamento_municipal_consolidado_zarc.csv")
    datas = list(reg["data_sem_mmdd"])
    x = np.arange(len(datas))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.6, 5.4), gridspec_kw={"width_ratios": [1.02, 1.18], "wspace": 0.42})

    # Painel A: PPf, PA, PA_ajust_geada + risco de geada
    ax1.plot(x, reg["PPf_med"], color=NAVY, marker="o", lw=2.2, ms=5.5, label="PPf (−41,6 kg/ha/dia)")
    ax1.plot(x, reg["PA_med"], color=BLUE, marker="s", lw=2.2, ms=5.5, label="PA hídrica (−22,7 kg/ha/dia)")
    ax1.plot(x, reg["PA_ajust_geada_med"], color=GREEN, marker="D", lw=2.5, ms=5.8,
             label="PA ajustada p/ geada (−34,3 kg/ha/dia)")
    ax1.set_xticks(x)
    ax1.set_xticklabels(datas, rotation=30, ha="right")
    ax1.set_xlabel("Data decendial de semeadura (Milho 2ª safra)")
    ax1.set_ylabel("Produtividade (kg ha⁻¹)")
    ax1.set_ylim(1400, 7400)
    ax1.set_title("(A) Milho 2ª safra — Queda térmica/hídrica e risco de geada")

    ax1b = ax1.twinx()
    ax1b.spines["top"].set_visible(False)
    ax1b.grid(False)
    ax1b.fill_between(x, 0, reg["prob_geada_2c_ate_mat_pct"], color=RED, alpha=0.14)
    ax1b.plot(x, reg["prob_geada_2c_ate_mat_pct"], color=RED, marker="^", lw=1.8, ls="--", ms=5,
              label="Risco de geada Tmin ≤ 2 °C (%)")
    ax1b.axhline(20, color=RED, lw=1.0, ls=":", alpha=0.8)
    ax1b.text(0.15, 22, "Limiar ZARC 20%", color=RED, fontsize=7.6, fontweight="bold")
    ax1b.set_ylabel("Probabilidade de geada antes da maturação (%)", color=RED)
    ax1b.tick_params(axis="y", labelcolor=RED)
    ax1b.set_ylim(0, 65)

    h1, lb1 = ax1.get_legend_handles_labels()
    h2, lb2 = ax1b.get_legend_handles_labels()
    ax1.legend(h1 + h2, lb1 + lb2, loc="upper right", frameon=True, facecolor="white", framealpha=0.92, fontsize=7.6)

    # Painel B: Heatmap PA_ajust_geada + limiar 20% + limite ZARC
    piv_pa = md.pivot(index="municipio", columns="data_sem_mmdd", values="PA_ajust_geada_med").reindex(index=MUN_ORDER, columns=datas)
    piv_g = md.pivot(index="municipio", columns="data_sem_mmdd", values="prob_geada_2c_ate_mat_pct").reindex(index=MUN_ORDER, columns=datas)

    im = ax2.imshow(piv_pa.values, cmap="YlOrRd_r", aspect="auto", vmin=600, vmax=5300)
    ax2.set_xticks(np.arange(len(datas)))
    ax2.set_xticklabels(datas, rotation=30, ha="right", fontsize=8.3)
    ax2.set_yticks(np.arange(len(MUN_ORDER)))
    ax2.set_yticklabels(MUN_ORDER, fontsize=8.5)
    ax2.set_xlabel("Data decendial de semeadura")
    ax2.set_title("(B) PA ajustada por geada (kg ha⁻¹) e fronteira de risco 20%")
    ax2.grid(False)

    # Mapear ZARC limite oficial aproximado para indice da coluna
    zarc_map = {"10/02": 4, "20/02": 5, "10/03": 7}
    zon_idx = zon.set_index("municipio")
    for i, mun in enumerate(MUN_ORDER):
        z_lim = str(zon_idx.loc[mun, "milho_zarc_lim20"])
        for j in range(len(datas)):
            val = piv_pa.values[i, j]
            g_pct = piv_g.values[i, j]
            txt_color = "white" if val < 2200 else "#1E293B"
            ax2.text(j, i, f"{val:.0f}\n({g_pct:.0f}%)", ha="center", va="center", fontsize=6.4,
                     color=txt_color, fontweight="bold" if g_pct <= 20 else "normal")
            if g_pct > 20.0:
                ax2.add_patch(plt.Rectangle((j - 0.5, i - 0.5), 1, 1, fill=False,
                                            edgecolor="#7F1D1D", lw=0.6, hatch="///", alpha=0.35))
        if z_lim in zarc_map:
            zj = zarc_map[z_lim]
            ax2.plot([zj + 0.48, zj + 0.48], [i - 0.48, i + 0.48], color=NAVY, lw=3.0)

    cbar = fig.colorbar(im, ax=ax2, fraction=0.042, pad=0.02)
    cbar.set_label("PA ajustada por geada (kg ha⁻¹)", fontsize=8.5)
    ax2.text(0.0, -0.19, "Hachurado: risco de geada > 20%   |   Barra azul-marinho: limite oficial ZARC 20% (9/10 concordância exata)",
             transform=ax2.transAxes, fontsize=7.6, color=SLATE)

    fig.suptitle("Simulação MZA-FAO para o Milho 2ª Safra (Ciclo 120 d · Cc = 0,35 base · 2001–2025)", y=1.02)
    save_fig(fig, "fig04_milho2_datas_geada_zarc.png")


# =====================================================================
# FIG 05 - Sucessao Soja -> Milho 2a Safra (Trade-off e Ganho por Mun.)
# =====================================================================
def fig05_sucessao_soja_milho2():
    sreg = load_csv("sucessao_resumo_regional.csv")
    smun = load_csv("sucessao_resumo_municipios.csv")
    smun["municipio"] = pd.Categorical(smun["municipio"], categories=MUN_ORDER, ordered=True)
    smun = smun.sort_values("municipio")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.0, 5.4), gridspec_kw={"wspace": 0.26})

    # Painel A: Barras empilhadas regional
    x = np.arange(len(sreg))
    ax1.bar(x, sreg["PA_soja_med"], width=0.62, color=GREEN, alpha=0.88, label="PA Soja (1ª safra)")
    ax1.bar(x, sreg["PA_milho_geada_med"], bottom=sreg["PA_soja_med"], width=0.62,
            color=AMBER, alpha=0.88, label="PA Milho 2ª safra (ajust. geada)")

    for xi, tot in zip(x, sreg["PA_total_geada_med"]):
        ax1.text(xi, tot + 120, f"{tot:.0f}", ha="center", va="bottom", fontsize=7.4, fontweight="bold", color=NAVY)

    # Destacar 01/10 (segura) e 11/11 (otima soja isolada)
    idx_seg = list(sreg["data_sem_soja_mmdd"]).index("01/10")
    idx_iso = list(sreg["data_sem_soja_mmdd"]).index("11/11")
    ax1.annotate("Janela segura\n(risco ≤ 7%)", xy=(idx_seg, sreg.loc[idx_seg, "PA_total_geada_med"] + 380),
                 xytext=(idx_seg + 0.6, 8700), ha="center", fontsize=7.8, fontweight="bold", color=TEAL,
                 arrowprops=dict(arrowstyle="->", color=TEAL, lw=1.2),
                 bbox=dict(boxstyle="round,pad=0.3", facecolor="white", edgecolor=TEAL))
    ax1.annotate("Ótima soja isolada\n(milho 20/03: 49% geada)", xy=(idx_iso, sreg.loc[idx_iso, "PA_total_geada_med"] + 380),
                 xytext=(idx_iso - 0.5, 7650), ha="center", fontsize=7.6, fontweight="bold", color=RED,
                 arrowprops=dict(arrowstyle="->", color=RED, lw=1.2),
                 bbox=dict(boxstyle="round,pad=0.3", facecolor="white", edgecolor=RED))

    ax1.set_xticks(x)
    ax1.set_xticklabels([f"{s}\n({m})" for s, m in zip(sreg["data_sem_soja_mmdd"], sreg["data_sem_milho_tipica"])],
                        fontsize=7.3)
    ax1.set_xlabel("Data de semeadura da Soja (e data resultante do Milho 2ª safra, +130 d)")
    ax1.set_ylabel("Produtividade acumulada do sistema (kg ha⁻¹)")
    ax1.set_ylim(0, 9600)
    ax1.set_title("(A) Trade-off da sucessão: −30,5 kg ha⁻¹ dia⁻¹ de atraso")

    ax1b = ax1.twinx()
    ax1b.spines["top"].set_visible(False)
    ax1b.grid(False)
    ax1b.plot(x, sreg["prob_geada_milho_2c_pct"], color=RED, marker="^", lw=1.8, ls="--", ms=5,
              label="Risco de geada no Milho (%)")
    ax1b.set_ylabel("Risco de geada no Milho 2ª safra (%)", color=RED)
    ax1b.tick_params(axis="y", labelcolor=RED)
    ax1b.set_ylim(0, 105)

    h1, lb1 = ax1.get_legend_handles_labels()
    h2, lb2 = ax1b.get_legend_handles_labels()
    ax1.legend(h1 + h2, lb1 + lb2, loc="upper right", frameon=True, facecolor="white", fontsize=7.6)

    # Painel B: Comparacao por municipio (Otima soja isolada vs Otima sucessao)
    xm = np.arange(len(MUN_ORDER))
    w = 0.36
    ax2.bar(xm - w/2, smun["PA_total_na_opt_soja"], w, color=SLATE, alpha=0.72,
            label="Na data ótima da Soja isolada")
    ax2.bar(xm + w/2, smun["PA_total_na_opt_sis"], w, color=TEAL, alpha=0.90,
            label="Na data ótima da Sucessão")

    for xi, y_iso, y_sis, ganho, mun in zip(xm, smun["PA_total_na_opt_soja"], smun["PA_total_na_opt_sis"],
                                            smun["ganho_antecipacao_kg_ha"], smun["municipio"]):
        lbl = "Inapta\n(geada)" if mun == "Palmas" else f"+{ganho:.0f}"
        col = RED if mun == "Palmas" else TEAL
        ax2.text(xi + w/2, y_sis + 110, lbl, ha="center", va="bottom", fontsize=7.4, fontweight="bold", color=col)

    ax2.set_xticks(xm)
    ax2.set_xticklabels([MUN_SHORT[m] for m in MUN_ORDER], rotation=28, ha="right", fontsize=8.3)
    ax2.set_ylabel("PA total ajustada por geada (kg ha⁻¹)")
    ax2.set_ylim(0, 9600)
    ax2.set_title("(B) Ganho líquido da antecipação da soja por município")
    ax2.legend(loc="lower right", frameon=True, facecolor="white", fontsize=8.2)

    fig.suptitle("Sistema Acoplado de Sucessão Soja (125 d) → Milho 2ª Safra (120 d · +5 d operacionais)", y=1.02)
    save_fig(fig, "fig05_sucessao_soja_milho2.png")


# =====================================================================
# FIG 06 - Inversao Altitudinal (C3 Verao vs C4 Outono/Inverno)
# =====================================================================
def fig06_inversao_altitudinal_soja_milho():
    s_mun = load_csv("soja_resumo_municipios.csv")
    m_mun = load_csv("milho2_resumo_municipios.csv")
    sim_s = load_csv("soja_simulacoes_base.csv")
    sim_m = load_csv("milho2_simulacoes_base.csv")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.8, 5.2), gridspec_kw={"wspace": 0.26})

    # Painel A: Regressoes altitudinais (Soja vs Milho)
    alt = s_mun["alt_m"].values
    ax1.scatter(alt, s_mun["PPf_media_11datas"], color=GREEN, marker="o", s=45, alpha=0.45, label="Soja PPf (−30 kg/ha/100m)")
    ax1.scatter(alt, s_mun["PA_media_11datas"], color=GREEN, marker="s", s=65, edgecolor="white", lw=0.6,
                label="Soja PA (+80,6 kg/ha/100m; r=+0,88)")
    ax1.scatter(alt, m_mun["PPf_media_9datas"], color=AMBER, marker="o", s=45, alpha=0.45, label="Milho PPf (−245 kg/ha/100m)")
    ax1.scatter(alt, m_mun["PA_ajust_geada_9datas"], color=RED, marker="D", s=65, edgecolor="white", lw=0.6,
                label="Milho PA geada (−180,8 kg/ha/100m; r=−0,91)")

    xs = np.linspace(250, 1230, 100)
    for y_vals, col, ls in [
        (s_mun["PPf_media_11datas"].values, GREEN, ":"),
        (s_mun["PA_media_11datas"].values, GREEN, "-"),
        (m_mun["PPf_media_9datas"].values, AMBER, ":"),
        (m_mun["PA_ajust_geada_9datas"].values, RED, "-"),
    ]:
        coef = np.polyfit(alt, y_vals, 1)
        ax1.plot(xs, np.polyval(coef, xs), color=col, ls=ls, lw=1.9)

    # Anotar extremos
    for df_ref, col_y, off_p, off_c in [
        (s_mun, "PA_media_11datas", (0, 9), (14, -15)),
        (m_mun, "PA_ajust_geada_9datas", (0, -15), (14, 10)),
    ]:
        for target_m, off in [("Palmas", off_p), ("Capanema", off_c)]:
            row = df_ref[df_ref["municipio"] == target_m].iloc[0]
            ax1.annotate(target_m, (row["alt_m"], row[col_y]), textcoords="offset points",
                         xytext=off, ha="center", fontsize=7.6, fontweight="bold", color=SLATE)

    ax1.set_xlabel("Altitude do município (m)")
    ax1.set_ylabel("Produtividade média (kg ha⁻¹)")
    ax1.set_ylim(1500, 6450)
    ax1.set_title("(A) Inversão do gradiente altitudinal: C3 verão vs C4 outono")
    ax1.legend(loc="lower left", frameon=True, facecolor="white", framealpha=0.92, fontsize=7.7)

    # Painel B: Boxplots na janela ZARC (Soja Out-Nov vs Milho Jan-Fev)
    soja_z = sim_s[sim_s["data_sem_mmdd"].isin(["01/10", "11/10", "21/10", "01/11", "11/11", "21/11"])]
    milho_z = sim_m[sim_m["data_sem_mmdd"].isin(["01/01", "11/01", "21/01", "01/02", "11/02", "21/02"])]

    pos = np.arange(len(MUN_ORDER))
    data_s = [soja_z[soja_z["municipio"] == m]["PA"].values for m in MUN_ORDER]
    data_m = [milho_z[milho_z["municipio"] == m]["PA_ajust_geada"].values for m in MUN_ORDER]

    bp1 = ax2.boxplot(data_s, positions=pos - 0.18, widths=0.30, patch_artist=True, showfliers=False,
                      medianprops=dict(color="white", lw=1.4),
                      boxprops=dict(facecolor=GREEN, alpha=0.82, edgecolor=NAVY, lw=0.7),
                      whiskerprops=dict(color=GREEN, lw=0.9), capprops=dict(color=GREEN, lw=0.9))
    bp2 = ax2.boxplot(data_m, positions=pos + 0.18, widths=0.30, patch_artist=True, showfliers=False,
                      medianprops=dict(color="white", lw=1.4),
                      boxprops=dict(facecolor=AMBER, alpha=0.85, edgecolor=NAVY, lw=0.7),
                      whiskerprops=dict(color=AMBER, lw=0.9), capprops=dict(color=AMBER, lw=0.9))

    ax2.set_xticks(pos)
    ax2.set_xticklabels([MUN_SHORT[m] for m in MUN_ORDER], rotation=28, ha="right", fontsize=8.2)
    ax2.set_ylabel("PA na janela ZARC (kg ha⁻¹)")
    ax2.set_ylim(0, 7400)
    ax2.set_title("(B) Distribuição interanual na janela ZARC (Palmas → Capanema)")
    ax2.legend([Patch(facecolor=GREEN, alpha=0.82, edgecolor=NAVY),
                Patch(facecolor=AMBER, alpha=0.85, edgecolor=NAVY)],
               ["Soja (out–nov · PA)", "Milho 2ª safra (jan–fev · PA geada)"],
               loc="lower left", frameon=True, facecolor="white", fontsize=8.2)

    fig.suptitle("Efeito da Altitude (276–1.199 m) na Produtividade Atingível de Soja e Milho 2ª Safra", y=1.02)
    save_fig(fig, "fig06_inversao_altitudinal_soja_milho.png")


# =====================================================================
# FIG 07 - Variabilidade Interanual e Fases ENOS (NOAA CPC ONI)
# =====================================================================
def fig07_variabilidade_interanual_enos():
    es = load_csv("enos_soja_por_safra_regional.csv")
    em = load_csv("enos_milho2_por_safra_regional.csv")
    ef = load_csv("enos_resumo_fases.csv")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.0, 5.2), gridspec_kw={"width_ratios": [1.35, 1.0], "wspace": 0.25})

    fase_col = {"El Niño": RED, "Neutro": SLATE, "La Niña": BLUE}

    # Painel A: Serie historica da Soja colorida por fase ENOS + ONI
    x = np.arange(len(es))
    bar_cols = [fase_col[f] for f in es["fase_ENOS"]]
    ax1.bar(x, es["PA"], color=bar_cols, alpha=0.85, width=0.72)
    ax1.axhline(es["PA"].mean(), color=NAVY, ls="--", lw=1.1, label=f"Média 24 safras ({es['PA'].mean():.0f} kg/ha)")

    # Destacar extremos
    for idx_e, dy in [(int(es["PA"].idxmin()), 260), (int(es["PA"].idxmax()), 120)]:
        ax1.annotate(f"{es.loc[idx_e, 'safra']}\n({es.loc[idx_e, 'PA']:.0f})",
                     xy=(idx_e, es.loc[idx_e, "PA"]),
                     xytext=(idx_e, es.loc[idx_e, "PA"] + dy),
                     ha="center", fontsize=7.2, fontweight="bold", color=NAVY,
                     arrowprops=dict(arrowstyle="->", lw=0.8, color=NAVY))

    ax1.set_xticks(x[::2])
    ax1.set_xticklabels(es["safra"].iloc[::2], rotation=40, ha="right", fontsize=7.8)
    ax1.set_ylabel("PA média regional da Soja — ZARC (kg ha⁻¹)")
    ax1.set_ylim(0, 6250)
    ax1.set_title("(A) Série histórica da Soja (2001/02–2024/25) por fase ENOS")

    ax1b = ax1.twinx()
    ax1b.spines["top"].set_visible(False)
    ax1b.grid(False)
    ax1b.plot(x, es["ONI_verao_NDJ_DJF"], color=NAVY, marker="o", lw=1.4, ms=3.5, alpha=0.75, label="ONI verão (NDJ–DJF)")
    ax1b.axhline(0, color=SLATE, lw=0.7, ls=":")
    ax1b.set_ylabel("Índice ONI (°C)", color=NAVY)
    ax1b.set_ylim(-2.6, 3.0)

    leg_el = [
        Patch(facecolor=RED, alpha=0.85, label="El Niño (n=9)"),
        Patch(facecolor=SLATE, alpha=0.85, label="Neutro (n=6)"),
        Patch(facecolor=BLUE, alpha=0.85, label="La Niña (n=9)"),
        Line2D([0], [0], color=NAVY, marker="o", lw=1.4, ms=4, label="ONI (NDJ–DJF)"),
    ]
    ax1.legend(handles=leg_el, loc="upper left", ncol=2, frameon=True, facecolor="white", fontsize=7.6)

    # Painel B: Comparacao por fase ENOS (Soja e Milho 2a safra)
    fases = ["El Niño", "Neutro", "La Niña"]
    s_vals = [es[es["fase_ENOS"] == f]["PA"].values for f in fases]
    m_vals = [em[em["fase_ENOS_outono"] == f]["PA_ajust_geada"].values for f in fases]

    pos = np.arange(3)
    w = 0.32
    s_means = [np.mean(v) for v in s_vals]
    s_stds = [np.std(v, ddof=1) for v in s_vals]
    m_means = [np.mean(v) for v in m_vals]
    m_stds = [np.std(v, ddof=1) for v in m_vals]

    ax2.bar(pos - w/2, s_means, w, yerr=s_stds, capsize=4, color=GREEN, alpha=0.85, label="Soja (ZARC Out–Nov)")
    ax2.bar(pos + w/2, m_means, w, yerr=m_stds, capsize=4, color=AMBER, alpha=0.88, label="Milho 2ª safra (ZARC Jan–Fev)")

    for i in range(3):
        ax2.text(pos[i] - w/2, s_means[i] + s_stds[i] + 90, f"{s_means[i]:.0f}", ha="center",
                 fontsize=8.0, fontweight="bold", color=GREEN)
        ax2.text(pos[i] + w/2, m_means[i] + m_stds[i] + 90, f"{m_means[i]:.0f}", ha="center",
                 fontsize=8.0, fontweight="bold", color=ORANGE)

    ax2.set_xticks(pos)
    ax2.set_xticklabels(["El Niño\n(ONI ≥ +0,5)", "Neutro\n(−0,5 a +0,5)", "La Niña\n(ONI ≤ −0,5)"])
    ax2.set_ylabel("PA média ± DP (kg ha⁻¹)")
    ax2.set_ylim(0, 6200)
    ax2.set_title("(B) Impacto das fases ENOS na produtividade atingível")
    ax2.legend(loc="upper right", frameon=True, facecolor="white", fontsize=8.0)

    ax2.text(0.03, 0.04,
             "Soja: El Niño → La Niña = −860 kg/ha (−20,6%; p < 10⁻²⁵)\n"
             "Seca severa (EC ≤ 0,5): 5,2% (El Niño) vs 35,0% (La Niña)",
             transform=ax2.transAxes, fontsize=7.6,
             bbox=dict(boxstyle="round,pad=0.35", facecolor=BG_LIGHT, edgecolor=LIGHT_GRAY))

    fig.suptitle("Variabilidade Interanual e Modulação pelo ENOS (NOAA CPC ONI · 2001–2025)", y=1.02)
    save_fig(fig, "fig07_variabilidade_interanual_enos.png")


# =====================================================================
# FIG 08 - Validacao IBGE/PAM (SIDRA) e Decomposicao de Yield Gap
# =====================================================================
def fig08_validacao_ibge_yield_gap():
    sreg = load_csv("validacao_ibge_series_regionais.csv")
    ea_m = load_csv("validacao_ibge_ea_yield_gap_municipios.csv")
    cc_df = load_csv("sensibilidade_cc_milho2.csv")

    s_soja = sreg[sreg["cultura"] == "Soja"].sort_values("ano_ibge")
    s_milho = sreg[sreg["cultura"] == "Milho_2a"].sort_values("ano_ibge")
    ea_s = ea_m[ea_m["cultura"] == "Soja"].copy()
    ea_s["municipio"] = pd.Categorical(ea_s["municipio"], categories=MUN_ORDER, ordered=True)
    ea_s = ea_s.sort_values("municipio")

    fig, axes = plt.subplots(2, 2, figsize=(13.8, 9.2), gridspec_kw={"wspace": 0.24, "hspace": 0.34})
    (ax1, ax2), (ax3, ax4) = axes

    # (A) Serie temporal Soja: PO bruto + tendencia + PA produtorio vs etapa unica
    ax1.plot(s_soja["ano_ibge"], s_soja["PO_media"], color=NAVY, marker="o", lw=2.0, ms=4.5, label="PO IBGE/PAM (bruta)")
    ax1.plot(s_soja["ano_ibge"], s_soja["PO_tendencia"], color=NAVY, ls=":", lw=1.4, label="Tendência (+56,6 kg/ha/ano)")
    ax1.plot(s_soja["ano_ibge"], s_soja["PA"], color=GREEN, marker="s", lw=2.0, ms=4.2, label="PA MZA-FAO (Produtório)")
    ax1.plot(s_soja["ano_ibge"], s_soja["PA_unica"], color=AMBER, ls="--", lw=1.6, label="PA Etapa única (viés +1.030)")
    ax1.set_xlabel("Ano da colheita (IBGE/PAM)")
    ax1.set_ylabel("Produtividade (kg ha⁻¹)")
    ax1.set_ylim(1000, 5600)
    ax1.set_title("(A) Soja — Série regional IBGE/PAM vs MZA-FAO (2002–2025)")
    ax1.legend(loc="lower right", frameon=True, facecolor="white", fontsize=7.6)

    # (B) Dispersao Soja PA vs PO_2025 (sem tendencia)
    ax2.scatter(s_soja["PA"], s_soja["PO_2025"], color=GREEN, s=55, edgecolor="white", lw=0.7, zorder=4)
    lim = [1400, 5200]
    ax2.plot(lim, lim, color=RED, ls="--", lw=1.3, label="Linha 1:1")
    coef = np.polyfit(s_soja["PA"], s_soja["PO_2025"], 1)
    xs = np.linspace(1600, 5000, 100)
    ax2.plot(xs, np.polyval(coef, xs), color=NAVY, lw=1.6, label="Regressão linear")

    for _, row in s_soja.iterrows():
        if row["ano_ibge"] in [2005, 2006, 2012, 2022, 2023, 2025]:
            ax2.annotate(str(int(row["ano_ibge"])), (row["PA"], row["PO_2025"]),
                         textcoords="offset points", xytext=(5, 4), fontsize=7.4, color=SLATE, fontweight="bold")

    ax2.set_xlim(1400, 5200)
    ax2.set_ylim(1400, 5200)
    ax2.set_xlabel("PA simulada — Produtório (kg ha⁻¹)")
    ax2.set_ylabel("PO sem tendência — patamar 2025 (kg ha⁻¹)")
    ax2.set_title("(B) Validação regional da Soja após remoção da tendência")
    ax2.text(0.04, 0.95,
             "r = 0,832 (p = 4,8×10⁻⁷)\nR² = 0,692 | ρ = 0,755\nd Willmott = 0,884 (Muito Bom)\nRMSE = 506 kg ha⁻¹ | Viés = +151",
             transform=ax2.transAxes, va="top", fontsize=8.0,
             bbox=dict(boxstyle="round,pad=0.38", facecolor=BG_LIGHT, edgecolor=GREEN))
    ax2.legend(loc="lower right", frameon=True, facecolor="white", fontsize=8.0)

    # (C) Decomposicao Yield Gap Soja (2016-2025)
    xm = np.arange(len(MUN_ORDER))
    po_rec = ea_s["PO_media_2016_2025"].values
    yg_man = np.maximum(ea_s["YG_manejo_2016_2025"].values, 0)
    yg_hid = ea_s["YG_hidrico_hist"].values
    ea_rec = ea_s["EA_2016_2025"].values

    ax3.bar(xm, po_rec, color=GREEN, alpha=0.88, width=0.62, label="PO observada (2016–2025)")
    ax3.bar(xm, yg_man, bottom=po_rec, color=AMBER, alpha=0.88, width=0.62, label="YG manejo (PA − PO)")
    ax3.bar(xm, yg_hid, bottom=po_rec + yg_man, color=LIGHT_GRAY, edgecolor=SLATE, lw=0.6, width=0.62,
            label="YG hídrico (PPf − PA)")

    for xi, tot, ea_v in zip(xm, po_rec + yg_man + yg_hid, ea_rec):
        ax3.text(xi, tot + 90, f"{ea_v:.2f}", ha="center", va="bottom", fontsize=7.6, fontweight="bold", color=NAVY)

    ax3.set_xticks(xm)
    ax3.set_xticklabels([MUN_SHORT[m] for m in MUN_ORDER], rotation=28, ha="right", fontsize=8.2)
    ax3.set_ylabel("Produtividade / Lacuna (kg ha⁻¹)")
    ax3.set_ylim(0, 6200)
    ax3.set_title("(C) Yield Gap na Soja (2016–2025 · EA no topo das barras)")
    ax3.legend(loc="lower right", frameon=True, facecolor="white", fontsize=7.6)

    # (D) Serie temporal Milho 2a safra (PO vs PA Cc=0,35 vs Cc=0,50)
    fator_cc50 = 0.50 / 0.35
    ax4.plot(s_milho["ano_ibge"], s_milho["PO_media"], color=NAVY, marker="o", lw=2.0, ms=4.5, label="PO IBGE/PAM (9 mun.)")
    ax4.plot(s_milho["ano_ibge"], s_milho["PO_tendencia"], color=NAVY, ls=":", lw=1.4, label="Tendência (+113,6 kg/ha/ano)")
    ax4.plot(s_milho["ano_ibge"], s_milho["PA_ref"], color=AMBER, marker="s", lw=1.8, ms=4.0,
             label="PA geada (Cc = 0,35 base)")
    ax4.plot(s_milho["ano_ibge"], s_milho["PA_ref"] * fator_cc50, color=TEAL, marker="^", lw=2.0, ms=4.2,
             label="PA geada (Cc = 0,50 calibrado)")
    ax4.set_xlabel("Ano da colheita (IBGE/PAM)")
    ax4.set_ylabel("Produtividade (kg ha⁻¹)")
    ax4.set_ylim(500, 8200)
    ax4.set_title("(D) Milho 2ª safra — IBGE/PAM vs MZA-FAO (2003–2025)")
    ax4.text(0.03, 0.95,
             "r(PA_geada, I_PO) = 0,499 (p = 0,015)\nCc = 0,50 reduz RMSE de 2.314 → 1.562 kg/ha\nPalmas: 1 registro (15 ha) em 23 anos",
             transform=ax4.transAxes, va="top", fontsize=7.8,
             bbox=dict(boxstyle="round,pad=0.35", facecolor=BG_LIGHT, edgecolor=TEAL))
    ax4.legend(loc="lower right", frameon=True, facecolor="white", fontsize=7.5)

    fig.suptitle("Validação Empírica com IBGE/PAM (SIDRA 2002–2025) e Análise de Lacunas de Produtividade", y=0.99)
    save_fig(fig, "fig08_validacao_ibge_yield_gap.png")


# =====================================================================
# FIG 09 - Sensibilidade: AD/PTF, ETo (P2->P3), Cc Milho e ky Maturacao
# =====================================================================
def fig09_sensibilidade_ad_eto_cc_ky():
    ad_m = load_csv("sensibilidade_ad_cad_municipios.csv")
    eto_m = load_csv("sensibilidade_eto_municipios.csv")
    cc_df = load_csv("sensibilidade_cc_milho2.csv")
    ky_r = load_csv("sensibilidade_ky_maturacao_milho_resumo.csv")

    fig, axes = plt.subplots(2, 2, figsize=(13.8, 9.0), gridspec_kw={"wspace": 0.26, "hspace": 0.35})
    (ax1, ax2), (ax3, ax4) = axes

    # (A) Sensibilidade a AD (0,8 vs 1,2 mm/cm) por municipio
    xm = np.arange(len(MUN_ORDER))
    for cult, col, off, lbl in [("Soja", GREEN, -0.18, "Soja (Δ médio +5,22%)"),
                                ("Milho_2a", AMBER, +0.18, "Milho 2ª safra (Δ médio +4,19%)")]:
        sub = ad_m[ad_m["cultura"] == cult]
        d08 = sub[sub["cenario"] == "AD_0.8"].set_index("municipio").reindex(MUN_ORDER)["delta_PA_pct"].values
        d12 = sub[sub["cenario"] == "AD_1.2"].set_index("municipio").reindex(MUN_ORDER)["delta_PA_pct"].values
        amp = d12 - d08
        ax1.bar(xm + off, amp, width=0.34, color=col, alpha=0.88, label=lbl)

    ax1.set_xticks(xm)
    ax1.set_xticklabels([MUN_SHORT[m] for m in MUN_ORDER], rotation=28, ha="right", fontsize=8.0)
    ax1.set_ylabel("Amplitude ΔPA de AD=0,8 → 1,2 (%)")
    ax1.set_ylim(0, 7.2)
    ax1.set_title("(A) Sensibilidade à Água Disponível (AD 0,8–1,2 mm/cm)")
    ax1.legend(loc="upper left", frameon=True, facecolor="white", fontsize=8.0)

    # (B) Conexao P2 -> P3: ETo POWER e Hargreaves vs Xavier PM por municipio (Soja)
    sub_e = eto_m[eto_m["cultura"] == "Soja"]
    pw = sub_e[sub_e["fonte_eto"] == "ETo_POWER"].set_index("municipio").reindex(MUN_ORDER)["delta_PA_pct"].values
    hs = sub_e[sub_e["fonte_eto"] == "ETo_HS"].set_index("municipio").reindex(MUN_ORDER)["delta_PA_pct"].values
    ax2.axhline(0, color=NAVY, lw=1.0)
    ax2.bar(xm - 0.18, pw, width=0.34, color=BLUE, alpha=0.85, label="NASA POWER bruto (média +3,7%)")
    ax2.bar(xm + 0.18, hs, width=0.34, color=RED, alpha=0.85, label="Hargreaves-Samani (média −10,9%)")
    ax2.set_xticks(xm)
    ax2.set_xticklabels([MUN_SHORT[m] for m in MUN_ORDER], rotation=28, ha="right", fontsize=8.0)
    ax2.set_ylabel("Viés em PA da Soja vs ETo PM (%)")
    ax2.set_ylim(-16.5, 8.0)
    ax2.set_title("(B) Conexão P2 → P3: Impacto da fonte de ETo na PA da Soja")
    ax2.legend(loc="lower left", frameon=True, facecolor="white", fontsize=8.0)

    # (C) Calibracao de Cc no Milho 2a safra
    ax3.plot(cc_df["Cc"], cc_df["RMSE_PO2025"], color=RED, marker="o", lw=2.2, ms=6, label="RMSE vs PO 2025 (kg ha⁻¹)")
    ax3.axvline(0.50, color=TEAL, ls="--", lw=1.3, alpha=0.8)
    ax3.annotate("Ótimo empírico\nCc = 0,50\nRMSE = 1.562\nEA_hist = 0,965",
                 xy=(0.50, cc_df[cc_df["Cc"] == 0.50]["RMSE_PO2025"].values[0]),
                 xytext=(0.435, 1790), fontsize=7.8, fontweight="bold", color=TEAL,
                 arrowprops=dict(arrowstyle="->", color=TEAL, lw=1.2),
                 bbox=dict(boxstyle="round,pad=0.32", facecolor="white", edgecolor=TEAL))
    ax3.set_xlabel("Índice de colheita do Milho 2ª safra (Cc)")
    ax3.set_ylabel("RMSE contra PO 2025 (kg ha⁻¹)", color=RED)
    ax3.tick_params(axis="y", labelcolor=RED)
    ax3.set_xticks(cc_df["Cc"])
    ax3.set_title("(C) Calibração do Índice de Colheita (Cc) — Milho 2ª safra")

    ax3b = ax3.twinx()
    ax3b.spines["top"].set_visible(False)
    ax3b.grid(False)
    ax3b.plot(cc_df["Cc"], cc_df["d_PO2025"], color=NAVY, marker="s", lw=2.0, ls="--", ms=5.5,
              label="Índice d de Willmott")
    ax3b.set_ylabel("Índice d de Willmott", color=NAVY)
    ax3b.tick_params(axis="y", labelcolor=NAVY)
    ax3b.set_ylim(0.42, 0.74)

    h1, lb1 = ax3.get_legend_handles_labels()
    h2, lb2 = ax3b.get_legend_handles_labels()
    ax3.legend(h1 + h2, lb1 + lb2, loc="upper right", frameon=True, facecolor="white", fontsize=7.8)

    # (D) Erro estrutural ky maturação (0,2 vs 1,25) por regime hidrico
    reg_ky = ky_r[ky_r["recorte"] == "Regime_hidrico"].copy()
    lbl_map = {
        "Favoravel_EC>0.80": "Favorável\n(EC > 0,80)",
        "Deficit_moderado_0.50-0.80": "Déficit moderado\n(0,50–0,80)",
        "Seca_severa_EC<=0.50": "Seca severa\n(EC ≤ 0,50)",
    }
    labels_ky = [lbl_map.get(g, g) for g in reg_ky["grupo"]]
    xk = np.arange(len(reg_ky))
    bars = ax4.bar(xk, -reg_ky["diff_PA_pct"], color=[TEAL, AMBER, RED], alpha=0.88, width=0.52)
    for xi, pct, kgha, rrmse in zip(xk, -reg_ky["diff_PA_pct"], -reg_ky["diff_PA_kgha"], reg_ky["RRMSE_vs_ky02_pct"]):
        ax4.text(xi, pct + 0.45, f"−{pct:.1f}%\n(−{kgha:.0f} kg/ha)\nRRMSE {rrmse:.1f}%",
                 ha="center", va="bottom", fontsize=7.6, fontweight="bold", color=NAVY)
    ax4.set_xticks(xk)
    ax4.set_xticklabels(labels_ky, fontsize=8.2)
    ax4.set_ylabel("Subestimação média de PA com ky=1,25 (%)")
    ax4.set_ylim(0, 19.5)
    ax4.set_title("(D) Impacto de ky na maturação do Milho (0,2 vs 1,25)")

    fig.suptitle("Análise de Sensibilidade Paramétrica e Propagação de Incertezas (P1 + P2 → P3)", y=0.99)
    save_fig(fig, "fig09_sensibilidade_ad_eto_cc_ky.png")


# =====================================================================
# FIG 10 - Diagrama de Tornado Unificado (Ranking de Incerteza)
# =====================================================================
def fig10_diagrama_tornado_incerteza():
    rk = load_csv("sensibilidade_ranking_incerteza.csv")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.6, 5.6), gridspec_kw={"wspace": 0.64})

    eixo_col = {
        "Estrutura_MZA": NAVY,
        "Clima_P2": BLUE,
        "Solo_P3": TEAL,
        "Cultura_P3": AMBER,
        "Radiacao_P1": GREEN,
    }
    short_fator = {
        "Penalização (Produtório vs Etapa única)": "Estrutura (Produtório vs Etapa única)",
        "Fonte/método de ETo (PM vs POWER vs HS)": "Fonte/método ETo (P2→P3)",
        "Tipo de solo PTF Saxton & Rawls (LVdf–CX)": "Tipo de solo PTF (LVdf–CX)",
        "Água disponível AD (0,8 vs 1,2 mm/cm)": "AD do solo (0,8–1,2 mm/cm)",
        "Estimativa de Qg da P1 (CD, BC, HG vs Xavier)": "Radiação Qg da P1 (CD/BC/HG)",
        "Formulação de CAD (crescente vs fixa 50 mm)": "CAD (crescente vs fixa 50 mm)",
        "Índice de colheita Cc (0,35 vs 0,50)": "Índice de colheita Cc (0,35–0,50)",
        "Coeficiente ky maturação (0,2 vs 1,25)": "ky na maturação (0,2 vs 1,25)",
    }

    for ax, cult, titulo, xlim in [
        (ax1, "Soja", "(A) Soja — Ranking de Incerteza em PA (%)", (-15, 42)),
        (ax2, "Milho_2a", "(B) Milho 2ª safra — Ranking de Incerteza em PA (%)", (-15, 64)),
    ]:
        sub = rk[rk["cultura"] == cult].sort_values("amplitude_pct", ascending=True).reset_index(drop=True)
        y = np.arange(len(sub))
        for i, row in sub.iterrows():
            col = eixo_col.get(row["eixo"], SLATE)
            dmin = row["delta_min_pct"]
            dmax = row["delta_max_pct"]
            # Barra da esquerda (negativa) e da direita (positiva)
            if dmin < 0:
                ax.barh(i, dmin, height=0.58, color=col, alpha=0.65, edgecolor=NAVY, lw=0.6)
            if dmax > 0:
                ax.barh(i, dmax, height=0.58, color=col, alpha=0.92, edgecolor=NAVY, lw=0.6)
            # Se ambos forem positivos (ex: Qg P1 soja), desenhar o intervalo [dmin, dmax]
            if dmin >= 0 and dmax > dmin:
                ax.barh(i, dmax - dmin, left=dmin, height=0.58, color=col, alpha=0.90, edgecolor=NAVY, lw=0.6)
            if dmax <= 0 and dmin < dmax:
                ax.barh(i, dmax - dmin, left=dmin, height=0.58, color=col, alpha=0.75, edgecolor=NAVY, lw=0.6)

            xpos = max(dmax, 0) + 0.8
            ax.text(xpos, i, f"Δ={row['amplitude_pct']:.1f}% ({row['amplitude_kgha']:.0f} kg/ha)",
                    va="center", ha="left", fontsize=7.8, fontweight="bold", color=NAVY)

        ax.axvline(0, color=NAVY, lw=1.1)
        ax.set_yticks(y)
        ax.set_yticklabels([short_fator.get(f, f) for f in sub["fator"]], fontsize=8.4)
        ax.set_xlabel("Variação de PA em relação ao cenário base (%)")
        ax.set_xlim(*xlim)
        ax.set_title(titulo)

    leg_handles = [
        Patch(facecolor=AMBER, edgecolor=NAVY, label="Parâmetros da cultura (P3)"),
        Patch(facecolor=NAVY, edgecolor=NAVY, label="Estrutura do modelo MZA-FAO"),
        Patch(facecolor=BLUE, edgecolor=NAVY, label="Clima / ETo (P2 → P3)"),
        Patch(facecolor=TEAL, edgecolor=NAVY, label="Solo / AD / CAD (P3)"),
        Patch(facecolor=GREEN, edgecolor=NAVY, label="Radiação Qg (P1 → P3)"),
    ]
    fig.legend(handles=leg_handles, loc="lower center", ncol=5, bbox_to_anchor=(0.5, -0.07),
               frameon=True, facecolor="white", fontsize=8.2)
    fig.suptitle("Diagrama de Tornado — Hierarquia Completa das Fontes de Incerteza no MZA-FAO", y=1.01)
    save_fig(fig, "fig10_diagrama_tornado_incerteza.png")


if __name__ == "__main__":
    print("Gerando 10 figuras padronizadas em 300 dpi...")
    fig01_gradiente_climatico_geadas()
    fig02_soja_datas_gradiente()
    fig03_soja_estrutura_e_qg_p1()
    fig04_milho2_datas_geada_zarc()
    fig05_sucessao_soja_milho2()
    fig06_inversao_altitudinal_soja_milho()
    fig07_variabilidade_interanual_enos()
    fig08_validacao_ibge_yield_gap()
    fig09_sensibilidade_ad_eto_cc_ky()
    fig10_diagrama_tornado_incerteza()
    print("Concluido!")
