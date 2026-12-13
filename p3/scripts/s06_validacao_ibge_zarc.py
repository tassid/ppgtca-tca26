"""Sessão 6 — Validação com IBGE/PAM (SIDRA), Remoção de Tendência Tecnológica,
Eficiência Agrícola (EA), Yield Gap (PA - PO), Zoneamento Municipal e Comparação com ZARC.
"""
import pathlib
import numpy as np
import pandas as pd
from scipy import stats

ROOT = pathlib.Path("ctx/p3")
DADOS = ROOT / "dados"
RES = ROOT / "resultados"
RES.mkdir(parents=True, exist_ok=True)


# =============================================================================
# 1. Funções auxiliares de métricas
# =============================================================================
def metricas_validacao(obs, pred):
    obs = np.asarray(obs, dtype=float)
    pred = np.asarray(pred, dtype=float)
    mask = np.isfinite(obs) & np.isfinite(pred)
    obs, pred = obs[mask], pred[mask]
    n = len(obs)
    if n < 3:
        return {k: np.nan for k in [
            "n", "r", "p_r", "r2", "rho", "p_rho",
            "mae", "rmse", "rrmse_pct", "mbe", "d_willmott", "c_camargo"
        ]}
    r, p_r = stats.pearsonr(obs, pred)
    rho, p_rho = stats.spearmanr(obs, pred)
    err = pred - obs
    mae = float(np.mean(np.abs(err)))
    rmse = float(np.sqrt(np.mean(err ** 2)))
    mbe = float(np.mean(err))
    mean_obs = float(np.mean(obs))
    rrmse = (rmse / mean_obs * 100.0) if mean_obs != 0 else np.nan
    denom = float(np.sum((np.abs(pred - mean_obs) + np.abs(obs - mean_obs)) ** 2))
    d = float(1.0 - np.sum(err ** 2) / denom) if denom > 0 else np.nan
    c = float(r * d) if np.isfinite(d) else np.nan
    return {
        "n": int(n),
        "r": float(r),
        "p_r": float(p_r),
        "r2": float(r ** 2),
        "rho": float(rho),
        "p_rho": float(p_rho),
        "mae": mae,
        "rmse": rmse,
        "rrmse_pct": float(rrmse),
        "mbe": mbe,
        "d_willmott": d,
        "c_camargo": c,
    }


def detrend_linear(anos, valores, ano_ref=2025):
    """Ajusta PO(t) = a + b*t e retorna tendência, índice relativo (PO/PO_hat) e PO corrigida para ano_ref."""
    anos = np.asarray(anos, dtype=float)
    valores = np.asarray(valores, dtype=float)
    mask = np.isfinite(anos) & np.isfinite(valores)
    if mask.sum() < 5:
        n = len(anos)
        return (
            np.full(n, np.nan),
            np.full(n, np.nan),
            np.full(n, np.nan),
            np.full(n, np.nan),
            {"slope": np.nan, "intercept": np.nan, "r2": np.nan, "p": np.nan, "po_ref": np.nan},
        )
    res = stats.linregress(anos[mask], valores[mask])
    y_hat = res.intercept + res.slope * anos
    i_po = valores / y_hat
    po_ref = res.intercept + res.slope * ano_ref
    po_detrend_ref = i_po * po_ref
    po_detrend_mean = i_po * np.nanmean(valores)
    info = {
        "slope": float(res.slope),
        "intercept": float(res.intercept),
        "r2": float(res.rvalue ** 2),
        "p": float(res.pvalue),
        "po_ref": float(po_ref),
    }
    return y_hat, i_po, po_detrend_ref, po_detrend_mean, info


# =============================================================================
# 2. Carregar e limpar dados IBGE/PAM (SIDRA)
# =============================================================================
mun_df = pd.read_csv(DADOS / "municipios_sudoeste.csv")
mun_df["cod_ibge"] = mun_df["cod_ibge"].astype(str)
cod_to_chave = dict(zip(mun_df["cod_ibge"], mun_df["chave"]))
chave_to_nome = dict(zip(mun_df["chave"], mun_df["municipio"]))
chave_to_alt = dict(zip(mun_df["chave"], mun_df["alt_m"]))
ordem_chaves = mun_df.sort_values("alt_m", ascending=False)["chave"].tolist()


