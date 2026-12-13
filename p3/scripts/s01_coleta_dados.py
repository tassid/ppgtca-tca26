"""Sessão 1 — Coleta e organização dos dados para a P3 (MZA-FAO · Sudoeste do PR)."""
import io
import json
import pathlib
import time
import urllib.request
import zipfile

import pandas as pd

ROOT = pathlib.Path("ctx/p3")
DADOS = ROOT / "dados"
(DADOS / "xavier").mkdir(parents=True, exist_ok=True)
(DADOS / "power").mkdir(parents=True, exist_ok=True)
(DADOS / "ibge").mkdir(parents=True, exist_ok=True)
(DADOS / "p2_ref").mkdir(parents=True, exist_ok=True)

# 10 municípios do Sudoeste do PR (mesmas coordenadas e altitudes da P2 + códigos IBGE)
MUNICIPIOS = {
    "palmas":            ("Palmas",            -26.4498, -51.8131, 1198.6, "4117602"),
    "clevelandia":       ("Clevelândia",       -26.3441, -52.3572,  894.7, "4105706"),
    "coronel_vivida":    ("Coronel Vivida",    -25.9936, -52.5628,  735.8, "4106506"),
    "pato_branco":       ("Pato Branco",       -26.1170, -52.6830,  702.0, "4118501"),
    "chopinzinho":       ("Chopinzinho",       -25.8107, -52.4558,  648.8, "4105409"),
    "francisco_beltrao": ("Francisco Beltrão", -26.0830, -53.0670,  584.0, "4108403"),
    "dois_vizinhos":     ("Dois Vizinhos",     -25.6990, -53.0950,  545.0, "4107207"),
    "planalto":          ("Planalto",          -25.7338, -53.7099,  426.7, "4119806"),
    "realeza":           ("Realeza",           -25.6737, -53.5431,  375.2, "4121406"),
    "capanema":          ("Capanema",          -25.6096, -53.7619,  276.0, "4104501"),
}

# Salva tabela de municípios
pd.DataFrame([
    {"chave": k, "municipio": v[0], "lat": v[1], "lon": v[2], "alt_m": v[3], "cod_ibge": v[4]}
    for k, v in MUNICIPIOS.items()
]).to_csv(DADOS / "municipios_sudoeste.csv", index=False)

# 1) Extrair BR-DWGD diários da P1 (3 municípios) e referências mensais/decendiais da P2
zip_path = r"C:\Users\TASSI\Downloads\TCA26 - Relações Físicas do Ambiente Agrícola-20261212T221213Z-1-001.zip"
with zipfile.ZipFile(zip_path) as z:
    for k in ["pato_branco", "francisco_beltrao", "dois_vizinhos"]:
        target = f"brdwgd_{k}_2001_2025.csv"
        matches = [n for n in z.namelist() if n.endswith(target)]
        if matches:
            out = DADOS / "xavier" / target
            out.write_bytes(z.read(matches[0]))
            df = pd.read_csv(out)
            print(f"[Xavier P1] {k}: {len(df)} linhas, cols={df.columns.tolist()[:8]}")

    # Extrair sub-zip v6 da P2 (séries mensais reais do Xavier 2001-2020 dos 10 municípios)
    v6_matches = [n for n in z.namelist() if n.endswith("P2_TCA26_scripts_resultados_figuras_v6.zip")]
    if v6_matches:
        with zipfile.ZipFile(io.BytesIO(z.read(v6_matches[0]))) as sz:
            for fname in ["I_eto_mensal.csv", "K_series_mensais_bases.csv", "I_normais_eto.csv"]:
                m2 = [sn for sn in sz.namelist() if sn.endswith(fname)]
                if m2:
                    (DADOS / "p2_ref" / fname).write_bytes(sz.read(m2[0]))
                    print(f"[P2 ref] extraído {fname}")

