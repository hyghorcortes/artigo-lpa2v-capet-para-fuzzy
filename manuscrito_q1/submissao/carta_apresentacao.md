# Cover letter (rascunho; preencher os campos entre colchetes)

[Date]

Editor-in-Chief
Expert Systems with Applications

Dear Editor,

Please consider the enclosed manuscript, "Cubic paraconsistent analysers with a Para-Fuzzy decision stage: continuous, contradiction-aware readout of redundant sensor evidence", for publication in Expert Systems with Applications as a full-length article.

The paper addresses a practical weakness of threshold-based decisions on redundant sensors: the discrete state of a para-analyser chatters when the evidence sits on a boundary, and it cannot say whether a small difference means agreement or missing information. Building on the Cubic Paraconsistent Analyser with Evidence Filter and Temporal Analysis (CAPet), published in this journal in 2023, we replace its para-analyser by a Para-Fuzzy block whose control values follow the quality of the evidence. The resulting CAPet-PF node keeps the evidence filter, the abstention rule and the resulting degree of evidence of the CAPet and returns a continuous, contradiction-aware readout.

The contributions are: (1) the node, a coverage lemma and four properties (reduction, antisymmetry, continuity, agreement with the discrete state); (2) a proof that the cyclic output scale of the Para-Fuzzy method has a seam on the inconsistent side, and a two-dimensional readout that removes it; (3) a controlled comparison against six baselines (para-analyser with and without hysteresis, resulting degree of evidence, EWMA, CUSUM, fixed Para-Fuzzy) over [500] Monte Carlo runs and on two public data sets with real sensor faults, the Intel Lab motes and the UCI gas sensor array drift set, where the contradiction component ranks drifting exposures with AUC [0.86] against [0.81] for the raw contradiction and [0.77] for CUSUM; (4) a network of three nodes that localises a drifting sensor and exposes a double failure with false agreement.

The work fits the scope of Expert Systems with Applications in intelligent monitoring and decision support, and continues a line of work on paraconsistent annotated logic published in the journal [refs. eswa2022, cortes2023]. All code and data needed to reproduce every number, table and figure are public [GitHub URL; Zenodo DOI].

A 12-page preliminary version in Portuguese, restricted to the definition of the node, its properties, the lattice sweep, one synthetic series and one pair of Intel Lab motes, was submitted to Unisanta Science and Technology, a non-indexed regional journal; the present manuscript was written anew in English and adds the related work, the seam proof and two-dimensional readout, the CUSUM/EWMA baselines with confidence intervals, the gas sensor case, the network of nodes and the limitations analysis. The manuscript is not under consideration elsewhere. [Generative AI (Claude Code) was used to write code, draft text and check references under the author's direction, as declared in the manuscript.]

Suggested reviewers are listed in the submission system. [Declare competing interests, funding, CRediT.]

Yours sincerely,

[Hyghor Miranda Côrtes]
[Affiliation, address, e-mail, ORCID]
[Co-authors, if any]