def parse_sidra(path, produto_filtro=None):
    df = pd.read_csv(path, dtype={"Município (Código)": str})
    df["cod_ibge"] = df["Município (Código)"].astype(str).str.strip()
    df["chave"] = df["cod_ibge"].map(cod_to_chave)
    df["ano"] = pd.to_numeric(df["Ano"], errors="coerce").astype(int)
    df["valor"] = pd.to_numeric(df["Valor"], errors="coerce")
    if produto_filtro is not None:
        df = df[df["Produto das lavouras temporárias"].str.contains(produto_filtro, na=False)].copy()
    piv = df.pivot_table(
        index=["chave", "ano"],
        columns="Variável",
        values="valor",
        aggfunc="first",
    ).reset_index()
    piv = piv.rename(columns={
        "Rendimento médio da produção": "PO_kgha",
        "Área colhida": "area_ha",
    })
    piv["municipio"] = piv["chave"].map(chave_to_nome)
    piv["alt_m"] = piv["chave"].map(chave_to_alt)
    return piv


ibge_soja = parse_sidra(DADOS / "ibge" / "sidra_soja_2001_2024.csv")
ibge_soja["cultura"] = "Soja"
# Na PAM do IBGE, o ano civil Y corresponde à safra (Y-1)/Y colhida no ano Y
ibge_soja["safra"] = ibge_soja["ano"].apply(lambda y: f"{y-1}/{str(y)[-2:]}")

ibge_milho2 = parse_sidra(DADOS / "ibge" / "sidra_milho_safras_2003_2024.csv", produto_filtro="2ª")
ibge_milho2["cultura"] = "Milho_2a"
ibge_milho2["safra"] = ibge_milho2["ano"].astype(str)

ibge_limpo = pd.concat([ibge_soja, ibge_milho2], ignore_index=True)
ibge_limpo = ibge_limpo[["cultura", "chave", "municipio", "alt_m", "ano", "safra", "PO_kgha", "area_ha"]]
ibge_limpo.to_csv(DADOS / "ibge" / "ibge_pam_limpo_10_municipios.csv", index=False, encoding="utf-8-sig")
print(f"[OK] IBGE limpo salvo: {len(ibge_limpo)} registros")


# =============================================================================
# 3. Carregar simulações MZA-FAO (Soja e Milho 2ª safra)
# =============================================================================
sim_soja = pd.read_csv(RES / "soja_simulacoes_base.csv")
sim_soja["ano_ibge"] = sim_soja["safra"].str.split("/").str[0].astype(int) + 1

sim_milho = pd.read_csv(RES / "milho2_simulacoes_base.csv")
sim_milho["ano_ibge"] = sim_milho["ano_safra"].astype(int)

# Janelas comerciais predominantes (ZARC principal)
JANELA_SOJA_COMERCIAL = ["01/10", "11/10", "21/10", "01/11", "11/11", "21/11"]
JANELA_MILHO_ZARC = ["11/01", "21/01", "01/02", "11/02", "21/02"]

soja_com = (
    sim_soja[sim_soja["data_sem_mmdd"].isin(JANELA_SOJA_COMERCIAL)]
    .groupby(["chave", "municipio", "alt_m", "safra", "ano_ibge"], as_index=False)
    .agg(
        PPf=("PPf", "mean"),
        PA=("PA", "mean"),
        EC=("EC", "mean"),
        PA_cad_fixa=("PA_cad50", "mean"),
        PA_unica=("PA_unica", "mean"),
        P_ciclo=("Chuva_ciclo", "mean"),
        DEF_ciclo=("DEF_ciclo", "mean"),
    )
)

milho_zarc = (
    sim_milho[sim_milho["data_sem_mmdd"].isin(JANELA_MILHO_ZARC)]
    .groupby(["chave", "municipio", "alt_m", "ano_ibge"], as_index=False)
    .agg(
        PPf=("PPf", "mean"),
        PA=("PA", "mean"),
        PA_ajust_geada=("PA_ajust_geada", "mean"),
        EC=("EC", "mean"),
        PA_cad_fixa=("PA_cad50", "mean"),
        PA_unica=("PA_unica", "mean"),
        P_ciclo=("Chuva_ciclo", "mean"),
        DEF_ciclo=("DEF_ciclo", "mean"),
        geada_antes_mat=("geada_2c_ate_mat", "mean"),
    )
)
milho_zarc["safra"] = milho_zarc["ano_ibge"].astype(str)


