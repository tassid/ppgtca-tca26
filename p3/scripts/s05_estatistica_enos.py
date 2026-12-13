"""
Sessão 5 — Análise Estatística (ANOVA/Kruskal-Wallis, Tukey/Dunn-Holm, Regressões
Quadráticas e Datas Ótimas) + Variabilidade Interanual, Tendências e ENOS (NOAA ONI)
Projeto 3 — MZA-FAO Soja + Milho 2ª Safra no Sudoeste do Paraná (10 municípios).
"""
import os
import warnings
from datetime import datetime, timedelta
import numpy as np
import pandas as pd
from scipy import stats

warnings.filterwarnings("ignore")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES_DIR = os.path.join(BASE_DIR, "resultados")
DADOS_DIR = os.path.join(BASE_DIR, "dados")

MUN_ORDER = [
    "Palmas", "Clevelândia", "Coronel Vivida", "Pato Branco", "Chopinzinho",
    "Francisco Beltrão", "Dois Vizinhos", "Planalto", "Realeza", "Capanema"
]


# =============================================================================
# UTILITÁRIOS ESTATÍSTICOS (Dunn-Holm, CLD, Eta2, Mann-Kendall + Sen's Slope)
# =============================================================================
def eta2_anova(groups):
    all_vals = np.concatenate(groups)
    grand_mean = np.mean(all_vals)
    ss_between = sum(len(g) * (np.mean(g) - grand_mean) ** 2 for g in groups)
    ss_total = np.sum((all_vals - grand_mean) ** 2)
    return float(ss_between / ss_total) if ss_total > 0 else 0.0


def eta2_kruskal(H, k, n):
    if n <= k:
        return 0.0
    return float(max(0.0, (H - k + 1.0) / (n - k)))


def dunn_posthoc_holm(df, group_col, val_col, group_order):
    """Teste post-hoc de Dunn (1964) com correção de empates e ajuste de Holm."""
    sub = df[[group_col, val_col]].dropna().copy()
    sub["rank"] = stats.rankdata(sub[val_col].values)
    N = len(sub)
    # Correção de empates
    _, counts = np.unique(sub[val_col].values, return_counts=True)
    tie_term = np.sum(counts ** 3 - counts) / (12.0 * (N - 1.0)) if N > 1 else 0.0
    var_base = (N * (N + 1.0) / 12.0) - tie_term

    stats_g = {}
    for g in group_order:
        r = sub.loc[sub[group_col] == g, "rank"].values
        stats_g[g] = (len(r), np.mean(r) if len(r) else np.nan)

    pairs = []
    for i in range(len(group_order)):
        for j in range(i + 1, len(group_order)):
            g1, g2 = group_order[i], group_order[j]
            n1, m1 = stats_g[g1]
            n2, m2 = stats_g[g2]
            if n1 == 0 or n2 == 0 or var_base <= 0:
                p = 1.0
                z = 0.0
            else:
                se = np.sqrt(var_base * (1.0 / n1 + 1.0 / n2))
                z = abs(m1 - m2) / se if se > 0 else 0.0
                p = 2.0 * stats.norm.sf(z)
            pairs.append((g1, g2, z, p))

    # Ajuste de Holm-Bonferroni
    m = len(pairs)
    order = np.argsort([x[3] for x in pairs])
    p_adj = np.ones(m)
    running_max = 0.0
    for rank_idx, orig_idx in enumerate(order):
        val = min(1.0, pairs[orig_idx][3] * (m - rank_idx))
        running_max = max(running_max, val)
        p_adj[orig_idx] = running_max

    pmat = pd.DataFrame(1.0, index=group_order, columns=group_order)
    for idx, (g1, g2, z, p) in enumerate(pairs):
        pmat.loc[g1, g2] = p_adj[idx]
        pmat.loc[g2, g1] = p_adj[idx]
    return pmat


_Q_CRIT_CACHE = {}


def tukey_q_crit(k, df, alpha=0.05):
    key = (int(k), int(df), float(alpha))
    if key not in _Q_CRIT_CACHE:
        _Q_CRIT_CACHE[key] = float(stats.studentized_range.ppf(1.0 - alpha, k, df))
    return _Q_CRIT_CACHE[key]


def tukey_pmat(df, group_col, val_col, group_order, alpha=0.05):
    """Matriz de significância Tukey-Kramer HSD (exata via studentized_range.ppf em cache)."""
    groups = [df.loc[df[group_col] == g, val_col].dropna().values for g in group_order]
    k = len(groups)
    ns = [len(g) for g in groups]
    means = [float(np.mean(g)) for g in groups]
    N = sum(ns)
    df_err = N - k
    ss_within = sum(float(np.sum((g - m) ** 2)) for g, m in zip(groups, means))
    msw = ss_within / df_err if df_err > 0 else 0.0
    q_crit = tukey_q_crit(k, df_err, alpha) if df_err > 0 else np.inf

    pmat = pd.DataFrame(1.0, index=group_order, columns=group_order)
    for i in range(k):
        for j in range(i + 1, k):
            if msw <= 0:
                sig = abs(means[i] - means[j]) > 0
            else:
                se = np.sqrt(0.5 * msw * (1.0 / ns[i] + 1.0 / ns[j]))
                q_val = abs(means[i] - means[j]) / se
                sig = q_val > q_crit
            val = 0.001 if sig else 0.50
            pmat.loc[group_order[i], group_order[j]] = val
            pmat.loc[group_order[j], group_order[i]] = val
    return pmat


