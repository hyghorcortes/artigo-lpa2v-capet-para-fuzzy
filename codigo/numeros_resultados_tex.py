"""Macros LaTeX (\\nRes...) para as seções Experimental setup e Results (varredura, série sintética, Intel Lab)
do manuscrito estendido, a partir de resultados/*.json. As macros do Monte Carlo por trecho (\\nSint...) já
vêm de numeros_tex.py e não são repetidas aqui.

Uso (na raiz): python3 codigo/numeros_resultados_tex.py  ->  manuscrito_q1/numeros_resultados.tex
"""
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
R = RAIZ / "resultados"


def pct(x, d=0):
    return f"{100 * x:.{d}f}\\%"


def f(x, d=2):
    v = round(x, d)
    t = f"{v + 0.0 if v != 0 else 0.0:.{d}f}"
    return t.replace("-", "\\ensuremath{-}", 1) if t.startswith("-") else t   # sinal de menos em texto e em matemática      # evita o "-0.00"


def inteiro(x):
    return f"{x:.0f}"


def main():
    VA = json.loads((R / "varredura.json").read_text(encoding="utf-8"))
    EC = json.loads((R / "estudo_caso.json").read_text(encoding="utf-8"))
    SER = json.loads((R / "serie.json").read_text(encoding="utf-8"))
    CR = json.loads((R / "caso_real.json").read_text(encoding="utf-8"))
    mac = {}

    # ---- parâmetros da série sintética (setup)
    pr, tr = EC["parametros"], EC["trechos"]
    for k, nome in (("t_min", "Tmin"), ("t_max", "Tmax"), ("t_normal", "Tnormal"), ("t_alta", "Talta"),
                    ("t_degrau", "Tdegrau"), ("desvio_subito", "DesvioSubito")):
        mac[nome] = inteiro(pr[k])
    mac["DesvioCal"] = f(pr["desvio_cal"], 1)
    mac["Ruido"] = f(pr["ruido"], 1)
    mac["Deriva"] = f(pr["deriva"], 2)
    mac["DerivaDct"] = f(pr["deriva"] / (pr["t_max"] - pr["t_min"]), 4)
    mac["Na"] = str(pr["n_a"])
    mac["S"] = f(pr["s"], 1)
    mac["Amostras"] = str(pr["amostras"])
    for k, nome in (("t_normal", "GrauNormal"), ("t_alta", "GrauAlta"), ("t_degrau", "GrauDegrau")):
        mac[nome] = f((pr[k] - pr["t_min"]) / (pr["t_max"] - pr["t_min"]), 2)
    TRECHO = {"normal": "Normal", "subida": "Subida", "patamar": "Patamar", "degrau": "Degrau",
              "subito": "Subito", "deriva": "Deriva", "morto": "Morto"}
    for k, tt in TRECHO.items():
        mac[f"Ini{tt}"] = str(tr[k]["inicio"])
        mac[f"Fim{tt}"] = str(tr[k]["fim"] - 1)
        mac[f"N{tt}"] = str(tr[k]["amostras"])
    mac["MCSementeIni"] = "1000"
    mac["SPExec"] = "100"
    mac["CustoCapet"] = f(EC["custo_us"]["capet"], 1)
    mac["CustoCapetPF"] = f(EC["custo_us"]["capet_pf"], 1)

    # ---- varredura do reticulado
    n5 = {q["nome"]: q for q in VA["notaveis"]["0.5"]}
    n9 = {q["nome"]: q for q in VA["notaveis"]["0.9"]}
    mac["SwZVerticeTCinco"] = f(n5["vértice t"]["z"], 2)
    mac["SwZVerticeTNove"] = f(n9["vértice t"]["z"], 2)
    mac["SwZVcMenosCinco"] = f(n5["D_c = V_c − 0,02"]["z"], 2)
    mac["SwZVcMaisCinco"] = f(n5["D_c = V_c + 0,02"]["z"], 2)
    mac["SwZVcMenosNove"] = f(n9["D_c = V_c − 0,02"]["z"], 2)
    mac["SwZVcMaisNove"] = f(n9["D_c = V_c + 0,02"]["z"], 2)
    mac["SwZVctMenosCinco"] = f(n5["D_ct = V_ct − 0,02"]["z"], 3)
    mac["SwZVctMaisCinco"] = f(n5["D_ct = V_ct + 0,02"]["z"], 3)
    L5, L9 = VA["linhas"]["0.5"]["dc"], VA["linhas"]["0.9"]["dc"]
    mac["SwLinDct"] = f(L5["fixo"], 2)
    mac["SwLinPasso"] = f(L5["passo"], 2)
    mac["SwLinEstadosCinco"] = str(len(L5["estados_pa"]))
    mac["SwLinTrocasCinco"] = str(L5["trocas_pa"])
    mac["SwLinSaltoZPACinco"] = f(L5["salto_max_z_pa"], 2)
    mac["SwLinSaltoZCinco"] = f(L5["salto_max_z"], 3)
    mac["SwLinSaltoZNove"] = f(L9["salto_max_z"], 3)
    af = VA["adaptativo_vs_fixo"]
    for m, tag in (("0.5", "Cinco"), ("0.7", "Sete"), ("0.9", "Nove")):
        mac[f"SwAfMedia{tag}"] = f(af[m]["media"], 3)
        mac[f"SwAfMax{tag}"] = f(af[m]["max"], 3)
        mac[f"SwAfDom{tag}"] = pct(af[m]["dominante_comum"])

    # ---- série sintética: a execução da figura
    nor, sub, pat, deg, sbt, der, mor = (tr[k] for k in ("normal", "subida", "patamar", "degrau", "subito", "deriva", "morto"))
    SB = EC["subito"]
    mac["NorMadj"] = f(nor["m_aj_medio"], 2)
    mac["NorZ"] = f(nor["z_medio"], 2)
    mac["SubTrocas"] = str(sub["trocas_pa"])
    mac["SubSaltoZPA"] = f(sub["salto_max_z_pa"], 2)
    mac["SubSaltoZ"] = f(sub["salto_max_z"], 2)
    mac["SubAlarmesCusum"] = str(sub["alarmes_cusum"])
    est = pat["estados"]
    mac["PatPctT"] = pct(est.get("t", 0.0))
    mac["PatPctQtBot"] = pct(est.get("Qt→⊥", 0.0))
    mac["PatPctQtTop"] = pct(est.get("Qt→⊤", 0.0))
    mac["PatTrocas"] = str(pat["trocas_pa"])
    mac["PatTrocasDom"] = str(pat["trocas_dominante"])
    mac["PatPassoZPA"] = f(pat["passo_medio_z_pa"], 3)
    mac["PatPassoZ"] = f(pat["passo_medio_z"], 3)
    mac["PatRazao"] = inteiro(pat["passo_medio_z_pa"] / pat["passo_medio_z"])
    mac["PatZ"] = f(pat["z_medio"], 2)
    mac["PatSaltoZ"] = f(pat["salto_max_z"], 3)
    mac["PatDifZZzero"] = f(pat["dif_z_z0_media"], 3)
    mac["DegMadj"] = f(deg["m_aj_medio"], 2)
    mac["DegZ"] = f(deg["z_medio"], 2)
    mac["DegDifZZzero"] = f(deg["dif_z_z0_media"], 3)
    i0 = sbt["inicio"]
    s_antes, s0, s_troca, s329 = SER[i0 - 1], SER[i0], SER[SB["t_troca_pa"]], SER[329]
    mac["SbtDcAntes"] = f(s_antes["dc"], 2)
    mac["SbtDc"] = f(s0["dc"], 2)
    mac["SbtDct"] = f(s0["dct"], 2)
    mac["SbtMadjInicio"] = f(s0["m_aj"], 2)
    mac["SbtTTroca"] = str(SB["t_troca_pa"])
    mac["SbtTAntesTroca"] = str(SB["t_troca_pa"] - 1)
    mac["SbtMadjTroca"] = f(SB["m_aj_na_troca"], 3)
    mac["SbtZInicio"] = f(s0["z"], 2)
    mac["SbtPassoMaxZ"] = f(SB["passo_max_z"], 3)
    mac["SbtZEstavel"] = f(s329["z"], 2)
    mac["SbtTEstavel"] = "329"
    mac["SbtMadjEstavel"] = f(s329["m_aj"], 2)
    mac["SbtZzeroInicio"] = f(SB["z0_inicio"], 2)
    mac["SbtDifMax"] = f(max(abs(x["z"] - x["z0"]) for x in SER[sbt["inicio"]:sbt["fim"]]), 2)
    mac["SbtDifFim"] = f(abs(SB["z_fim"] - SB["z0_fim"]), 2)
    mac["SbtDcrAntes"] = f(SB["dcr_antes"], 2)
    mac["SbtDcrInicio"] = f(SB["dcr_inicio"], 2)
    mac["SbtDcrFim"] = f(SB["dcr_fim"], 2)
    mac["SbtFigIni"] = str(sbt["inicio"] - 8)
    mac["DerTrocas"] = str(der["trocas_pa"])
    mac["DerSaltoZPA"] = f(der["salto_max_z_pa"], 2)
    mac["DerZIni"] = f(sum(x["z"] for x in SER[der["inicio"]:der["inicio"] + 5]) / 5, 2)
    mac["DerZFim"] = f(sum(x["z"] for x in SER[der["fim"] - der["abstencoes"] - 5:der["fim"] - der["abstencoes"]]) / 5, 2)
    mac["DerPassoZ"] = f(der["passo_medio_z"], 3)
    mac["DerSaltoZ"] = f(der["salto_max_z"], 3)
    mac["DerAbst"] = str(der["abstencoes"])
    mac["MorZ"] = f(mor["z_medio"], 2)
    mct = EC["monte_carlo"]["trechos"]
    mac["MCPassoDcrMin"] = f(min(m["passo_medio_dcr"]["media"] for m in mct.values()), 3)
    mac["MCPassoDcrMax"] = f(max(m["passo_medio_dcr"]["media"] for m in mct.values()), 3)
    chaves_ic = ("trocas_pa", "trocas_pa_h3", "trocas_pa_h5", "trocas_dominante", "alarmes_cusum", "abstencoes")
    mac["MCIcMaxTrocas"] = f(max(m[k]["ic95"] for m in mct.values() for k in chaves_ic), 1)
    mac["MCIcMaxPasso"] = f(max(m[k]["ic95"] for m in mct.values() for k in ("passo_medio_z_pa", "passo_medio_z", "passo_medio_z0", "passo_medio_dcr", "passo_medio_dcr_ewma", "dif_z_z0_media")), 4)

    # ---- sensibilidade aos parâmetros (100 execuções)
    TAG = {("base", None): "Base", ("n_a", 5): "NaCinco", ("n_a", 20): "NaVinte", ("s_", 0.05): "SCincoC", ("s_", 0.2): "SVinte",
           ("ruido", 0.15): "RuidoQuinze", ("ruido", 0.6): "RuidoSessenta", ("alfa", 0.25): "AlfaVinteCinco",
           ("alfa", 0.5): "AlfaCinquenta", ("t_alta", 93.0): "TaltaNoventaTres", ("t_alta", 96.0): "TaltaNoventaSeis"}
    for q in EC["sensibilidade_parametros"]:
        tag = TAG[(q["parametro"], q["valor"])]
        mac[f"SP{tag}Trocas"] = f(q["patamar_trocas_pa"]["media"], 0)
        mac[f"SP{tag}TrocasHtres"] = f(q["patamar_trocas_pa_h3"]["media"], 1)
        mac[f"SP{tag}PassoZ"] = f(q["patamar_passo_z"]["media"], 3)
        mac[f"SP{tag}DifSubito"] = f(q["subito_dif_z_z0"]["media"], 3)
        mac[f"SP{tag}RespHtres"] = pct(q["atraso_pa_h3_fracao"])
        mac[f"SP{tag}AbstDeriva"] = f(q["deriva_abstencoes"]["media"], 1)

    # ---- Intel Lab
    rpr, rt, rda = CR["parametros"], CR["trechos"], CR["deriva_a"]
    mac["IntelMoteA"] = str(rpr["mote_a"])
    mac["IntelMoteB"] = str(rpr["mote_b"])
    mac["IntelTmin"] = inteiro(rpr["t_min"])
    mac["IntelTmax"] = inteiro(rpr["t_max"])
    mac["IntelBins"] = str(rpr["amostras"])
    mac["IntelCusumTotal"] = str(CR["total"].get("alarmes_cusum", "--"))
    mac["IntelDiaIni"] = rpr["inicio"][8:10]
    mac["IntelDiaFim"] = rpr["fim"][8:10]
    mac["IntelLimiarDeriva"] = inteiro(rpr["limiar_deriva"])
    mac["IntelPersistencia"] = str(rpr["persistencia"])
    RT = {"normal": "Normal", "aquecimento": "Aquec", "retorno": "Retorno", "deriva_a": "DerivaA", "saturado_a": "SatA", "deriva_b": "DerivaB"}
    for k, tt in RT.items():
        m = rt[k]
        mac[f"Intel{tt}Bins"] = str(m["amostras"])
        mac[f"Intel{tt}Trocas"] = str(m["trocas_pa"])
        mac[f"Intel{tt}TrocasHtres"] = str(m["trocas_pa_h3"])
        mac[f"Intel{tt}Cusum"] = str(m.get("alarmes_cusum", "--"))
        mac[f"Intel{tt}TrocasDom"] = str(m["trocas_dominante"])
        mac[f"Intel{tt}PassoZPA"] = f(m["passo_medio_z_pa"], 3)
        mac[f"Intel{tt}PassoZ"] = f(m["passo_medio_z"], 3)
        mac[f"Intel{tt}PassoDcr"] = f(m["passo_medio_dcr"], 3)
        mac[f"Intel{tt}SaltoZ"] = f(m["salto_max_z"], 2)
        mac[f"Intel{tt}SaltoZPA"] = f(m["salto_max_z_pa"], 2)
        mac[f"Intel{tt}Abst"] = str(m["abstencoes"])
        mac[f"Intel{tt}Madj"] = f(m["m_aj_medio"], 2)
        mac[f"Intel{tt}Z"] = f(m["z_medio"], 2)
        mac[f"Intel{tt}HoraIni"] = m["instante_inicio"][11:]
        mac[f"Intel{tt}DiaIni"] = m["instante_inicio"][8:10]
    rn, ra, rs = rt["normal"], rt["aquecimento"], rt["saturado_a"]
    mac["IntelNormalPctF"] = pct(rn["estados"].get("F", 0.0))
    mac["IntelNormalPctQFTop"] = pct(rn["estados"].get("QF→⊤", 0.0))
    mac["IntelNormalPctQFBot"] = pct(rn["estados"].get("QF→⊥", 0.0))
    mac["IntelAquecPctT"] = pct(ra["estados"].get("t", 0.0))
    mac["IntelSatAPctT"] = pct(rs["estados"].get("t", 0.0))
    mac["IntelRdaDctIni"] = f(rda["dct_inicio"], 2)
    mac["IntelRdaDctFim"] = f(rda["dct_fim"], 2)
    mac["IntelRdaBins"] = str(rda["bins_ate_abstencao"])
    mac["IntelRdaHoras"] = inteiro(rda["bins_ate_abstencao"] * 5 / 60)
    mac["IntelRdaTaFim"] = f(rda["ta_fim"], 1)
    mac["IntelRdaTbFim"] = f(rda["tb_fim"], 1)
    mac["IntelRdaZIni"] = f(rda["z_inicio"], 2)
    mac["IntelRdaZFim"] = f(rda["z_fim"], 2)
    mac["IntelRdaPassoMaxZ"] = f(rda["passo_max_z"], 3)
    mac["IntelRdaTrocas"] = str(rda["trocas_pa"])
    rampas = {(q["t_min"], q["t_max"]): q for q in CR["sensibilidade_rampa"]}
    mac["IntelRampaBaixaTrocas"] = str(rampas[(16.0, 28.0)]["normal_trocas_pa"])
    mac["IntelRampaAltaTrocas"] = str(rampas[(20.0, 32.0)]["normal_trocas_pa"])
    mac["IntelRampaLargaTrocas"] = str(rampas[(18.0, 34.0)]["normal_trocas_pa"])
    mac["IntelRampaBinsMin"] = str(min(q["bins_ate_abstencao"] for q in rampas.values()))
    mac["IntelRampaBinsMax"] = str(max(q["bins_ate_abstencao"] for q in rampas.values()))
    tot = CR["total"]
    mac["IntelTotTrocas"] = str(tot["trocas_pa"])
    mac["IntelTotAbst"] = str(tot["abstencoes"])

    linhas = ["% gerado por codigo/numeros_resultados_tex.py; não editar à mão"]
    for k, v in mac.items():
        linhas.append(f"\\newcommand{{\\nRes{k}}}{{{v}}}")
    (RAIZ / "manuscrito_q1" / "numeros_resultados.tex").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print(len(mac), "macros")


if __name__ == "__main__":
    main()