# =============================================================================
# 4. Cruzar IBGE + MZA-FAO e remover tendência tecnológica
# =============================================================================
def processar_cultura(df_sim, df_ibge, cultura_nome):
    df = pd.merge(
        df_sim,
        df_ibge[["chave", "ano", "PO_kgha", "area_ha"]],
        left_on=["chave", "ano_ibge"],
        right_on=["chave", "ano"],
        how="inner",
    )
    df["cultura"] = cultura_nome

    tend_rows = []
    partes = []
    for ch in ordem_chaves:
        sub = df[df["chave"] == ch].sort_values("ano_ibge").copy()
        y_hat, i_po, po_2025, po_mean, info = detrend_linear(sub["ano_ibge"], sub["PO_kgha"], ano_ref=2025)
        sub["PO_tendencia"] = y_hat
        sub["I_PO"] = i_po
        sub["PO_2025"] = po_2025
        sub["PO_detrend_media"] = po_mean

        # Eficiência Agrícola (EA) e Yield Gap (YG)
        pa_ref = sub["PA_ajust_geada"] if cultura_nome == "Milho_2a" else sub["PA"]
        sub["PA_ref"] = pa_ref
        sub["EA_hist"] = sub["PO_kgha"] / sub["PA_ref"]
        sub["EA_2025"] = sub["PO_2025"] / sub["PA_ref"]
        sub["YG_total"] = sub["PPf"] - sub["PO_kgha"]
        sub["YG_hidrico"] = sub["PPf"] - sub["PA_ref"]
        sub["YG_manejo"] = sub["PA_ref"] - sub["PO_kgha"]
        sub["YG_manejo_2025"] = sub["PA_ref"] - sub["PO_2025"]
        partes.append(sub)

        n_val = int(sub["PO_kgha"].notna().sum())
        tend_rows.append({
            "cultura": cultura_nome,
            "chave": ch,
            "municipio": chave_to_nome[ch],
            "alt_m": chave_to_alt[ch],
            "n_anos_validos": n_val,
            "ano_ini": int(sub.loc[sub["PO_kgha"].notna(), "ano_ibge"].min()) if n_val > 0 else np.nan,
            "ano_fim": int(sub.loc[sub["PO_kgha"].notna(), "ano_ibge"].max()) if n_val > 0 else np.nan,
            "PO_media_hist": float(sub["PO_kgha"].mean()) if n_val > 0 else np.nan,
            "PO_media_2016_2025": float(sub.loc[sub["ano_ibge"] >= 2016, "PO_kgha"].mean()) if n_val > 0 else np.nan,
            "area_media_ha": float(sub["area_ha"].mean()) if n_val > 0 else np.nan,
            "ganho_tec_kgha_ano": info["slope"],
            "r2_tendencia": info["r2"],
            "p_tendencia": info["p"],
            "PO_tendencia_2025": info["po_ref"],
        })

    df_out = pd.concat(partes, ignore_index=True)
    return df_out, pd.DataFrame(tend_rows)


soja_val, tend_soja = processar_cultura(soja_com, ibge_soja, "Soja")
milho_val, tend_milho = processar_cultura(milho_zarc, ibge_milho2, "Milho_2a")

df_painel = pd.concat([soja_val, milho_val], ignore_index=True)
df_painel.to_csv(RES / "validacao_ibge_painel_anual.csv", index=False, encoding="utf-8-sig")

df_tend = pd.concat([tend_soja, tend_milho], ignore_index=True)
df_tend.to_csv(RES / "validacao_ibge_tendencia_tecnologica.csv", index=False, encoding="utf-8-sig")