def compact_letter_display(means_dict, pmat, alpha=0.05):
    """
    Gera letras de agrupamento (CLD: 'a', 'b', 'c'...) ordenadas da maior para a menor média.
    Dois grupos compartilham pelo menos uma letra se p >= alpha.
    """
    ordered = sorted(means_dict.keys(), key=lambda g: means_dict[g], reverse=True)
    # Algoritmo clássico de cliques maximais em ordem decrescente de média (Piepho 2004 simplificado)
    # Encontra grupos não significativamente diferentes (p >= alpha)
    cliques = []
    for g in ordered:
        # Verificar se g já pode entrar em cliques existentes ou precisa iniciar novos
        pass

    # Bron-Kerbosch simples (n <= 11 grupos, instantâneo!)
    adj = {
        g: {h for h in ordered if h != g and pmat.loc[g, h] >= alpha}
        for g in ordered
    }
    maximal_cliques = []

    def bron_kerbosch(R, P, X):
        if not P and not X:
            maximal_cliques.append(R)
            return
        pivot = next(iter(P | X))
        for v in list(P - adj[pivot]):
            bron_kerbosch(R | {v}, P & adj[v], X & adj[v])
            P.remove(v)
            X.add(v)

    bron_kerbosch(set(), set(ordered), set())

    # Ordenar cliques pela posição do seu melhor (maior média) membro, depois média dos membros
    pos = {g: i for i, g in enumerate(ordered)}
    maximal_cliques.sort(key=lambda c: (min(pos[g] for g in c), np.mean([pos[g] for g in c])))

    # Filtrar cliques redundantes (se cada par não-significativo já está coberto)
    needed_pairs = set()
    for i in range(len(ordered)):
        needed_pairs.add((ordered[i], ordered[i]))
        for j in range(i + 1, len(ordered)):
            if pmat.loc[ordered[i], ordered[j]] >= alpha:
                needed_pairs.add((ordered[i], ordered[j]))

    selected = []
    covered = set()
    for c in maximal_cliques:
        c_list = sorted(c, key=lambda g: pos[g])
        c_pairs = set()
        for i in range(len(c_list)):
            c_pairs.add((c_list[i], c_list[i]))
            for j in range(i + 1, len(c_list)):
                c_pairs.add((c_list[i], c_list[j]))
        if not c_pairs.issubset(covered):
            selected.append(c)
            covered |= c_pairs

    letters = "abcdefghijklmnopqrstuvwxyz"
    cld = {g: "" for g in ordered}
    for idx, c in enumerate(selected):
        ch = letters[idx] if idx < len(letters) else f"({idx})"
        for g in c:
            cld[g] += ch
    return cld


def run_group_tests(df, group_col, val_col, group_order):
    """Executa Shapiro (resíduos), Levene, ANOVA, Kruskal-Wallis, Tukey e Dunn-Holm."""
    sub = df[[group_col, val_col]].dropna()
    groups = [sub.loc[sub[group_col] == g, val_col].values for g in group_order]
    n_total = sum(len(g) for g in groups)
    k = len(groups)

    # Resíduos centrados na média de cada grupo para Shapiro
    resids = np.concatenate([g - np.mean(g) for g in groups])
    if len(resids) <= 5000:
        sw_stat, sw_p = stats.shapiro(resids)
    else:
        sw_stat, sw_p = stats.shapiro(np.random.default_rng(42).choice(resids, 5000, replace=False))

    lev_stat, lev_p = stats.levene(*groups)
    f_stat, f_p = stats.f_oneway(*groups)
    eta2_a = eta2_anova(groups)

    h_stat, h_p = stats.kruskal(*groups)
    eta2_h = eta2_kruskal(h_stat, k, n_total)

    pmat_tukey = tukey_pmat(sub, group_col, val_col, group_order)
    pmat_dunn = dunn_posthoc_holm(sub, group_col, val_col, group_order)

    means_dict = {g: float(np.mean(sub.loc[sub[group_col] == g, val_col])) for g in group_order}
    medians_dict = {g: float(np.median(sub.loc[sub[group_col] == g, val_col])) for g in group_order}

    cld_tukey = compact_letter_display(means_dict, pmat_tukey, alpha=0.05)
    cld_dunn = compact_letter_display(medians_dict, pmat_dunn, alpha=0.05)

    summary = {
        "n_total": n_total,
        "k_grupos": k,
        "shapiro_W": round(float(sw_stat), 4),
        "shapiro_p": float(sw_p),
        "normalidade_ok": bool(sw_p >= 0.05),
        "levene_F": round(float(lev_stat), 4),
        "levene_p": float(lev_p),
        "homocedasticidade_ok": bool(lev_p >= 0.05),
        "anova_F": round(float(f_stat), 4),
        "anova_p": float(f_p),
        "anova_eta2": round(eta2_a, 4),
        "kruskal_H": round(float(h_stat), 4),
        "kruskal_p": float(h_p),
        "kruskal_eta2H": round(eta2_h, 4),
        "efeito_kruskal": (
            "Grande" if eta2_h >= 0.14 else ("Moderado" if eta2_h >= 0.06 else "Pequeno")
        ),
    }

    per_group = []
    for g in group_order:
        vals = sub.loc[sub[group_col] == g, val_col].values
        per_group.append({
            "grupo": g,
            "n": len(vals),
            "media": round(float(np.mean(vals)), 2),
            "dp": round(float(np.std(vals, ddof=1)), 2),
            "cv_pct": round(100.0 * float(np.std(vals, ddof=1)) / float(np.mean(vals)), 2) if np.mean(vals) != 0 else np.nan,
            "mediana": round(float(np.median(vals)), 2),
            "iqr": round(float(np.percentile(vals, 75) - np.percentile(vals, 25)), 2),
            "p10": round(float(np.percentile(vals, 10)), 2),
            "p90": round(float(np.percentile(vals, 90)), 2),
            "tukey_cld": cld_tukey[g],
            "dunn_cld": cld_dunn[g],
        })
    return summary, per_group, pmat_tukey, pmat_dunn


def mann_kendall_sen(years, values):
    """Teste de Mann-Kendall (sem autocorrelação) + inclinação de Sen."""
    y = np.asarray(values, dtype=float)
    x = np.asarray(years, dtype=float)
    n = len(y)
    S = 0
    slopes = []
    for i in range(n - 1):
        for j in range(i + 1, n):
            diff = y[j] - y[i]
            if diff > 0:
                S += 1
            elif diff < 0:
                S -= 1
            if x[j] != x[i]:
                slopes.append(diff / (x[j] - x[i]))
    # Variância de S com correção de empates
    _, counts = np.unique(y, return_counts=True)
    tie_corr = np.sum(counts * (counts - 1) * (2 * counts + 5))
    var_s = (n * (n - 1) * (2 * n + 5) - tie_corr) / 18.0
    if S > 0:
        Z = (S - 1) / np.sqrt(var_s)
    elif S < 0:
        Z = (S + 1) / np.sqrt(var_s)
    else:
        Z = 0.0
    p = 2.0 * stats.norm.sf(abs(Z))
    sen_slope = float(np.median(slopes)) if slopes else 0.0
    tau = S / (0.5 * n * (n - 1))
    return {"n": n, "tau": round(float(tau), 4), "Z": round(float(Z), 4), "p": float(p), "sen_slope_ano": round(sen_slope, 4)}


