# AI Social Agent: Public Opinion Mining and Anticipated Adoption Study

> Multi-platform opinion mining × PLS-SEM structural equation modeling — a complete pipeline from "what users say" to "why users adopt."
>
> **Status**: Under revision (R1)

[![GitHub](https://img.shields.io/badge/GitHub-AicbLab%2Fsocial--agent--elys-181717?logo=github)](https://github.com/AicbLab/social-agent-elys)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-Academic-blue)

---

## Overview

This project investigates public perception and anticipated adoption of **AI Social Agents (digital avatars / social proxies)** through a two-stage empirical study:

1. **Qualitative + Text Mining Stage**: Collected **28,888 raw comments** from five Chinese social media platforms (Bilibili, Weibo, Zhihu, Xiaohongshu, Douban). After cross-platform deduplication and relevance screening, 22,204 comments were preserved (retention rate 77.47%). A random sample of 10,000 comments was drawn, from which 6,756 documents remained after cleaning (length > 10 characters) and 3,921 valid documents remained after jieba segmentation with stopword removal (word count > 3); these entered LDA topic modeling (k = 10, C_v = 0.5478) to extract **antecedent constructs and thematic structures** of user concerns.
2. **Quantitative Modeling Stage**: Designed 5-point Likert scales based on identified antecedents, conducted focus group interviews (4 groups, 29 participants) and survey research, obtaining a final sample of **n = 671**. Used **PLS-SEM** (SmartPLS 3) to test the full path: Push + Enabler + Value + Concern → Anticipated Adoption Intensity.

### Key Results at a Glance

- **13 constructs passed reliability and validity checks** (Cronbach's α 0.849–0.939, CR 0.892–0.945)
- **HTMT discriminant validity confirmed** (all theoretically independent construct pairs < 0.85)
- **Anticipated Adoption Intensity R² = 0.533** (model explains ~53% of variance)
- Key paths: `Digital Self-Extension Credibility (β = 0.564)` + `Perceived Cognitive Benefit (β = 0.211)` → **Anticipated Adoption Intensity**
- AAI modeled as **formative construct** via PCA single-indicator method (usage intention, delegation extent, willingness to pay)

---

## Repository Structure

```text
social-agent-elys/
├── text-mining-data/                           # Raw data and intermediate outputs
│   ├── Bilibili.csv                            # Platform-specific comments
│   ├── Weibo.csv
│   ├── Zhihu.csv
│   ├── Xiaohongshu.csv
│   ├── Douban.csv
│   ├── LDA_*.csv                               # LDA model outputs and topic distributions
│   ├── LDA_NPMI_results.csv                    # NPMI coherence scores
│   ├── AI社交代理严格筛选评论.csv                 # Strictly filtered comments
│   ├── AI社交代理最终筛选评论.csv                 # Final filtered comments
│   ├── AI社交代理相关评论.csv                    # Relevance-screened comments
│   └── 所有评论.csv                              # All collected comments
│
├── survey_671_clean.csv                        # Cleaned survey data (n = 671, 77 variables)
├── PLS_outer_weights.csv                       # Authoritative SmartPLS outer weights
├── reproduce_models.py                         # PLS-SEM reconstruction and bootstrap analysis
├── sensitivity_results.csv                     # Main model and UI/DE/WTP sensitivity results
├── TSE_direct_sensitivity.csv                  # TSE direct-path sensitivity results
├── model_metadata.json                         # Model settings and point estimates
├── reference_verification.csv                  # Reference DOI and title verification
├── FIGURE.tif                                  # Research model diagram (Figure 1)
├── README.md
└── .gitignore
```

> **Note**: Documents in `*.docx`, `*.xlsx`, `*.pdf`, `*.pptx` and similar formats are excluded via `.gitignore`. TXT files are also excluded. Data and analysis outputs are distributed as CSV, JSON, or other open formats.

---

## Research Design

### Overall Pipeline

```mermaid
graph TB
    A[Multi-platform Comment Collection] --> B[Comment Filtering]
    B --> C[Word Frequency Analysis]
    B --> D[LDA Topic Modeling]
    C --> E[Antecedent Variable Identification]
    D --> F[Topic Structure Discovery]
    E --> G[Scale Item Design]
    F --> G
    G --> H[Focus Group Interviews]
    H --> I[Survey Research n=671]
    I --> J[PLS-SEM Model Testing]
    J --> K[Research Conclusions]
```

### Stage 1 — Text Mining

| Step | Output |
|---|---|
| 1. Multi-platform collection (Bilibili / Weibo / Zhihu / Xiaohongshu / Douban) | `text-mining-data/*.csv` (28,888 raw comments) |
| 2. Cross-platform deduplication + relevance screening | 22,204 valid comments retained (retention rate 77.47%) |
| 3. Random sampling (n = 10,000) + document cleaning | 6,756 documents retained (length > 10 characters); 3,921 valid documents retained after jieba segmentation and stopword removal (word count > 3) |
| 4. jieba segmentation + LDA topic modeling | **10 topics** identified (k = 10, C_v = 0.5478, mean NPMI = −0.122, range −0.346 to 0.057) |
| 5. Construct extraction | **11 antecedent constructs** from 3 relevant topics + 3 theory-derived outcome constructs |

### Stage 2 — Quantitative Modeling

- **Scale Design**: 14 latent constructs × 5 items each, 5-point Likert scale
- **Focus Groups**: 4 groups, 29 participants, 2×2 stratified design (high/low anxiety × high/low AI experience)
- **Sample**: Two channels (snowball + online survey platform), **n = 671** (after removing straight-lining and suspicious responses from initial n = 720)
- **Tool**: SmartPLS 3 (PLS-SEM, repeated-indicators approach for second-order reflective constructs)
- **AAI Operationalization**: Formative construct via PCA single-indicator method (3 PCA scores as formative indicators)

#### Core Constructs

| Category | Construct |
|---|---|
| Push | Social Anxiety (SA), Social Burden (SB) → **Social Pain Drive (SPD)** |
| Concern | Privacy Concern (PC), Need for Control (NFC), AI Risk Tolerance (ART), Delegation Ethics Awareness (DEA) → **Risk & Control Concern (RCC)** |
| Enabler | Tech Self-Efficacy (TSE) |
| Value | Human Touch Perception (HTP), Digital Self-Extension Credibility (DSC) |
| Mediator | Perceived Cognitive Benefit (PCB), Social Identity Risk (SIR) |
| DV (formative) | **Anticipated Adoption Intensity (AAI)** ← Usage Intention (UI), Delegation Extent (DE), Willingness to Pay (WTP) via PCA |

#### Key Path Coefficients (Bootstrap 5,000, n = 671)

| Path | β | t | p |
|---|---:|---:|---:|
| Digital Self-Extension Credibility → AAI | **0.564** | 20.184 | <0.001 |
| Perceived Cognitive Benefit → AAI | **0.211** | 7.391 | <0.001 |
| Risk & Control Concern → AAI (direct) | **0.130** | 3.107 | 0.002 |
| Social Identity Risk → AAI | **−0.113** | 3.085 | 0.002 |
| Social Pain Drive → AAI | **0.105** | 3.072 | 0.002 |
| Tech Self-Efficacy → DSC | **0.356** | 8.966 | <0.001 |
| Tech Self-Efficacy → PCB | **0.319** | 9.498 | <0.001 |
| Human Touch Perception → DSC | **0.357** | 8.649 | <0.001 |
| Risk & Control Concern → SIR | **0.634** | 25.608 | <0.001 |

---

## Key Findings

### Reliability and Validity (n = 671)

- **Cronbach's α**: 0.849–0.939 (all ≥ 0.70)
- **Composite Reliability (CR)**: 0.892–0.945 (all ≥ 0.70)
- **AVE**: All constructs ≥ 0.50 except RCC (0.464), which is below 0.50 due to the repeated indicators approach for second-order reflective constructs
- **HTMT**: All theoretically independent construct pairs < 0.85; threshold exceeded only for structurally expected high correlations between second-order and first-order sub-constructs
- **VIF**: Indicator VIF 1.522–2.995; inner VIF 1.014–2.020, no multicollinearity issues
- **CMB**: Harman's single-factor test (24.94% < 50%) and Full Collinearity Assessment (inner VIF 1.014–2.020, all < 3.3) indicate that CMB is not a serious threat

### Explanatory and Predictive Power

| Endogenous Variable | R² | Q²_predict (PLSpredict) |
|---|---:|---:|
| Digital Self-Extension Credibility | 0.384 | 0.230 |
| Perceived Cognitive Benefit | 0.102 | 0.062 |
| Social Identity Risk | 0.402 | 0.247 |
| **Anticipated Adoption Intensity** | **0.533** | 0.378 |

### Main Conclusions

1. **DSC + PCB are the dual engines of anticipated adoption**: Digital Self-Extension Credibility (β = 0.564) dominates as the strongest proximal driver, followed by Perceived Cognitive Benefit (β = 0.211).
2. **Risk concerns show a dual effect**: RCC inhibits adoption indirectly through Social Identity Risk (indirect β = −0.071, p = 0.003) but directly facilitates adoption (direct β = 0.130, p = 0.002), with a positive net total effect.
3. **Tech Self-Efficacy has direct and indirect effects**: The total indirect effect through DSC and PCB is significant. In a sensitivity model including the direct TSE → AAI path, the direct effect remains significant (β = 0.186, 95% CI [0.105, 0.268]).
4. **AAI as formative construct**: Usage intention, delegation extent, and willingness to pay captured as formative indicators via PCA, reflecting the multi-level nature of AI agent adoption.
5. **Outcome sensitivity**: DSC and PCB remain significant when UI, DE, and WTP are tested separately. RCC and SIR paths show outcome-specific patterns.
6. **Cross-channel robustness confirmed**: MGA-PLS showed all core structural path differences between snowball and panel channels were non-significant (p > 0.05).

---

## Environment and Reproduction

### Dependencies

```bash
pip install jieba gensim pandas numpy matplotlib scikit-learn
```

### Quantitative Modeling (Python reproduction)

- The script reads `survey_671_clean.csv` and `PLS_outer_weights.csv` from the repository root.
- Latent variables are reconstructed from authoritative SmartPLS outer weights; structural paths are estimated with OLS on latent scores.
- Main model and outcome-variable sensitivity analyses use 5,000 bootstrap resamples, seed 20261210, and percentile 95% confidence intervals.
- The TSE direct-path sensitivity model is reported separately in `TSE_direct_sensitivity.csv`.
- Run `python reproduce_models.py` after installing `numpy`, `pandas`, and `scipy`.

### SmartPLS 3 model configuration

- Configure 11 antecedent measurement constructs and 3 outcome variables. SPD and RCC are modeled as second-order reflective constructs using the repeated-indicators approach.
- AAI is a formative construct: PCA first principal component scores of UI/DE/WTP serve as three single indicators.
- Inner estimation uses path weighting; the Python analysis independently reproduces point estimates and bootstrap inference.

---

## Citation

```bibtex
@misc{social-agent-elys-2026,
  title         = {AI Social Agent: Public Opinion Mining and Anticipated Adoption Study},
  author        = {AicbLab},
  year          = {2026},
  publisher     = {GitHub},
  howpublished  = {\url{https://github.com/AicbLab/social-agent-elys}}
}
```

---

## Changelog

- **2026-12-15**: Valid-document criteria added to the text-mining data flow (22,204 screened → 10,000 random sample → 6,756 cleaned → 3,921 valid documents); README reliability/VIF values synced with the revised manuscript
- **2026-12-10**: Converted survey and filtered-comment data to CSV, removed all TXT files, added the Python reproduction script and bootstrap/sensitivity outputs, and updated model results to the final revised values.
- **2026-10-03**: R1 final revision: n = 671 (final cleaned sample), all path coefficients and R² updated from SmartPLS 3 exports, Figure 1 replaced with research model diagram, MGA threshold unified to p > 0.05, PLSpredict as sole predictive assessment, procedural R scripts removed from repository
- **2026-10-02**: R1 revision: data flow unified (28,888 raw → 28,663 deduplicated → 22,204 screened, retention 77.47%), AAI operationalized as formative via PCA single-indicator method, added MGA-PLS cross-channel validation
- **2026-06-07**: Re-initialized repository with `github/` folder as root; removed legacy analysis scripts; added LDA NPMI coherence results
- **2026-05-15**: Completed PLS-SEM model estimation (n = 797); added path diagrams; updated `.gitignore`
- **2026-04-21**: Migrated to `social-agent-elys` repository; restructured project layout
- **2026-04-20**: Completed multi-variant LDA analysis and strict filtering; word-frequency and antecedent identification

---

## License

This project is intended for academic research purposes only.

## Contributing

Contributions via Issues or Pull Requests are welcome.

---

**Maintainer**: AicbLab  
**Repository**: <https://github.com/AicbLab/social-agent-elys>  
**Last Updated**: 2026-12-15 (CSV-only data distribution)