# =============================================================================
# 5. Séries regionais anuais (média dos municípios com série válida) e métricas
# =============================================================================
def serie_regional(df_cult, excluir_chaves=()):
    d = df_cult[~df_cult["chave"].isin(excluir_chaves)].copy()
    # Média aritmética regional e ponderada pela área
    reg = d.groupby(["ano_ibge", "safra"], as_index=False).agg(
        n_mun=("PO_kgha", lambda s: int(s.notna().sum())),
        PO_media=("PO_kgha", "mean"),
        area_total_ha=("area_ha", "sum"),
        PPf=("PPf", "mean"),
        PA=("PA", "mean"),
        PA_ref=("PA_ref", "mean"),
        PA_cad_fixa=("PA_cad_fixa", "mean"),
        PA_unica=("PA_unica", "mean"),
        EC=("EC", "mean"),
        P_ciclo=("P_ciclo", "mean"),
        DEF_ciclo=("DEF_ciclo", "mean"),
    )
    # Ponderada por área
    po_pond = []
    for ano, grp in d.groupby("ano_ibge"):
        g = grp.dropna(subset=["PO_kgha", "area_ha"])
        if len(g) > 0 and g["area_ha"].sum() > 0:
            po_pond.append((ano, float(np.average(g["PO_kgha"], weights=g["area_ha"]))))
        else:
            po_pond.append((ano, np.nan))
    reg = reg.merge(pd.DataFrame(po_pond, columns=["ano_ibge", "PO_pond_area"]), on="ano_ibge", how="left")

    y_hat, i_po, po_2025, po_mean, info = detrend_linear(reg["ano_ibge"], reg["PO_media"], ano_ref=2025)
    reg["PO_tendencia"] = y_hat
    reg["I_PO"] = i_po
    reg["PO_2025"] = po_2025
    reg["EA_hist"] = reg["PO_media"] / reg["PA_ref"]
    reg["EA_2025"] = reg["PO_2025"] / reg["PA_ref"]
    reg["YG_manejo"] = reg["PA_ref"] - reg["PO_media"]
    return reg, info


reg_soja, info_reg_soja = serie_regional(soja_val)
reg_soja["cultura"] = "Soja"
# No milho 2ª safra, excluir Palmas (apenas 1 ano com 15 ha) da média regional de validação
reg_milho, info_reg_milho = serie_regional(milho_val, excluir_chaves=("palmas",))
reg_milho["cultura"] = "Milho_2a"

pd.concat([reg_soja, reg_milho], ignore_index=True).to_csv(
    RES / "validacao_ibge_series_regionais.csv", index=False, encoding="utf-8-sig"
)

# Métricas de validação: regional, painel e por município
metric_rows = []

def add_metric(escopo, cultura, modelo, alvo, obs, pred):
    m = metricas_validacao(obs, pred)
    m.update({"escopo": escopo, "cultura": cultura, "modelo": modelo, "alvo": alvo})
    metric_rows.append(m)

# Regional Soja
for col, lbl in [
    ("PA", "MZA_Base_Prod_CADcresc"),
    ("PA_cad_fixa", "MZA_CAD_Fixa_50mm"),
    ("PA_unica", "MZA_Etapa_Unica"),
]:
    add_metric("Regional_24anos", "Soja", lbl, "PO_bruto", reg_soja["PO_media"], reg_soja[col])
    add_metric("Regional_24anos", "Soja", lbl, "I_PO_detrend", reg_soja["I_PO"], reg_soja[col])
    add_metric("Regional_24anos", "Soja", lbl, "PO_2025_detrend", reg_soja["PO_2025"], reg_soja[col])
add_metric("Regional_24anos", "Soja", "EC_Base", "I_PO_detrend", reg_soja["I_PO"], reg_soja["EC"])

# Regional Milho 2ª safra (9 municípios válidos)
for col, lbl in [
    ("PA", "MZA_Base_Prod_CADcresc"),
    ("PA_ref", "MZA_Base_Ajust_Geada"),
    ("PA_cad_fixa", "MZA_CAD_Fixa_50mm"),
    ("PA_unica", "MZA_Etapa_Unica"),
]:
    add_metric("Regional_23anos_9mun", "Milho_2a", lbl, "PO_bruto", reg_milho["PO_media"], reg_milho[col])
    add_metric("Regional_23anos_9mun", "Milho_2a", lbl, "I_PO_detrend", reg_milho["I_PO"], reg_milho[col])
    add_metric("Regional_23anos_9mun", "Milho_2a", lbl, "PO_2025_detrend", reg_milho["PO_2025"], reg_milho[col])
add_metric("Regional_23anos_9mun", "Milho_2a", "EC_Base", "I_PO_detrend", reg_milho["I_PO"], reg_milho["EC"])

