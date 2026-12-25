"""Macros LaTeX com os números do manuscrito estendido, a partir de resultados/*.json.

Uso (na raiz): python3 codigo/numeros_tex.py  ->  manuscrito_q1/numeros.tex
Cada macro é \\newcommand{\\nNome}{valor}; o texto do manuscrito nunca traz número digitado à mão.
Cobre saida_2d.json (saída bidimensional), rede_nos.json (rede de nós) e caso_gas.json (sensores de gás).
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
    return t.replace("-", "\\ensuremath{-}", 1) if t.startswith("-") else t   # sinal de menos em texto e em matemática      # evita o "-0,00"


def macros_gas(m):
    """Macros do segundo caso real (sensores de gás), de resultados/caso_gas.json."""
    r = json.loads((R / "caso_gas.json").read_text(encoding="utf-8"))
    P = r["parametros"]
    m["GasAmostras"] = str(P["amostras"])
    m["GasParA"], m["GasParB"] = P["par"][0].upper(), P["par"][1].upper()
    m["GasRmseCalA"] = f(P["calibracao"]["a"]["rmse_calibracao"])
    m["GasRmseCalB"] = f(P["calibracao"]["b"]["rmse_calibracao"])
    nomes = {1: "Um", 2: "Dois", 3: "Tres", 4: "Quatro", 5: "Cinco", 6: "Seis", 7: "Sete", 8: "Oito", 9: "Nove", 10: "Dez"}
    for k, L in r["lotes"].items():
        n = nomes[int(k)]
        m[f"GasN{n}"] = str(L["amostras"])
        m[f"GasMeses{n}"] = L["meses"].replace("–", "--")
        m[f"GasEamA{n}"] = f(L["eam_a"]); m[f"GasEamB{n}"] = f(L["eam_b"])
        m[f"GasEamMedia{n}"] = f(L["eam_media"]); m[f"GasEamMuER{n}"] = f(L["eam_mu_er"])
        m[f"GasAbst{n}"] = pct(L["fracao_abstencao"]); m[f"GasDct{n}"] = f(L["dct_medio"])
        m[f"GasDctAbs{n}"] = f(L["dct_abs_medio"]); m[f"GasZct{n}"] = f(L["zct_medio"]); m[f"GasR{n}"] = f(L["r_medio"])
        m[f"GasDesloca{n}"] = pct(L["fracao_z_desloca"])
    Rr = r["resumo"]
    m["GasEamMediaIni"] = f(Rr["lote_1"]["eam_media"]); m["GasEamMediaFim"] = f(Rr["lotes_6_10"]["eam_media"])
    m["GasEamMuERFim"] = f(Rr["lotes_6_10"]["eam_mu_er"]); m["GasEamAFim"] = f(Rr["lotes_6_10"]["eam_a"]); m["GasEamBFim"] = f(Rr["lotes_6_10"]["eam_b"])
    m["GasAbstFim"] = pct(Rr["lotes_6_10"]["fracao_abstencao"]); m["GasDctAbsIni"] = f(Rr["lote_1"]["dct_abs_medio"], 3)
    m["GasDctAbsFim"] = f(Rr["lotes_6_10"]["dct_abs_medio"]); m["GasNFim"] = str(Rr["lotes_6_10"]["amostras"])
    m["GasTrocasPA"] = str(Rr["total"]["trocas_pa"]); m["GasTrocasDom"] = str(Rr["total"]["trocas_dominante"])
    for t, d in r["deteccao"].items():
        tt = {"0.15": "Quinze", "0.2": "Vinte", "0.3": "Trinta"}[t]
        m[f"GasFalha{tt}"] = pct(d["fracao_falha"])
        m[f"GasAucDct{tt}"] = f(d["auc"]["dct_abs"]); m[f"GasAucEwma{tt}"] = f(d["auc"]["dct_abs_ewma"]); m[f"GasAucZct{tt}"] = f(d["auc"]["zct_abs"]); m[f"GasAucCusum{tt}"] = f(d["auc"]["dct_cusum"])
        for op, oo in (("abstencao", "Abst"), ("dct_fixo_0_5", "Fixo"), ("dct_oraculo", "Oraculo"), ("zct_oraculo", "OraculoZct")):
            o = d["operacao"][op]
            m[f"GasPrec{oo}{tt}"] = f(o["precisao"]); m[f"GasRev{oo}{tt}"] = f(o["revocacao"]); m[f"GasFum{oo}{tt}"] = f(o["f1"])
            m[f"GasAlarme{oo}{tt}"] = pct(o["taxa_alarme"])
            if "limiar" in o:
                m[f"GasLimiar{oo}{tt}"] = f(o["limiar"])
        for k, L in d["por_lote"].items():
            n = nomes[int(k)]
            m[f"GasFalha{n}{tt}"] = pct(L["fracao_falha"]); m[f"GasComum{n}{tt}"] = pct(L["falha_comum"])
    # sensibilidade: pares
    homog = [q for q in r["sensibilidade_pares"] if not q["heterogeneo"]]
    het = [q for q in r["sensibilidade_pares"] if q["heterogeneo"]]
    m["GasNParesHomog"] = str(len(homog)); m["GasNParesHet"] = str(len(het))
    m["GasAucZctMelhor"] = str(sum(1 for q in r["sensibilidade_pares"] if q["auc_zct"] > q["auc_dct"]))
    m["GasNPares"] = str(len(r["sensibilidade_pares"]))
    m["GasAucDctMin"] = f(min(q["auc_dct"] for q in homog)); m["GasAucDctMax"] = f(max(q["auc_dct"] for q in homog))
    m["GasAucZctMin"] = f(min(q["auc_zct"] for q in homog)); m["GasAucZctMax"] = f(max(q["auc_zct"] for q in homog))
    m["GasHetDctAbsFimMin"] = f(min(q["dct_abs_fim"] for q in het)); m["GasHetDctAbsFimMax"] = f(max(q["dct_abs_fim"] for q in het))
    m["GasHetAbstFimMin"] = pct(min(q["abstencao_fim"] for q in het)); m["GasHetAbstFimMax"] = pct(max(q["abstencao_fim"] for q in het))
    m["GasHetFalhaMin"] = pct(min(q["fracao_falha"] for q in het)); m["GasHetFalhaMax"] = pct(max(q["fracao_falha"] for q in het))
    m["GasHomogAbstFimMax"] = pct(max(q["abstencao_fim"] for q in homog))


def macros_sint(mac):
    """Estudo sintético (estudo_caso.json): Monte Carlo com média, desvio-padrão e IC 95 %, CUSUM e atrasos no súbito."""
    e = json.loads((RAIZ / "resultados" / "estudo_caso.json").read_text(encoding="utf-8"))
    mc = e["monte_carlo"]
    mac["SintExec"] = str(mc["execucoes"])
    CH = {"trocas_pa": ("TrocasPA", 1), "trocas_pa_h3": ("TrocasPAHtres", 1), "trocas_pa_h5": ("TrocasPAHcinco", 1),
          "trocas_dominante": ("TrocasDom", 1), "alarmes_cusum": ("AlarmesCusum", 1), "abstencoes": ("Abst", 1),
          "passo_medio_z_pa": ("PassoZPA", 3), "passo_medio_z": ("PassoZ", 3), "passo_medio_z0": ("PassoZzero", 3),
          "passo_medio_dcr": ("PassoDcr", 3), "passo_medio_dcr_ewma": ("PassoEwma", 3), "dif_z_z0_media": ("DifZZzero", 3)}
    for t, d in mc["trechos"].items():
        tt = t.capitalize()
        for k, (nome, dec) in CH.items():
            mac[f"Sint{nome}{tt}"] = f(d[k]["media"], dec)
            mac[f"Sint{nome}Dp{tt}"] = f(d[k]["dp"], dec)
            mac[f"Sint{nome}Ic{tt}"] = f(d[k]["ic95"], dec)
    for k, nome in (("pa", "PA"), ("z", "Z"), ("dcr", "Dcr"), ("dcr_ewma", "Ewma"), ("cusum", "Cusum"), ("pa_h3", "PAHtres"), ("pa_h5", "PAHcinco")):
        a = mc["atrasos_subito"][k]
        mac[f"SintResp{nome}"] = pct(a["fracao_com_resposta"], 0)
        mac[f"SintAtraso{nome}"] = f(a["atraso_medio"], 1)
        mac[f"SintAtrasoMax{nome}"] = str(a["atraso_max"]) if a["atraso_max"] is not None else "--"
    tot = e["total"]
    for k, (nome, dec) in CH.items():
        if k in tot:
            mac[f"SintTot{nome}"] = f(tot[k], dec)
    mac["SintTotAmostras"] = str(tot["amostras"])
    mac["SintCustoCapet"] = f(e["custo_us"]["capet"], 1)
    mac["SintCustoCapetPF"] = f(e["custo_us"]["capet_pf"], 1)
    for t, d in e["trechos"].items():
        mac[f"SintUm{CH['alarmes_cusum'][0]}{t.capitalize()}"] = str(d["alarmes_cusum"])
        mac[f"SintUm{CH['trocas_pa'][0]}{t.capitalize()}"] = str(d["trocas_pa"])


def main():
    s2 = json.loads((R / "saida_2d.json").read_text(encoding="utf-8"))
    mac = {}
    for m in ("0.5", "0.7", "0.9"):
        tag = {"0.5": "Cinco", "0.7": "Sete", "0.9": "Nove"}[m]
        a = s2["malha"][m]
        mac[f"DeslocInf{tag}"] = pct(a["inferior"]["fracao_z_desloca_meio_estado"])
        mac[f"DeslocInfUm{tag}"] = pct(a["inferior"]["fracao_z_desloca_um_estado"])
        mac[f"DeslocSup{tag}"] = pct(a["superior"]["fracao_z_desloca_meio_estado"])
        mac[f"DistPAZInf{tag}"] = f(a["inferior"]["dist_pa_z"], 3)
        mac[f"DistPAZcircInf{tag}"] = f(a["inferior"]["dist_pa_z_circ"], 3)
        mac[f"DistPAZSup{tag}"] = f(a["superior"]["dist_pa_z"], 3)
        mac[f"DistPAZcircSup{tag}"] = f(a["superior"]["dist_pa_z_circ"], 3)
        mac[f"LipVetor{tag}"] = f(a["lipschitz"]["vetor"], 1)
        mac[f"LipZ{tag}"] = f(a["lipschitz"]["z"], 1)
        mac[f"RMin{tag}"] = f(a["inferior"]["r_min"] if a["inferior"]["r_min"] < a["superior"]["r_min"] else a["superior"]["r_min"], 2)
        mac[f"RMax{tag}"] = f(a["r"]["max"], 3)
        mac[f"SimMax{tag}"] = f"{max(a['simetrias_desvio_max'].values()):.0e}".replace("e-", "\\times 10^{-").replace("e+", "\\times 10^{") + "}"
    lo = min(s2["malha"][m]["inferior"]["fracao_z_desloca_meio_estado"] for m in ("0.5", "0.7", "0.9"))
    hi = max(s2["malha"][m]["inferior"]["fracao_z_desloca_meio_estado"] for m in ("0.5", "0.7", "0.9"))
    mac["DeslocInfFaixa"] = f"{100 * lo:.0f}\\% to {100 * hi:.0f}\\%"
    c = s2["costura"]
    mac["ZctEixoBot"] = f(c["eixo_dc_zero"][0]["zct"], 3)
    tr = c["travessia_dct_m03"]
    mac["TravZExtremo"] = f(tr[-1]["z"], 2)
    mac["TravZctMin"] = f(min(q["zct"] for q in tr), 2)
    mac["TravZctMax"] = f(max(q["zct"] for q in tr), 2)
    for nome, chave in (("sintetico", "Sint"), ("espelhado", "Esp"), ("intel", "Intel")):
        for t, d in s2["series"][nome].items():
            tt = t.replace("_", "").capitalize()
            mac[f"Desl{chave}{tt}"] = pct(d["fracao_z_desloca_meio_estado"], 1)
            mac[f"R{chave}{tt}"] = f(d["r_medio"], 2)
            mac[f"Zct{chave}{tt}"] = f(d["zct_medio"], 2)
            mac[f"Z{chave}{tt}"] = f(d["z_medio"], 2)
            mac[f"SaltoZ{chave}{tt}"] = f(d["salto_max_z_linear"], 2)
            mac[f"SaltoV{chave}{tt}"] = f(d["salto_max_vetor"], 2)
    mc = s2["monte_carlo"]
    mac["MCExec"] = str(mc["sintetico"]["execucoes"])
    for nome, chave in (("sintetico", "Sint"), ("espelhado", "Esp")):
        for t, d in mc[nome]["trechos"].items():
            tt = t.capitalize()
            mac[f"MCDesl{chave}{tt}"] = pct(d["fracao_z_desloca_meio_estado"]["media"], 1)
            mac[f"MCDeslDp{chave}{tt}"] = pct(d["fracao_z_desloca_meio_estado"]["dp"], 1)
            mac[f"MCR{chave}{tt}"] = f(d["r_medio"]["media"], 3)
            mac[f"MCRDp{chave}{tt}"] = f(d["r_medio"]["dp"], 3)
            mac[f"MCZct{chave}{tt}"] = f(d["zct_medio"]["media"], 2)
            mac[f"MCZctDp{chave}{tt}"] = f(d["zct_medio"]["dp"], 2)
            mac[f"MCDeslIc{chave}{tt}"] = pct(d["fracao_z_desloca_meio_estado"]["ic95"], 1)
            mac[f"MCRIc{chave}{tt}"] = f(d["r_medio"]["ic95"], 3)
            mac[f"MCZctIc{chave}{tt}"] = f(d["zct_medio"]["ic95"], 2)
    ics = [d for nome in ("sintetico", "espelhado") for d in mc[nome]["trechos"].values()]
    mac["MCIcMaxDesl"] = pct(max(d["fracao_z_desloca_meio_estado"]["ic95"] for d in ics), 1)
    mac["MCIcMaxR"] = f(max(d["r_medio"]["ic95"] for d in ics), 3)
    mac["MCIcMaxZct"] = f(max(d["zct_medio"]["ic95"] for d in ics), 3)
    macros_sint(mac)
    # ---- rede de nós (E4): rede_nos.json
    rn = json.loads((R / "rede_nos.json").read_text(encoding="utf-8"))
    FASE = {"3 sãos": "Saos", "A deriva": "ADer", "A saturado": "ASat", "C deriva": "CDer", "C saturado": "CSat",
            "B deriva": "BDer", "todos saturados": "Todos"}
    def hm(bins):
        h, m = divmod(bins * 5, 60)
        return f"\\SI{{{h}}}{{h}}\\,\\SI{{{m:02d}}}{{min}}" if m else f"\\SI{{{h}}}{{h}}"
    mac["RedeAmostras"] = str(rn["parametros"]["amostras"])
    for x, e in rn["eventos"].items():
        mac[f"RedeDeriva{x}"] = e["instante_deriva"][5:].replace("-", "/").replace(" ", "\\,")
        mac[f"RedeSat{x}"] = e["instante_saturacao"][5:].replace("-", "/").replace(" ", "\\,")
        mac[f"RedeDerivaBin{x}"] = str(e["deriva"])
    for c, tag in (("inconsistente", "Inc"), ("indeterminada", "Ind")):
        t = rn["obj_total"][c]
        mac[f"RedeTrocas{tag}"] = str(t["trocas_pa"])
        mac[f"RedePassoZPA{tag}"] = f(t["passo_medio_z_pa"], 3)
        mac[f"RedePassoZ{tag}"] = f(t["passo_medio_z"], 3)
        mac[f"RedeSaltoZPA{tag}"] = f(t["salto_max_z_pa"], 2)
        mac[f"RedeSaltoZ{tag}"] = f(t["salto_max_z"], 2)
        mac[f"RedeSaltoVetor{tag}"] = f(t["salto_max_vetor"], 2)
        mac[f"RedeAbst{tag}"] = str(t["abstencoes"])
        for fase, m in rn["obj"][c].items():
            ft = FASE[fase]
            mac[f"RedeTrocas{tag}{ft}"] = str(m["trocas_pa"])
            mac[f"RedePassoZPA{tag}{ft}"] = f(m["passo_medio_z_pa"], 3)
            mac[f"RedePassoZ{tag}{ft}"] = f(m["passo_medio_z"], 3)
            mac[f"RedeAbst{tag}{ft}"] = pct(m["abstencoes"] / m["amostras"])
            mac[f"RedeMuER{tag}{ft}"] = f(m["mu_er_medio"], 2)
            mac[f"RedeZ{tag}{ft}"] = f(m["z_medio"], 2)
            mac[f"RedeDct{tag}{ft}"] = f(m["dct_medio"], 2)
            mac[f"RedeR{tag}{ft}"] = f(m["r_medio"], 2)
            dom = next(iter(m["estados"]))
            mac[f"RedeEstado{tag}{ft}"] = dom.replace("→", "\\to ").replace("⊤", "\\top").replace("⊥", "\\bot")
            mac[f"RedeEstadoPct{tag}{ft}"] = pct(m["estados"][dom])
    for fase, m in rn["pares"].items():
        ft = FASE[fase]
        mac[f"RedeAmostras{ft}"] = str(rn["obj"]["inconsistente"][fase]["amostras"])
        for par, v in m.items():
            mac[f"RedeParAbst{par}{ft}"] = pct(v["abstencoes"])
            mac[f"RedeParT{par}{ft}"] = pct(v["t_fracao"])
    for fase, m in rn["diagnostico"].items():
        ft = FASE[fase]
        for x, v in m.items():
            mac[f"RedeBand{x}{ft}"] = pct(v["fracao_bandeira"])
    at = rn["atrasos"]["inconsistente"]
    for x, v in at.items():
        for k, kk in (("bins_ate_bandeira", "Band"), ("bins_ate_suspeicao", "Susp"), ("bins_ate_abst_obj", "AbstObj"),
                      ("bins_ate_abst_par", "AbstPar")):
            if v[k] is not None:
                mac[f"RedeAtraso{kk}{x}"] = str(v[k])
                mac[f"RedeAtraso{kk}{x}Hor"] = hm(v[k])
        mac[f"RedeBandCerta{x}"] = pct(v["bandeira_correta"])
        mac[f"RedeBandErrada{x}"] = pct(v["bandeira_errada"])
        mac[f"RedeSuspeito{x}"] = v["sensor_mais_suspeito"]
    fa = rn["falso_acordo"]
    mac["RedeFAAmostras"] = str(fa["amostras"])
    mac["RedeFAPar"] = fa["par_dos_falhos"]
    mac["RedeFAUltimo"] = fa["ultimo_sao"]
    mac["RedeFAParT"] = pct(fa["par_falhos_t"])
    mac["RedeFAParMuER"] = f(fa["par_falhos_mu_er"], 2)
    mac["RedeFAObjAbst"] = pct(fa["obj_inconsistente_abst"])
    mac["RedeFAObjT"] = pct(fa["obj_inconsistente_t"])
    mac["RedeFAObjDct"] = f(fa["obj_inconsistente_dct"], 2)
    mac["RedeFABandUltimo"] = pct(fa["bandeira_ultimo_sao"])
    mac["RedeFABandFalhos"] = pct(fa["bandeira_falhos"])
    mac["RedeTodosAmostras"] = str(fa["todos_saturados"]["amostras"])
    mac["RedeTodosT"] = pct(fa["todos_saturados"]["obj_inconsistente_t"])
    # caso de dois motes (Unisanta), para comparação
    cr = json.loads((R / "caso_real.json").read_text(encoding="utf-8"))
    da = cr["deriva_a"]
    mac["DoisMotesBinsAbst"] = str(da["bins_ate_abstencao"]) if "bins_ate_abstencao" in da else str(da.get("bins", ""))
    mac["DoisMotesDerivaBT"] = pct(cr["trechos"]["deriva_b"]["estados"].get("t", 0.0))
    macros_gas(mac)
    linhas = ["% gerado por codigo/numeros_tex.py; não editar à mão"]
    for k, v in mac.items():
        assert k.isalpha(), k
        linhas.append(f"\\newcommand{{\\n{k}}}{{{v}}}")
    (RAIZ / "manuscrito_q1" / "numeros.tex").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print(len(mac), "macros")


if __name__ == "__main__":
    main()
