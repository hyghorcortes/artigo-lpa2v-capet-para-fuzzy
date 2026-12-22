# Artigo: CAPET com Para-Fuzzy (LPA2v) – Unisanta Science and Technology

Novo artigo que une o Analisador Paraconsistente Cúbico com Filtro de Evidência e Análise Temporal (CAPET/CPAet) ao método Para-Fuzzy (Lógica Paraconsistente Anotada com anotação de dois valores, LPA2v, combinada com lógica fuzzy), para submissão à revista **Unisanta Science and Technology** (ISSN 2317-1316, https://periodicos.unisanta.br/SAT), do grupo do Prof. João Inácio da Silva Filho.

**Autor:** Hyghor Miranda Côrtes

## A definir pelo autor

- Título, contribuição central e estudo de caso.
- Coautores e afiliações.
- O que exatamente é o "Para-Fuzzy" neste artigo (método, referência de origem e código).

## Trabalhos de origem

- H. M. Côrtes, P. E. Santos, J. I. da Silva Filho. *Cubic Paraconsistent Analysers with Evidence Filter and Temporal Analysis*. **Expert Systems with Applications**, 230, 120536, 2023.
- H. M. Côrtes. *Cubo analisador paraconsistente com filtro de evidências e análise temporal*. Tese de doutorado, Centro Universitário FEI, 2023.
- Para-Fuzzy: referência a definir.

## Material reaproveitado (copiado do repositório `~/artigo-lpa2v-para-extrator-capet`)

- `codigo/cpaet.py`: implementação do CAPET (origem: biblioteca LPA2v em `~/MATLAB/103 - BIBLIOTECAS/01 - LPA2V/src/lpa2v/algorithms/cpaet.py`).
- `codigo/docx_unisanta.py` e `codigo/gera_modelo.py`: leiaute Word da revista (medido nos artigos do v. 15, n. 1, 2026; a revista não publica template).
- `manuscrito/modelo/Modelo_Unisanta_SAT.docx`: modelo em branco nesse leiaute.
- Regras conhecidas da revista: português ou inglês, título e resumo também em inglês, até 12 páginas, referências numeradas entre colchetes na ordem de citação, avaliação duplo-cega.

## Estrutura

- `codigo/`: scripts que geram resultados, figuras e o manuscrito.
- `manuscrito/`: docx/pdf do artigo, `figuras/` e `modelo/`.
- `referencias/`: bibliografia; `origem/` guarda os PDFs de origem (fora do git).
- `resultados/`: saídas numéricas (json/csv).

## Situação

- 22/12/2026: repositório criado a pedido do autor ("nova pasta no WSL para artigo para UNISANTA de CAPET Para-Fuzzy").