# Painel empilhado (município × ano)
for col, lbl in [("PA", "MZA_Base_Prod_CADcresc"), ("PA_cad_fixa", "MZA_CAD_Fixa_50mm"), ("PA_unica", "MZA_Etapa_Unica")]:
    add_metric("Painel_10mun", "Soja", lbl, "PO_bruto", soja_val["PO_kgha"], soja_val[col])
    add_metric("Painel_10mun", "Soja", lbl, "I_PO_detrend", soja_val["I_PO"], soja_val[col])
    add_metric("Painel_10mun", "Soja", lbl, "PO_2025_detrend", soja_val["PO_2025"], soja_val[col])

milho_9 = milho_val[milho_val["chave"] != "palmas"]
for col, lbl in [("PA", "MZA_Base_Prod_CADcresc"), ("PA_ref", "MZA_Base_Ajust_Geada"), ("PA_cad_fixa", "MZA_CAD_Fixa_50mm"), ("PA_unica", "MZA_Etapa_Unica")]:
    add_metric("Painel_9mun", "Milho_2a", lbl, "PO_bruto", milho_9["PO_kgha"], milho_9[col])
    add_metric("Painel_9mun", "Milho_2a", lbl, "I_PO_detrend", milho_9["I_PO"], milho_9[col])
    add_metric("Painel_9mun", "Milho_2a", lbl, "PO_2025_detrend", milho_9["PO_2025"], milho_9[col])

# Por município
mun_metric_rows = []
for cult, df_c in [("Soja", soja_val), ("Milho_2a", milho_val)]:
    for ch in ordem_chaves:
        sub = df_c[df_c["chave"] == ch].dropna(subset=["PO_kgha", "PA_ref"])
        m_bruto = metricas_validacao(sub["PO_kgha"], sub["PA_ref"])
        m_ipo = metricas_validacao(sub["I_PO"], sub["PA_ref"])
        m_2025 = metricas_validacao(sub["PO_2025"], sub["PA_ref"])
        m_ec = metricas_validacao(sub["I_PO"], sub["EC"])
        sub_rec = sub[sub["ano_ibge"] >= 2016]
        mun_metric_rows.append({
            "cultura": cult,
            "chave": ch,
            "municipio": chave_to_nome[ch],
            "alt_m": chave_to_alt[ch],
            "n_anos": int(len(sub)),
            "PPf_media": float(sub["PPf"].mean()) if len(sub) else np.nan,
            "PA_media": float(sub["PA_ref"].mean()) if len(sub) else np.nan,
            "EC_media": float(sub["EC"].mean()) if len(sub) else np.nan,
            "PO_media_hist": float(sub["PO_kgha"].mean()) if len(sub) else np.nan,
            "PO_media_2016_2025": float(sub_rec["PO_kgha"].mean()) if len(sub_rec) else np.nan,
            "PO_2025_detrend_media": float(sub["PO_2025"].mean()) if len(sub) else np.nan,
            "EA_hist": float(sub["PO_kgha"].mean() / sub["PA_ref"].mean()) if len(sub) else np.nan,
            "EA_2016_2025": float(sub_rec["PO_kgha"].mean() / sub_rec["PA_ref"].mean()) if len(sub_rec) else np.nan,
            "EA_patamar_2025": float(sub["PO_2025"].mean() / sub["PA_ref"].mean()) if len(sub) else np.nan,
            "YG_total_hist": float(sub["PPf"].mean() - sub["PO_kgha"].mean()) if len(sub) else np.nan,
            "YG_hidrico_hist": float(sub["PPf"].mean() - sub["PA_ref"].mean()) if len(sub) else np.nan,
            "YG_manejo_hist": float(sub["PA_ref"].mean() - sub["PO_kgha"].mean()) if len(sub) else np.nan,
            "YG_manejo_2016_2025": float(sub_rec["PA_ref"].mean() - sub_rec["PO_kgha"].mean()) if len(sub_rec) else np.nan,
            "r_PA_PO_bruto": m_bruto["r"],
            "p_PA_PO_bruto": m_bruto["p_r"],
            "r_PA_I_PO": m_ipo["r"],
            "p_PA_I_PO": m_ipo["p_r"],
            "r_EC_I_PO": m_ec["r"],
            "p_EC_I_PO": m_ec["p_r"],
            "rmse_PO_2025": m_2025["rmse"],
            "mae_PO_2025": m_2025["mae"],
            "mbe_PO_2025": m_2025["mbe"],
            "d_PO_2025": m_2025["d_willmott"],
        })

