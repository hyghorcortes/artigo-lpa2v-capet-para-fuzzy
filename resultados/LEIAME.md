# Resultados

Uma subpasta por experimento, com o nome do script que a gera. Os arquivos `*.json` com nome igual ao do script
trazem os números agregados citados no texto e nas tabelas; os `serie*.json` trazem as séries amostra a amostra
que dão origem às figuras do artigo. Todos são regenerados pelos scripts de `codigo/experimentos/` (ordem no README da raiz).

| Pasta | Script | Arquivos | Onde entra no artigo |
|---|---|---|---|
| `varredura/` | `codigo/experimentos/varredura.py` | `varredura.json` | Propriedades 1 a 4, lema de cobertura, Seção 4.1, Figura 2 |
| `estudo_caso/` | `codigo/experimentos/estudo_caso.py` | `estudo_caso.json`, `serie.json` | Seção 4.2, Tabelas 2, 3, 5 e 6, Figuras 3 e 4 |
| `caso_real/` | `codigo/experimentos/caso_real.py` | `caso_real.json`, `serie_real.json` | Seção 4.3, Tabela 4, Figura 5 |
| `caso_gas/` | `codigo/experimentos/caso_gas.py` | `caso_gas.json`, `serie_gas.json` | Apêndice A.3, Tabelas 7 e 8, Figura 6 |
| `rede_nos/` | `codigo/experimentos/rede_nos.py` | `rede_nos.json`, `serie_rede.json` | Apêndice A.4, Tabela 9, Figura 7 |
| `saida_2d/` | `codigo/experimentos/saida_2d.py` | `saida_2d.json`, `serie_espelhada.json` | componente |Z_ct| da Tabela 8 e da Figura 6c |

As sementes estão fixadas no código (série de referência: 7; Monte Carlo: 1000 a 1499), de modo que uma nova
execução reproduz os mesmos números. Só o campo `custo_us` de `estudo_caso.json` (tempo por anotação, em μs) varia
de uma máquina para outra.