# Copiar decendial P3 da P2 v7
p3_dec_src = pathlib.Path("ctx/res_v7/resultados/P3_eto_chuva_decendial_2001_2020.csv")
if p3_dec_src.exists():
    (DADOS / "p2_ref" / "P3_eto_chuva_decendial_2001_2020.csv").write_bytes(p3_dec_src.read_bytes())
    print("[P2 ref] copiado P3_eto_chuva_decendial_2001_2020.csv")

# 2) Baixar NASA POWER diário (2001-01-01 a 2025-12-31) para os 10 municípios
VARS_POWER = "PRECTOTCORR,T2M_MAX,T2M_MIN,RH2M,WS2M,ALLSKY_SFC_SW_DWN"
print("\n=== Baixando NASA POWER diário (2001–2025) ===")
for k, (nome, lat, lon, alt, ibge) in MUNICIPIOS.items():
    out_csv = DADOS / "power" / f"power_{k}_2001_2025.csv"
    if out_csv.exists() and out_csv.stat().st_size > 100000:
        print(f"  [cache] {nome}")
        continue
    url = (
        f"https://power.larc.nasa.gov/api/temporal/daily/point"
        f"?parameters={VARS_POWER}&community=AG&longitude={lon}&latitude={lat}"
        f"&start=20010101&end=20251231&format=JSON"
    )
    ok = False
    for tent in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "UTFPR-PPGTCA-P3/1.0"})
            with urllib.request.urlopen(req, timeout=60) as resp:
                js = json.loads(resp.read().decode("utf-8"))
            params = js["properties"]["parameter"]
            df_p = pd.DataFrame(params)
            df_p.index = pd.to_datetime(df_p.index, format="%Y%m%d")
            df_p.index.name = "data"
            df_p = df_p.replace(-999.0, float("nan"))
            df_p.to_csv(out_csv)
            print(f"  [OK] {nome:18s}: {len(df_p)} dias, NaN={int(df_p.isna().sum().sum())}")
            ok = True
            break
        except Exception as e:
            print(f"  [retry {tent+1}] {nome}: {e}")
            time.sleep(3)
    if not ok:
        print(f"  [FALHA] {nome}")
    time.sleep(0.5)

# 3) Baixar IBGE/SIDRA (PAM) — Soja (tabela 1612, produto 2713) e Milho 1ª/2ª safra (tabela 839)
cods = ",".join(v[4] for v in MUNICIPIOS.values())
print("\n=== Baixando IBGE/SIDRA (PAM) ===")

def baixa_sidra(url, out_path, label):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "UTFPR-PPGTCA-P3/1.0"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
        df = pd.DataFrame(raw[1:]).rename(columns=raw[0])
        df.to_csv(out_path, index=False, encoding="utf-8-sig")
        print(f"  [OK] {label}: {len(df)} registros -> {out_path.name}")
        return df
    except Exception as e:
        print(f"  [ERRO] {label}: {e}")
        return None

# Soja: tabela 1612 (Lavouras temporárias), variável 112 (Rendimento médio kg/ha) e 216 (Área colhida ha), c81=2713 (Soja em grão)
url_soja = f"https://apisidra.ibge.gov.br/values/t/1612/n6/{cods}/v/112,216/p/2001-2024/c81/2713"
baixa_sidra(url_soja, DADOS / "ibge" / "sidra_soja_2001_2024.csv", "Soja (t1612)")

# Milho 1ª e 2ª safra: tabela 839 (Milho 1ª e 2ª safra), variável 112 (Rendimento médio kg/ha) e 216 (Área colhida ha), c81=all
url_milho = f"https://apisidra.ibge.gov.br/values/t/839/n6/{cods}/v/112,216/p/2003-2024/c81/all"
baixa_sidra(url_milho, DADOS / "ibge" / "sidra_milho_safras_2003_2024.csv", "Milho 1ª/2ª safra (t839)")

print("\nConcluído!")