df_metricas_glob = pd.DataFrame(metric_rows)
df_metricas_glob.to_csv(RES / "validacao_ibge_metricas_globais.csv", index=False, encoding="utf-8-sig")

df_mun_ea = pd.DataFrame(mun_metric_rows)
df_mun_ea.to_csv(RES / "validacao_ibge_ea_yield_gap_municipios.csv", index=False, encoding="utf-8-sig")


# =============================================================================
# 6. Zoneamento Municipal Consolidado e Comparação Direta com o ZARC (MAPA)
# =============================================================================
soja_mun = pd.read_csv(RES / "soja_resumo_municipios.csv")
soja_md = pd.read_csv(RES / "soja_resumo_mun_data.csv")
milho_mun = pd.read_csv(RES / "milho2_resumo_municipios.csv")
milho_md = pd.read_csv(RES / "milho2_resumo_mun_data.csv")
geadas = pd.read_csv(RES / "climatologia_geadas_10_municipios.csv")
suc_mun = pd.read_csv(RES / "sucessao_resumo_municipios.csv")
clima = pd.read_csv(RES / "resumo_clima_10_municipios.csv")

# Referência ZARC oficial PR (Portarias MAPA — Região 3 Soja e Milho 2ª safra, solo argiloso AD3)
ZARC_OFICIAL = {
    "palmas":            {"koppen": "Cfb",     "zarc_soja_ini": "01/10", "zarc_soja_fim": "10/12", "zarc_milho_20": "Inapto", "zarc_milho_30": "Inapto"},
    "clevelandia":       {"koppen": "Cfb",     "zarc_soja_ini": "01/10", "zarc_soja_fim": "20/12", "zarc_milho_20": "10/02",  "zarc_milho_30": "20/02"},
    "coronel_vivida":    {"koppen": "Cfa/Cfb", "zarc_soja_ini": "21/09", "zarc_soja_fim": "31/12", "zarc_milho_20": "20/02",  "zarc_milho_30": "28/02"},
    "pato_branco":       {"koppen": "Cfa/Cfb", "zarc_soja_ini": "21/09", "zarc_soja_fim": "31/12", "zarc_milho_20": "20/02",  "zarc_milho_30": "28/02"},
    "chopinzinho":       {"koppen": "Cfa",     "zarc_soja_ini": "21/09", "zarc_soja_fim": "31/12", "zarc_milho_20": "20/02",  "zarc_milho_30": "28/02"},
    "francisco_beltrao": {"koppen": "Cfa",     "zarc_soja_ini": "11/09", "zarc_soja_fim": "31/12", "zarc_milho_20": "20/02",  "zarc_milho_30": "10/03"},
    "dois_vizinhos":     {"koppen": "Cfa",     "zarc_soja_ini": "11/09", "zarc_soja_fim": "31/12", "zarc_milho_20": "20/02",  "zarc_milho_30": "10/03"},
    "planalto":          {"koppen": "Cfa",     "zarc_soja_ini": "11/09", "zarc_soja_fim": "31/12", "zarc_milho_20": "10/03",  "zarc_milho_30": "20/03"},
    "realeza":           {"koppen": "Cfa",     "zarc_soja_ini": "11/09", "zarc_soja_fim": "31/12", "zarc_milho_20": "10/03",  "zarc_milho_30": "20/03"},
    "capanema":          {"koppen": "Cfa",     "zarc_soja_ini": "11/09", "zarc_soja_fim": "31/12", "zarc_milho_20": "10/03",  "zarc_milho_30": "20/03"},
}

ORDEM_SOJA = ["11/09", "21/09", "01/10", "11/10", "21/10", "01/11", "11/11", "21/11", "01/12", "11/12", "21/12"]
ORDEM_MILHO = ["01/01", "11/01", "21/01", "01/02", "11/02", "21/02", "01/03", "11/03", "21/03"]