def fit_quadratic_date(x, y, ref_date):
    """Ajusta y = a*x^2 + b*x + c e y = m*x + q; retorna parâmetros, R2, p-valores e ótimo."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    n = len(x)

    # Linear
    lin = stats.linregress(x, y)

    # Quadrático via OLS (X = [1, x, x^2])
    X = np.column_stack([np.ones(n), x, x ** 2])
    beta, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    c, b, a = beta
    y_hat = X @ beta
    ss_res = np.sum((y - y_hat) ** 2)
    ss_tot = np.sum((y - np.mean(y)) ** 2)
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
    r2_adj = 1.0 - (1.0 - r2) * (n - 1) / (n - 3) if n > 3 else r2
    df_res = n - 3
    mse = ss_res / df_res if df_res > 0 else np.nan
    f_mod = ((ss_tot - ss_res) / 2.0) / mse if mse > 0 else 0.0
    p_mod = float(stats.f.sf(f_mod, 2, df_res)) if df_res > 0 else 1.0

    # Erro-padrão e p-valor do termo quadrático (a)
    cov = mse * np.linalg.inv(X.T @ X)
    se_a = np.sqrt(cov[2, 2])
    t_a = a / se_a if se_a > 0 else 0.0
    p_a = float(2.0 * stats.t.sf(abs(t_a), df_res))

    # Vértice ótimo
    x_min, x_max = float(np.min(x)), float(np.max(x))
    if a < 0:
        x_opt_raw = -b / (2.0 * a)
        x_opt_clip = float(np.clip(x_opt_raw, x_min, x_max))
        dentro_dominio = bool(x_min <= x_opt_raw <= x_max)
        y_opt = float(a * x_opt_clip ** 2 + b * x_opt_clip + c)
        # Janela >= 95% do pico (a*x^2 + b*x + (c - 0.95*y_opt) >= 0)
        disc = b ** 2 - 4 * a * (c - 0.95 * y_opt)
        if disc >= 0:
            r1 = (-b + np.sqrt(disc)) / (2 * a)
            r2_root = (-b - np.sqrt(disc)) / (2 * a)
            j_ini = max(x_min, min(r1, r2_root))
            j_fim = min(x_max, max(r1, r2_root))
        else:
            j_ini, j_fim = x_min, x_max
    else:
        # Monotônica ou convexa: ótimo no extremo
        y_ini = a * x_min ** 2 + b * x_min + c
        y_fim = a * x_max ** 2 + b * x_max + c
        x_opt_raw = x_min if y_ini >= y_fim else x_max
        x_opt_clip = x_opt_raw
        dentro_dominio = True
        y_opt = float(max(y_ini, y_fim))
        j_ini, j_fim = np.nan, np.nan

    dt_opt = ref_date + timedelta(days=int(round(x_opt_clip)))
    dt_j_ini = (ref_date + timedelta(days=int(round(j_ini)))).strftime("%d/%m") if not np.isnan(j_ini) else ""
    dt_j_fim = (ref_date + timedelta(days=int(round(j_fim)))).strftime("%d/%m") if not np.isnan(j_fim) else ""

    return {
        "n": n,
        "lin_slope_dia": round(float(lin.slope), 4),
        "lin_r2": round(float(lin.rvalue ** 2), 4),
        "lin_p": float(lin.pvalue),
        "quad_a": round(float(a), 6),
        "quad_b": round(float(b), 4),
        "quad_c": round(float(c), 2),
        "quad_r2": round(float(r2), 4),
        "quad_r2_adj": round(float(r2_adj), 4),
        "quad_p_modelo": p_mod,
        "quad_p_termo_a": p_a,
        "concava_baixo": bool(a < 0),
        "x_opt_dias_raw": round(float(x_opt_raw), 2),
        "x_opt_dias": round(float(x_opt_clip), 2),
        "opt_dentro_janela": dentro_dominio,
        "data_otima_quad": dt_opt.strftime("%d/%m"),
        "y_opt_estimado": round(y_opt, 2),
        "janela_95pct_ini": dt_j_ini,
        "janela_95pct_fim": dt_j_fim,
    }


def parse_mmdd_days(ddmm_str, ref_month, ref_day):
    """Converte 'DD/MM' ou 'MM-DD' em dias desde (ref_month, ref_day) de um ano-base não bissexto."""
    if "/" in ddmm_str:
        d, m = map(int, ddmm_str.split("/"))
    else:
        m, d = map(int, ddmm_str.split("-"))
    ref = datetime(2001, ref_month, ref_day)
    yr = 2001 if (m > ref_month or (m == ref_month and d >= ref_day)) else 2002
    dt = datetime(yr, m, d)
    return (dt - ref).days


# =============================================================================
# 1. CARREGAR BASES E PREPARAR ONI (NOAA CPC)
# =============================================================================
soja = pd.read_csv(os.path.join(RES_DIR, "soja_simulacoes_base.csv"))
milho = pd.read_csv(os.path.join(RES_DIR, "milho2_simulacoes_base.csv"))
suc = pd.read_csv(os.path.join(RES_DIR, "sucessao_soja_milho2_ciclos.csv"))
oni = pd.read_csv(os.path.join(DADOS_DIR, "oni_noaa_cpc.csv"))

# Dias relativos
soja["dias_rel"] = soja["data_sem_mmdd"].apply(lambda s: parse_mmdd_days(s, 9, 1))
milho["dias_rel"] = milho["data_sem_mmdd"].apply(lambda s: parse_mmdd_days(s, 1, 1))
suc["dias_rel_soja"] = suc["data_sem_soja_mmdd"].apply(lambda s: parse_mmdd_days(s, 9, 1))

DATAS_SOJA = sorted(soja["data_sem_mmdd"].unique(), key=lambda s: parse_mmdd_days(s, 9, 1))
DATAS_MILHO = sorted(milho["data_sem_mmdd"].unique(), key=lambda s: parse_mmdd_days(s, 1, 1))

# Construir tabela ONI por safra (Soja: NDJ/DJF do ano de colheita; Milho 2ª safra: FMA/MAM do ano da safra)
oni_piv = oni.pivot(index="yr", columns="seas", values="anom")


def classify_oni(val):
    if pd.isna(val):
        return "Sem dado"
    if val >= 0.5:
        return "El Niño"
    elif val <= -0.5:
        return "La Niña"
    return "Neutro"


def classify_oni_intensidade(val):
    if pd.isna(val):
        return "Sem dado"
    if val >= 1.5:
        return "El Niño Forte"
    elif val >= 1.0:
        return "El Niño Moderado"
    elif val >= 0.5:
        return "El Niño Fraco"
    elif val <= -1.5:
        return "La Niña Forte"
    elif val <= -1.0:
        return "La Niña Moderada"
    elif val <= -0.5:
        return "La Niña Fraca"
    return "Neutro"


# Tabela ONI por safra de soja (2001/02 .. 2024/25)
oni_soja_rows = []
for safra in sorted(soja["safra"].unique()):
    y1 = int(safra.split("/")[0])
    y2 = y1 + 1
    # Período crítico da soja no Sudoeste PR: OND(y1), NDJ(y1), DJF(y2), JFM(y2)
    # Na tabela NOAA CPC, DJF pertence ao ano y2 (janeiro de y2), NDJ pertence a y1 (dezembro de y1).
    v_ond = oni_piv.loc[y1, "OND"] if y1 in oni_piv.index else np.nan
    v_ndj = oni_piv.loc[y1, "NDJ"] if y1 in oni_piv.index else np.nan
    v_djf = oni_piv.loc[y2, "DJF"] if y2 in oni_piv.index else np.nan
    v_jfm = oni_piv.loc[y2, "JFM"] if y2 in oni_piv.index else np.nan
    oni_verao = float(np.nanmean([v_ndj, v_djf]))  # pico verão austral (nov-fev)
    oni_ciclo = float(np.nanmean([v_ond, v_ndj, v_djf, v_jfm]))
    oni_soja_rows.append({
        "safra": safra,
        "ano_inicio": y1,
        "ano_fim": y2,
        "ONI_OND": v_ond,
        "ONI_NDJ": v_ndj,
        "ONI_DJF": v_djf,
        "ONI_JFM": v_jfm,
        "ONI_verao_NDJ_DJF": round(oni_verao, 3),
        "ONI_ciclo_OND_JFM": round(oni_ciclo, 3),
        "fase_ENOS": classify_oni(oni_verao),
        "intensidade_ENOS": classify_oni_intensidade(oni_verao),
    })
df_oni_soja = pd.DataFrame(oni_soja_rows)
df_oni_soja.to_csv(os.path.join(RES_DIR, "enos_classificacao_soja_2001_2025.csv"), index=False)

# Tabela ONI por safra de milho 2ª safra (2001 .. 2025)
oni_milho_rows = []
for yr in sorted(milho["ano_safra"].unique()):
    v_djf = oni_piv.loc[yr, "DJF"] if yr in oni_piv.index else np.nan
    v_jfm = oni_piv.loc[yr, "JFM"] if yr in oni_piv.index else np.nan
    v_fma = oni_piv.loc[yr, "FMA"] if yr in oni_piv.index else np.nan
    v_mam = oni_piv.loc[yr, "MAM"] if yr in oni_piv.index else np.nan
    v_amj = oni_piv.loc[yr, "AMJ"] if yr in oni_piv.index else np.nan
    oni_outono = float(np.nanmean([v_fma, v_mam]))  # período crítico floração/enchimento milho 2ª safra
    oni_milho_rows.append({
        "ano_safra": yr,
        "ONI_DJF": v_djf,
        "ONI_JFM": v_jfm,
        "ONI_FMA": v_fma,
        "ONI_MAM": v_mam,
        "ONI_AMJ": v_amj,
        "ONI_outono_FMA_MAM": round(oni_outono, 3),
        "fase_ENOS_outono": classify_oni(oni_outono),
        "fase_ENOS_DJF": classify_oni(v_djf),
        "intensidade_ENOS_outono": classify_oni_intensidade(oni_outono),
    })
df_oni_milho = pd.DataFrame(oni_milho_rows)
df_oni_milho.to_csv(os.path.join(RES_DIR, "enos_classificacao_milho2_2001_2025.csv"), index=False)

soja = soja.merge(df_oni_soja[["safra", "ONI_verao_NDJ_DJF", "ONI_ciclo_OND_JFM", "fase_ENOS", "intensidade_ENOS"]], on="safra", how="left")
milho = milho.merge(df_oni_milho[["ano_safra", "ONI_DJF", "ONI_outono_FMA_MAM", "fase_ENOS_outono", "fase_ENOS_DJF"]], on="ano_safra", how="left")
suc = suc.merge(df_oni_soja[["safra", "ONI_verao_NDJ_DJF", "fase_ENOS"]], on="safra", how="left")

# =============================================================================
# 2. ANOVA / KRUSKAL-WALLIS / TUKEY / DUNN-HOLM POR DATA DE SEMEADURA
# =============================================================================
res_global_datas = []
res_cld_datas = []

# 2A. Soja (Regional + por município)
for escopo, df_sub in [("Regional", soja)] + [(m, soja[soja["municipio"] == m]) for m in MUN_ORDER]:
    for var in ["PPf", "PA", "EC"]:
        summ, per_g, _, _ = run_group_tests(df_sub, "data_sem_mmdd", var, DATAS_SOJA)
        res_global_datas.append({"cultura": "Soja", "escopo": escopo, "variavel": var, **summ})
        for row in per_g:
            res_cld_datas.append({"cultura": "Soja", "escopo": escopo, "variavel": var, **row})

# 2B. Milho 2ª safra (Regional + por município)
for escopo, df_sub in [("Regional", milho)] + [(m, milho[milho["municipio"] == m]) for m in MUN_ORDER]:
    for var in ["PPf", "PA", "PA_ajust_geada", "EC"]:
        summ, per_g, _, _ = run_group_tests(df_sub, "data_sem_mmdd", var, DATAS_MILHO)
        res_global_datas.append({"cultura": "Milho_2safra", "escopo": escopo, "variavel": var, **summ})
        for row in per_g:
            res_cld_datas.append({"cultura": "Milho_2safra", "escopo": escopo, "variavel": var, **row})

# 2C. Sucessão Soja -> Milho 2ª safra (Regional + por município)
for escopo, df_sub in [("Regional", suc)] + [(m, suc[suc["municipio"] == m]) for m in MUN_ORDER]:
    for var in ["PA_total_sistema", "PA_total_ajust_geada"]:
        summ, per_g, _, _ = run_group_tests(df_sub, "data_sem_soja_mmdd", var, DATAS_SOJA)
        res_global_datas.append({"cultura": "Sucessao", "escopo": escopo, "variavel": var, **summ})
        for row in per_g:
            res_cld_datas.append({"cultura": "Sucessao", "escopo": escopo, "variavel": var, **row})

df_global_datas = pd.DataFrame(res_global_datas)
df_cld_datas = pd.DataFrame(res_cld_datas)
df_global_datas.to_csv(os.path.join(RES_DIR, "estatistica_testes_por_data.csv"), index=False)
df_cld_datas.to_csv(os.path.join(RES_DIR, "estatistica_grupos_cld_por_data.csv"), index=False)

# =============================================================================
# 3. ANOVA / KRUSKAL-WALLIS / TUKEY / DUNN-HOLM ENTRE MUNICÍPIOS + ALTITUDE
# =============================================================================
res_global_mun = []
res_cld_mun = []
res_alt_corr = []

# Subsets: Todas as datas e Janela ZARC principal (Soja: 01/10 a 21/11; Milho: 01/01 a 21/02)
soja_zarc = soja[soja["data_sem_mmdd"].isin(["01/10", "11/10", "21/10", "01/11", "11/11", "21/11"])]
milho_zarc = milho[milho["data_sem_mmdd"].isin(["01/01", "11/01", "21/01", "01/02", "11/02", "21/02"])]
suc_zarc = suc[suc["data_sem_soja_mmdd"].isin(["11/09", "21/09", "01/10", "11/10"])]

mun_datasets = [
    ("Soja", "Todas_11_datas", soja, ["PPf", "PA", "EC", "DEF_ciclo"]),
    ("Soja", "Janela_ZARC_OutNov", soja_zarc, ["PPf", "PA", "EC", "DEF_ciclo"]),
    ("Milho_2safra", "Todas_9_datas", milho, ["PPf", "PA", "PA_ajust_geada", "EC", "DEF_ciclo"]),
    ("Milho_2safra", "Janela_ZARC_JanFev", milho_zarc, ["PPf", "PA", "PA_ajust_geada", "EC", "DEF_ciclo"]),
    ("Sucessao", "Antecipada_SetOut", suc_zarc, ["PA_total_sistema", "PA_total_ajust_geada"]),
]

for cult, recorte, df_sub, vars_list in mun_datasets:
    for var in vars_list:
        summ, per_g, _, _ = run_group_tests(df_sub, "municipio", var, MUN_ORDER)
        res_global_mun.append({"cultura": cult, "recorte": recorte, "variavel": var, **summ})
        for row in per_g:
            alt = float(df_sub.loc[df_sub["municipio"] == row["grupo"], "alt_m"].iloc[0])
            res_cld_mun.append({"cultura": cult, "recorte": recorte, "variavel": var, "alt_m": alt, **row})

        # Correlação e regressão das médias municipais vs altitude
        g_means = df_sub.groupby(["municipio", "alt_m"], as_index=False)[var].mean()
        r_p, p_p = stats.pearsonr(g_means["alt_m"], g_means[var])
        r_s, p_s = stats.spearmanr(g_means["alt_m"], g_means[var])
        lin = stats.linregress(g_means["alt_m"], g_means[var])
        res_alt_corr.append({
            "cultura": cult,
            "recorte": recorte,
            "variavel": var,
            "pearson_r": round(float(r_p), 4),
            "pearson_p": float(p_p),
            "spearman_rho": round(float(r_s), 4),
            "spearman_p": float(p_s),
            "slope_por_100m": round(float(lin.slope * 100.0), 2),
            "intercepto": round(float(lin.intercept), 2),
            "r2_linear": round(float(lin.rvalue ** 2), 4),
        })

pd.DataFrame(res_global_mun).to_csv(os.path.join(RES_DIR, "estatistica_testes_por_municipio.csv"), index=False)
pd.DataFrame(res_cld_mun).to_csv(os.path.join(RES_DIR, "estatistica_grupos_cld_por_municipio.csv"), index=False)
pd.DataFrame(res_alt_corr).to_csv(os.path.join(RES_DIR, "estatistica_gradiente_altitude.csv"), index=False)

# =============================================================================
# 4. REGRESSÕES QUADRÁTICAS POR DATA DE SEMEADURA E DATAS ÓTIMAS ESTATÍSTICAS
# =============================================================================
reg_rows = []

# 4A. Soja (ajustada sobre as médias por data e sobre todos os ciclos individuais)
ref_soja = datetime(2001, 9, 1)
for escopo, df_sub in [("Regional", soja)] + [(m, soja[soja["municipio"] == m]) for m in MUN_ORDER]:
    g_mean = df_sub.groupby(["data_sem_mmdd", "dias_rel"], as_index=False)[["PPf", "PA", "EC"]].mean()
    for var in ["PPf", "PA", "EC"]:
        fit_m = fit_quadratic_date(g_mean["dias_rel"], g_mean[var], ref_soja)
        fit_all = fit_quadratic_date(df_sub["dias_rel"], df_sub[var], ref_soja)
        reg_rows.append({
            "cultura": "Soja",
            "escopo": escopo,
            "variavel": var,
            "base_ajuste": "Medias_por_data",
            **fit_m,
            "quad_r2_ciclos_ind": fit_all["quad_r2"],
            "quad_p_ciclos_ind": fit_all["quad_p_modelo"],
        })

# 4B. Milho 2ª safra
ref_milho = datetime(2001, 1, 1)
for escopo, df_sub in [("Regional", milho)] + [(m, milho[milho["municipio"] == m]) for m in MUN_ORDER]:
    g_mean = df_sub.groupby(["data_sem_mmdd", "dias_rel"], as_index=False)[["PPf", "PA", "PA_ajust_geada", "EC"]].mean()
    for var in ["PPf", "PA", "PA_ajust_geada", "EC"]:
        fit_m = fit_quadratic_date(g_mean["dias_rel"], g_mean[var], ref_milho)
        fit_all = fit_quadratic_date(df_sub["dias_rel"], df_sub[var], ref_milho)
        reg_rows.append({
            "cultura": "Milho_2safra",
            "escopo": escopo,
            "variavel": var,
            "base_ajuste": "Medias_por_data",
            **fit_m,
            "quad_r2_ciclos_ind": fit_all["quad_r2"],
            "quad_p_ciclos_ind": fit_all["quad_p_modelo"],
        })

# 4C. Sucessão Soja -> Milho 2ª safra
for escopo, df_sub in [("Regional", suc)] + [(m, suc[suc["municipio"] == m]) for m in MUN_ORDER]:
    g_mean = df_sub.groupby(["data_sem_soja_mmdd", "dias_rel_soja"], as_index=False)[["PA_total_sistema", "PA_total_ajust_geada"]].mean()
    for var in ["PA_total_sistema", "PA_total_ajust_geada"]:
        fit_m = fit_quadratic_date(g_mean["dias_rel_soja"], g_mean[var], ref_soja)
        fit_all = fit_quadratic_date(df_sub["dias_rel_soja"], df_sub[var], ref_soja)
        reg_rows.append({
            "cultura": "Sucessao",
            "escopo": escopo,
            "variavel": var,
            "base_ajuste": "Medias_por_data",
            **fit_m,
            "quad_r2_ciclos_ind": fit_all["quad_r2"],
            "quad_p_ciclos_ind": fit_all["quad_p_modelo"],
        })

df_reg = pd.DataFrame(reg_rows)
df_reg.to_csv(os.path.join(RES_DIR, "estatistica_regressoes_datas_otimas.csv"), index=False)

# =============================================================================
# 5. EFEITO DO ENOS (EL NIÑO / LA NIÑA / NEUTRO) — SOJA E MILHO 2ª SAFRA
# =============================================================================
FASES_ENOS = ["El Niño", "Neutro", "La Niña"]

enos_testes = []
enos_resumo = []
enos_corr = []

# 5A. Soja (Janela ZARC Out-Nov: 01/10 a 21/11) — Regional (média por safra e todos os ciclos) + por município
soja_z = soja[soja["data_sem_mmdd"].isin(["01/10", "11/10", "21/10", "01/11", "11/11", "21/11"])].copy()
soja_safra_reg = soja_z.groupby(["safra", "fase_ENOS", "ONI_verao_NDJ_DJF"], as_index=False).agg(
    PPf=("PPf", "mean"),
    PA=("PA", "mean"),
    EC=("EC", "mean"),
    Chuva_ciclo=("Chuva_ciclo", "mean"),
    DEF_ciclo=("DEF_ciclo", "mean"),
    Tmed_ciclo=("Tmed_ciclo", "mean"),
    freq_seca_severa=("EC", lambda s: 100.0 * np.mean(s <= 0.50)),
)
soja_safra_reg.to_csv(os.path.join(RES_DIR, "enos_soja_por_safra_regional.csv"), index=False)

for nivel, df_e in [("Regional_safras_n24", soja_safra_reg), ("Regional_ciclos_ZARC", soja_z)]:
    for var in ["PA", "EC", "Chuva_ciclo", "DEF_ciclo", "PPf"]:
        summ, per_g, _, _ = run_group_tests(df_e, "fase_ENOS", var, FASES_ENOS)
        enos_testes.append({"cultura": "Soja", "escopo": nivel, "variavel": var, **summ})
        for row in per_g:
            enos_resumo.append({"cultura": "Soja", "escopo": nivel, "variavel": var, **row})
        r_p, p_p = stats.pearsonr(df_e["ONI_verao_NDJ_DJF"], df_e[var])
        r_s, p_s = stats.spearmanr(df_e["ONI_verao_NDJ_DJF"], df_e[var])
        enos_corr.append({
            "cultura": "Soja", "escopo": nivel, "indice_ONI": "ONI_verao_NDJ_DJF",
            "variavel": var, "n": len(df_e),
            "pearson_r": round(float(r_p), 4), "pearson_p": float(p_p),
            "spearman_rho": round(float(r_s), 4), "spearman_p": float(p_s),
        })

# Por município (Soja ZARC, média por safra n=24 por município)
soja_mun_safra = soja_z.groupby(["municipio", "alt_m", "safra", "fase_ENOS", "ONI_verao_NDJ_DJF"], as_index=False).agg(
    PPf=("PPf", "mean"), PA=("PA", "mean"), EC=("EC", "mean"),
    Chuva_ciclo=("Chuva_ciclo", "mean"), DEF_ciclo=("DEF_ciclo", "mean"),
)
for m in MUN_ORDER:
    df_m = soja_mun_safra[soja_mun_safra["municipio"] == m]
    for var in ["PA", "EC", "Chuva_ciclo", "DEF_ciclo"]:
        summ, per_g, _, _ = run_group_tests(df_m, "fase_ENOS", var, FASES_ENOS)
        enos_testes.append({"cultura": "Soja", "escopo": m, "variavel": var, **summ})
        for row in per_g:
            enos_resumo.append({"cultura": "Soja", "escopo": m, "variavel": var, **row})
        r_p, p_p = stats.pearsonr(df_m["ONI_verao_NDJ_DJF"], df_m[var])
        r_s, p_s = stats.spearmanr(df_m["ONI_verao_NDJ_DJF"], df_m[var])
        enos_corr.append({
            "cultura": "Soja", "escopo": m, "indice_ONI": "ONI_verao_NDJ_DJF",
            "variavel": var, "n": len(df_m),
            "pearson_r": round(float(r_p), 4), "pearson_p": float(p_p),
            "spearman_rho": round(float(r_s), 4), "spearman_p": float(p_s),
        })

# 5B. Milho 2ª safra (Janela ZARC Jan-Fev: 01/01 a 21/02)
milho_z = milho[milho["data_sem_mmdd"].isin(["01/01", "11/01", "21/01", "01/02", "11/02", "21/02"])].copy()
milho_safra_reg = milho_z.groupby(["ano_safra", "fase_ENOS_outono", "fase_ENOS_DJF", "ONI_outono_FMA_MAM", "ONI_DJF"], as_index=False).agg(
    PPf=("PPf", "mean"),
    PA=("PA", "mean"),
    PA_ajust_geada=("PA_ajust_geada", "mean"),
    EC=("EC", "mean"),
    Chuva_ciclo=("Chuva_ciclo", "mean"),
    DEF_ciclo=("DEF_ciclo", "mean"),
    Tmin_ate_mat=("Tmin_ate_mat", "mean"),
    freq_geada=("geada_2c_ate_mat", lambda s: 100.0 * np.mean(s)),
)
milho_safra_reg.to_csv(os.path.join(RES_DIR, "enos_milho2_por_safra_regional.csv"), index=False)

for nivel, df_e, fase_col, oni_col in [
    ("Regional_safras_n25_FMA_MAM", milho_safra_reg, "fase_ENOS_outono", "ONI_outono_FMA_MAM"),
    ("Regional_safras_n25_DJF_ant", milho_safra_reg, "fase_ENOS_DJF", "ONI_DJF"),
    ("Regional_ciclos_ZARC_FMA_MAM", milho_z, "fase_ENOS_outono", "ONI_outono_FMA_MAM"),
]:
    for var in ["PA", "PA_ajust_geada", "EC", "Chuva_ciclo", "DEF_ciclo"]:
        summ, per_g, _, _ = run_group_tests(df_e, fase_col, var, FASES_ENOS)
        enos_testes.append({"cultura": "Milho_2safra", "escopo": nivel, "variavel": var, **summ})
        for row in per_g:
            enos_resumo.append({"cultura": "Milho_2safra", "escopo": nivel, "variavel": var, **row})
        r_p, p_p = stats.pearsonr(df_e[oni_col], df_e[var])
        r_s, p_s = stats.spearmanr(df_e[oni_col], df_e[var])
        enos_corr.append({
            "cultura": "Milho_2safra", "escopo": nivel, "indice_ONI": oni_col,
            "variavel": var, "n": len(df_e),
            "pearson_r": round(float(r_p), 4), "pearson_p": float(p_p),
            "spearman_rho": round(float(r_s), 4), "spearman_p": float(p_s),
        })

# Por município (Milho 2ª safra ZARC, média por safra n=25 por município, fase outono FMA/MAM)
milho_mun_safra = milho_z.groupby(["municipio", "alt_m", "ano_safra", "fase_ENOS_outono", "ONI_outono_FMA_MAM"], as_index=False).agg(
    PPf=("PPf", "mean"), PA=("PA", "mean"), PA_ajust_geada=("PA_ajust_geada", "mean"),
    EC=("EC", "mean"), Chuva_ciclo=("Chuva_ciclo", "mean"), DEF_ciclo=("DEF_ciclo", "mean"),
)
for m in MUN_ORDER:
    df_m = milho_mun_safra[milho_mun_safra["municipio"] == m]
    for var in ["PA", "PA_ajust_geada", "EC", "Chuva_ciclo", "DEF_ciclo"]:
        summ, per_g, _, _ = run_group_tests(df_m, "fase_ENOS_outono", var, FASES_ENOS)
        enos_testes.append({"cultura": "Milho_2safra", "escopo": m, "variavel": var, **summ})
        for row in per_g:
            enos_resumo.append({"cultura": "Milho_2safra", "escopo": m, "variavel": var, **row})
        r_p, p_p = stats.pearsonr(df_m["ONI_outono_FMA_MAM"], df_m[var])
        r_s, p_s = stats.spearmanr(df_m["ONI_outono_FMA_MAM"], df_m[var])
        enos_corr.append({
            "cultura": "Milho_2safra", "escopo": m, "indice_ONI": "ONI_outono_FMA_MAM",
            "variavel": var, "n": len(df_m),
            "pearson_r": round(float(r_p), 4), "pearson_p": float(p_p),
            "spearman_rho": round(float(r_s), 4), "spearman_p": float(p_s),
        })

pd.DataFrame(enos_testes).to_csv(os.path.join(RES_DIR, "enos_testes_estatisticos.csv"), index=False)
pd.DataFrame(enos_resumo).to_csv(os.path.join(RES_DIR, "enos_resumo_fases.csv"), index=False)
pd.DataFrame(enos_corr).to_csv(os.path.join(RES_DIR, "enos_correlacoes_oni.csv"), index=False)

# =============================================================================
# 6. TENDÊNCIAS TEMPORAIS (MANN-KENDALL + SEN'S SLOPE · 2001–2025)
# =============================================================================
tend_rows = []

# Soja ZARC (24 safras: 2001/02 .. 2024/25)
soja_safra_reg["ano_inicio"] = soja_safra_reg["safra"].apply(lambda s: int(s.split("/")[0]))
soja_safra_reg = soja_safra_reg.sort_values("ano_inicio")
for var in ["PPf", "PA", "EC", "Chuva_ciclo", "DEF_ciclo", "Tmed_ciclo"]:
    mk = mann_kendall_sen(soja_safra_reg["ano_inicio"], soja_safra_reg[var])
    tend_rows.append({"cultura": "Soja_ZARC", "escopo": "Regional", "variavel": var, **mk})

# Milho 2ª safra ZARC (25 safras: 2001 .. 2025)
milho_safra_reg = milho_safra_reg.sort_values("ano_safra")
for var in ["PPf", "PA", "PA_ajust_geada", "EC", "Chuva_ciclo", "DEF_ciclo", "Tmin_ate_mat"]:
    mk = mann_kendall_sen(milho_safra_reg["ano_safra"], milho_safra_reg[var])
    tend_rows.append({"cultura": "Milho2_ZARC", "escopo": "Regional", "variavel": var, **mk})

# Por município (PA e Tmed/Tmin)
for m in MUN_ORDER:
    df_ms = soja_mun_safra[soja_mun_safra["municipio"] == m].copy()
    df_ms["ano_inicio"] = df_ms["safra"].apply(lambda s: int(s.split("/")[0]))
    df_ms = df_ms.sort_values("ano_inicio")
    for var in ["PPf", "PA", "EC", "Chuva_ciclo"]:
        mk = mann_kendall_sen(df_ms["ano_inicio"], df_ms[var])
        tend_rows.append({"cultura": "Soja_ZARC", "escopo": m, "variavel": var, **mk})

    df_mm = milho_mun_safra[milho_mun_safra["municipio"] == m].sort_values("ano_safra")
    for var in ["PPf", "PA", "PA_ajust_geada", "EC", "Chuva_ciclo"]:
        mk = mann_kendall_sen(df_mm["ano_safra"], df_mm[var])
        tend_rows.append({"cultura": "Milho2_ZARC", "escopo": m, "variavel": var, **mk})

df_tend = pd.DataFrame(tend_rows)
df_tend.to_csv(os.path.join(RES_DIR, "estatistica_tendencias_mann_kendall.csv"), index=False)

# =============================================================================
# IMPRESSÃO DE RESUMO EXECUTIVO PARA AUDITORIA
# =============================================================================
print("=== 1. CLASSIFICAÇÃO ENOS (NOAA CPC ONI) ===")
print("Soja (24 safras, NDJ/DJF):", df_oni_soja["fase_ENOS"].value_counts().to_dict())
print("Milho 2ª safra (25 safras, FMA/MAM):", df_oni_milho["fase_ENOS_outono"].value_counts().to_dict())

print("\n=== 2. TESTES GLOBAIS POR DATA DE SEMEADURA (REGIONAL) ===")
print(df_global_datas[df_global_datas["escopo"] == "Regional"][
    ["cultura", "variavel", "shapiro_p", "anova_F", "anova_p", "anova_eta2", "kruskal_H", "kruskal_p", "kruskal_eta2H", "efeito_kruskal"]
].to_string(index=False))

print("\n=== 3. CLD REGIONAL POR DATA — SOJA (PA) ===")
print(df_cld_datas[(df_cld_datas["cultura"] == "Soja") & (df_cld_datas["escopo"] == "Regional") & (df_cld_datas["variavel"] == "PA")][
    ["grupo", "media", "mediana", "cv_pct", "tukey_cld", "dunn_cld"]
].to_string(index=False))

print("\n=== 4. CLD REGIONAL POR DATA — MILHO 2ª SAFRA (PA_ajust_geada) ===")
print(df_cld_datas[(df_cld_datas["cultura"] == "Milho_2safra") & (df_cld_datas["escopo"] == "Regional") & (df_cld_datas["variavel"] == "PA_ajust_geada")][
    ["grupo", "media", "mediana", "cv_pct", "tukey_cld", "dunn_cld"]
].to_string(index=False))

print("\n=== 5. TESTES GLOBAIS ENTRE MUNICÍPIOS (JANELA ZARC) ===")
df_gm = pd.DataFrame(res_global_mun)
print(df_gm[df_gm["recorte"].str.contains("ZARC|Antecipada")][
    ["cultura", "recorte", "variavel", "anova_F", "anova_p", "kruskal_H", "kruskal_p", "kruskal_eta2H", "efeito_kruskal"]
].to_string(index=False))

print("\n=== 6. GRADIENTE ALTITUDINAL (SLOPE POR 100 m) ===")
print(pd.DataFrame(res_alt_corr)[
    ["cultura", "recorte", "variavel", "pearson_r", "pearson_p", "spearman_rho", "slope_por_100m", "r2_linear"]
].to_string(index=False))

print("\n=== 7. REGRESSÕES QUADRÁTICAS E DATAS ÓTIMAS (REGIONAL) ===")
print(df_reg[df_reg["escopo"] == "Regional"][
    ["cultura", "variavel", "lin_slope_dia", "quad_r2", "quad_p_modelo", "quad_p_termo_a", "data_otima_quad", "y_opt_estimado", "janela_95pct_ini", "janela_95pct_fim"]
].to_string(index=False))

print("\n=== 8. EFEITO ENOS REGIONAL (MÉDIA POR SAFRA) ===")
df_er = pd.DataFrame(enos_resumo)
df_et = pd.DataFrame(enos_testes)
print("-- Soja (n=24 safras, NDJ/DJF) --")
print(df_et[(df_et["cultura"] == "Soja") & (df_et["escopo"] == "Regional_safras_n24")][
    ["variavel", "anova_F", "anova_p", "kruskal_H", "kruskal_p", "kruskal_eta2H", "efeito_kruskal"]
].to_string(index=False))
print(df_er[(df_er["cultura"] == "Soja") & (df_er["escopo"] == "Regional_safras_n24") & (df_er["variavel"].isin(["PA", "EC", "Chuva_ciclo", "DEF_ciclo"]))][
    ["variavel", "grupo", "n", "media", "mediana", "dp", "tukey_cld", "dunn_cld"]
].to_string(index=False))

print("\n-- Milho 2ª safra (n=25 safras, FMA/MAM e DJF ant.) --")
print(df_et[(df_et["cultura"] == "Milho_2safra") & (df_et["escopo"].str.contains("n25"))][
    ["escopo", "variavel", "anova_F", "anova_p", "kruskal_H", "kruskal_p", "kruskal_eta2H"]
].to_string(index=False))
print(df_er[(df_er["cultura"] == "Milho_2safra") & (df_er["escopo"] == "Regional_safras_n25_FMA_MAM") & (df_er["variavel"].isin(["PA", "PA_ajust_geada", "EC", "Chuva_ciclo"]))][
    ["variavel", "grupo", "n", "media", "mediana", "dp", "tukey_cld", "dunn_cld"]
].to_string(index=False))

print("\n=== 9. CORRELAÇÕES CONTÍNUAS COM ONI (REGIONAL SAFRAS) ===")
df_ec = pd.DataFrame(enos_corr)
print(df_ec[df_ec["escopo"].str.contains("safras")][
    ["cultura", "indice_ONI", "variavel", "pearson_r", "pearson_p", "spearman_rho", "spearman_p"]
].to_string(index=False))

print("\n=== 10. TENDÊNCIAS TEMPORAIS (MANN-KENDALL · REGIONAL 2001-2025) ===")
print(df_tend[df_tend["escopo"] == "Regional"].to_string(index=False))