zon_rows = []
for ch in ordem_chaves:
    z = ZARC_OFICIAL[ch]
    sm = soja_mun[soja_mun["chave"] == ch].iloc[0]
    smd = soja_md[soja_md["chave"] == ch].copy()
    smd["ord"] = smd["data_sem_mmdd"].map({d: i for i, d in enumerate(ORDEM_SOJA)})
    smd = smd.sort_values("ord")

    mm = milho_mun[milho_mun["chave"] == ch].iloc[0]
    mmd = milho_md[milho_md["chave"] == ch].copy()
    mmd["ord"] = mmd["data_sem_mmdd"].map({d: i for i, d in enumerate(ORDEM_MILHO)})
    mmd = mmd.sort_values("ord")

    g = geadas[geadas["chave"] == ch].iloc[0]
    sc = suc_mun[suc_mun["chave"] == ch].iloc[0]
    ea_s = df_mun_ea[(df_mun_ea["cultura"] == "Soja") & (df_mun_ea["chave"] == ch)].iloc[0]
    ea_m = df_mun_ea[(df_mun_ea["cultura"] == "Milho_2a") & (df_mun_ea["chave"] == ch)].iloc[0]
    area_m = df_tend[(df_tend["cultura"] == "Milho_2a") & (df_tend["chave"] == ch)].iloc[0]["area_media_ha"]

    # Soja: primeira data com risco de geada tardia <= 20%
    soja_sem_geada = smd[smd["prob_geada_2c_pct"] <= 20.0]
    soja_ini_mza = soja_sem_geada["data_sem_mmdd"].iloc[0] if len(soja_sem_geada) else "N/A"
    # Soja: janela >= 95% da PA ótima municipal e risco geada <= 20%
    pa_max_s = smd["PA_med"].max()
    soja_otima_jan = soja_sem_geada[soja_sem_geada["PA_med"] >= 0.95 * pa_max_s]
    soja_jan_mza = f"{soja_otima_jan['data_sem_mmdd'].iloc[0]} a {soja_otima_jan['data_sem_mmdd'].iloc[-1]}" if len(soja_otima_jan) else "N/A"

    # Milho 2ª safra: última data com risco de geada <= 20% e <= 30%
    m_20 = mmd[mmd["prob_geada_2c_ate_mat_pct"] <= 20.0]
    m_30 = mmd[mmd["prob_geada_2c_ate_mat_pct"] <= 30.0]
    milho_lim_20 = m_20["data_sem_mmdd"].iloc[-1] if len(m_20) else "Inapto"
    milho_lim_30 = m_30["data_sem_mmdd"].iloc[-1] if len(m_30) else "Inapto"
    # Se só 01/01 ou 11/01 passa em risco 20%, na sucessão soja->milho (que colhe soja >= meados jan) é Inapto
    milho_apt_sucessao = "Inapto" if milho_lim_20 in ("Inapto", "01/01", "11/01") else ("Restrito" if milho_lim_20 in ("21/01", "01/02", "11/02") else "Apto")

    # Aptidão soja: todos aptos; diferenciar estabilidade hídrica
    soja_apt = "Apto_Alta_Estab" if ea_s["EC_media"] >= 0.75 else ("Apto_Moderado" if ea_s["EC_media"] >= 0.65 else "Apto_Risco_Hidrico")

    # Concordância MZA vs ZARC (milho 20%): comparar se data-limite está dentro de ±1 decêndio
    def ddmm_to_doy(s):
        if s == "Inapto":
            return None
        d_i, m_i = map(int, s.split("/"))
        return m_i * 30 + d_i

    z_doy = ddmm_to_doy(z["zarc_milho_20"])
    m_doy = ddmm_to_doy(milho_lim_20 if milho_apt_sucessao != "Inapto" else "Inapto")
    if z_doy is None and m_doy is None:
        concord_milho = "Exata (Inapto)"
        diff_dias = 0
    elif z_doy is not None and m_doy is not None:
        diff_dias = int(m_doy - z_doy)
        concord_milho = "Exata (±1 dec)" if abs(diff_dias) <= 10 else f"Desvio ({diff_dias:+d} d)"
    else:
        diff_dias = np.nan
        concord_milho = "Divergente"

    zon_rows.append({
        "chave": ch,
        "municipio": chave_to_nome[ch],
        "alt_m": chave_to_alt[ch],
        "koppen": z["koppen"],
        "geada_freq_anos_pct": g["prob_anual_2c_pct"],
        "geada_dias_ano": g["dias_ano_2c_med"],
        # Soja
        "soja_zarc_ini": z["zarc_soja_ini"],
        "soja_mza_ini_geada20": soja_ini_mza,
        "soja_data_otima_mza": sm["data_otima_PA"],
        "soja_jan_95pct_mza": soja_jan_mza,
        "soja_PA_comercial": ea_s["PA_media"],
        "soja_PO_2016_2025": ea_s["PO_media_2016_2025"],
        "soja_EA_2016_2025": ea_s["EA_2016_2025"],
        "soja_YG_manejo_2016_2025": ea_s["YG_manejo_2016_2025"],
        "soja_aptidao": soja_apt,
        # Milho 2ª safra
        "milho_zarc_lim20": z["zarc_milho_20"],
        "milho_mza_lim20": milho_lim_20,
        "milho_mza_lim30": milho_lim_30,
        "milho_concord_zarc": concord_milho,
        "milho_diff_zarc_dias": diff_dias,
        "milho_area_ibge_ha": area_m,
        "milho_PA_geada_zarc": ea_m["PA_media"],
        "milho_PO_2016_2025": ea_m["PO_media_2016_2025"],
        "milho_aptidao_sucessao": milho_apt_sucessao,
        # Sucessão
        "sucessao_soja_recomendada": sc["data_segura_risco20"],
        "sucessao_milho_resultante": sc["data_milho_segura"],
        "sucessao_PA_total_geada": sc["PA_total_segura_geada"],
        "sucessao_ganho_vs_soja_isolada": sc["ganho_antecipacao_kg_ha"],
    })

df_zon = pd.DataFrame(zon_rows)
df_zon.to_csv(RES / "zoneamento_municipal_consolidado_zarc.csv", index=False, encoding="utf-8-sig")


# =============================================================================
# 7. Impressão resumida para auditoria
# =============================================================================
print("\n=== TENDÊNCIA TECNOLÓGICA REGIONAL ===")
print(f"Soja (10 mun, 2002-2025): {info_reg_soja['slope']:+.1f} kg/ha/ano (R²={info_reg_soja['r2']:.3f}, p={info_reg_soja['p']:.4g}, patamar 2025={info_reg_soja['po_ref']:.0f} kg/ha)")
print(f"Milho 2ª (9 mun, 2003-2025): {info_reg_milho['slope']:+.1f} kg/ha/ano (R²={info_reg_milho['r2']:.3f}, p={info_reg_milho['p']:.4g}, patamar 2025={info_reg_milho['po_ref']:.0f} kg/ha)")

print("\n=== MÉTRICAS GLOBAIS DE VALIDAÇÃO (REGIONAL) ===")
cols_show = ["escopo", "cultura", "modelo", "alvo", "n", "r", "p_r", "rho", "mae", "rmse", "mbe", "d_willmott"]
print(df_metricas_glob[df_metricas_glob["escopo"].str.startswith("Regional")][cols_show].to_string(index=False))

print("\n=== EA E YIELD GAP POR MUNICÍPIO (SOJA) ===")
c_ea = ["municipio", "alt_m", "PPf_media", "PA_media", "PO_media_hist", "PO_media_2016_2025", "EA_hist", "EA_2016_2025", "YG_hidrico_hist", "YG_manejo_2016_2025", "r_PA_I_PO", "p_PA_I_PO"]
print(df_mun_ea[df_mun_ea["cultura"] == "Soja"][c_ea].to_string(index=False))

print("\n=== EA E YIELD GAP POR MUNICÍPIO (MILHO 2ª SAFRA) ===")
print(df_mun_ea[df_mun_ea["cultura"] == "Milho_2a"][c_ea].to_string(index=False))

print("\n=== ZONEAMENTO CONSOLIDADO VS ZARC ===")
c_z = ["municipio", "alt_m", "koppen", "soja_zarc_ini", "soja_mza_ini_geada20", "milho_zarc_lim20", "milho_mza_lim20", "milho_concord_zarc", "milho_area_ibge_ha", "milho_aptidao_sucessao"]
print(df_zon[c_z].to_string(index=False))
