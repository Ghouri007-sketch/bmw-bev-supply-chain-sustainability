# Public source register and reproduction notes

[SYNTHETIC] This independent teaching case uses public reporting, course references and hypothetical operations. The reporting cut-off is 19 December 2026. Scenario results are neither BMW performance measures nor a customs declaration.

## Evidence map

[DISCLOSED] The [technical report](report/case_study_report.md) links individual claims to [input records](data/assumptions_lock.csv), with the header counted as row 1. The source column contains page locators, legal instruments and URLs. The identifiers below retain the original inventory numbering. Only cited titles are listed. No course extracts, rosters or slide images are distributed.

| ID | Source reference |
|---|---|
| 1 | `Natural resource managment/01_NaturalResources_Neuburg_Hutner.pdf` |
| 5 | `Natural resource managment/04_NaturalResources_Neuburg_Hutner.pdf` |
| 10 | `Natural resource managment/07_EU-DeepDive.pdf` |
| 13 | `Natural resource managment/Combined SCM.pdf` |
| 14 | `Natural resource managment/EC (2020) CRMs_for_Strategic_Technologies_and_Sectors_in_the_EU.pdf` |
| 17 | `Natural resource managment/Modulbeschreibung NRM  SCS.pdf` |
| 20 | `Natural resource managment/NRM combined.pdf` |
| 24 | `Natural resource managment/WS2025_Supply_Chain_Sustainability_S01.pdf` |
| 25 | `Natural resource managment/WS2025_Supply_Chain_Sustainability_S02.pdf` |
| 26 | `Natural resource managment/WS2025_Supply_Chain_Sustainability_S03.pdf` |
| 27 | `Natural resource managment/WS2025_Supply_Chain_Sustainability_S04.pdf` |
| 28 | `Natural resource managment/WS2025_Supply_Chain_Sustainability_S05.pdf` |

## Evidence navigation

[DISCLOSED] W1 · ID 24 pp. 14, 16–18 Chopra and Meindl and Porter, pp. 21–25 upstream network and Ivanov structures, pp. 26–29 landed cost and Fleischmann planning, pp. 32–33 transparency, pp. 38–42 decoupling.

[DISCLOSED] W2 · ID 24 pp. 43–49 Lee, Padmanabhan and Whang, ripple, tail and overlay, pp. 51–57 Lund and Ivanov. ID 25 pp. 2–3 Toyota and P&G. ID 26 p. 50 Panama, Suez, Malacca and Bab el-Mandeb. [SYNTHETIC] Absorptive, adaptive and restorative grouping is a case overlay on resistance and recovery.

[DISCLOSED] W3 · ID 1 pp. 29–32 ore and impact evidence. ID 20 p. 95 water categories. ID 10 pp. 4–7 EU strategy and boundaries. ID 5 p. 19 exact evaluation axes. ID 14 pp. 19–20, 35–36 historical stages and pp. 87–88, 92, 95 scenario definitions and tables.

[DISCLOSED] W4 · ID 25 pp. 20–29 governance and standards. [VERIFY ONLINE] No complete numeric CRMA benchmark set located in lecture text. Use verified Article 5 rows in CSV. No lecture establishes 2026 filing obligations.

[DISCLOSED] W5 · ID 26 pp. 19–20 Nuss returns, pp. 21–22 cradle-to-X gates, pp. 24–28 location model, pp. 29–33 Heinen and utility, pp. 39–53 freight, pp. 54–64 decarbonisation and intralogistics. ID 28 p. 22 maturity. ID 17 pp. 1–2 module scope.

## Public reading

[DISCLOSED] BMW Group Report 2025 covers the [recycled content target](https://www.bmwgroup.com/en/report/2025/downloads/BMW-Group-Report-2025-en.pdf#page=146), [worldwide baseline](https://www.bmwgroup.com/en/report/2025/downloads/BMW-Group-Report-2025-en.pdf#page=149), [Munich end-of-life recycling](https://www.bmwgroup.com/en/report/2025/downloads/BMW-Group-Report-2025-en.pdf#page=152) and [production waste](https://www.bmwgroup.com/en/report/2025/downloads/BMW-Group-Report-2025-en.pdf#page=154).

[LITERATURE] Public background for the material, planning and disruption sections follows. The report retains the specific teaching-page references used for lecture benchmarks.

- European Commission (2020), [Critical raw materials for strategic technologies and sectors in the EU](https://op.europa.eu/en/publication-detail/-/publication/8e167f11-077c-11eb-a511-01aa75ed71a1). Annex 2, pp. 92 and 95.
- Lee, Padmanabhan and Whang (1997), [Information Distortion in a Supply Chain — The Bullwhip Effect](https://pubsonline.informs.org/doi/10.1287/mnsc.43.4.546).
- Lund et al. (2020), [Risk, resilience, and rebalancing in global value chains](https://www.mckinsey.com/capabilities/operations/our-insights/risk-resilience-and-rebalancing-in-global-value-chains).
- Sonter et al. (2020), [Renewable energy production will exacerbate mining threats to biodiversity](https://www.nature.com/articles/s41467-020-17928-5).

## Version and verification limits

[DISCLOSED] The Phase 1.1 lock contains 248 locked records, four holds and six quarantined records. Its SHA-256 is `e816d47d1845772262101fcc03c0fb9f3654daa5dbd06ad3a05315fc90181562`. CSV files retain their original bytes across Git checkouts. Preserve row order, including for the benchmark and Heinen matrices.

[VERIFY ONLINE] L19 remains open for the [Q4 certificate price](https://taxation-customs.ec.europa.eu/carbon-border-adjustment-mechanism/price-cbam-certificates_en). L30 covers BAFA reporting and enforcement. L33 and L35 cover the final passport field count and battery carbon-footprint dates. Comparable stage-specific trade data are incomplete. Missing data never imply zero.

[SYNTHETIC] L173 supplies the provisional Q4 price. The model excludes all six printed steel demand values in L140–145. The scale hypothesis in L196 stays diagnostic. The 2028 expansion and proposed 0.915 factor are distinct scenarios.

[DISCLOSED] Regulatory basis in lock rows 9, 11, 16, 178 and 179. The [Council agreement](https://www.consilium.europa.eu/en/press/press-releases/2026/12/01/carbon-border-adjustment-mechanism-council-and-parliament-strike-deal-on-stronger-rules/) is provisional. The separate [17 July proposal](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:52026PC0616) is [pending first reading](https://oeil.europarl.europa.eu/oeil/en/procedure-file?reference=2026%2F0212%28COD%29). Its 0.915 factor is diagnostic only. Apply neither change as enacted law.

## Running sensitivities

[DISCLOSED] Run the following in PowerShell after installing the pinned requirements. Use a disposable copy for a custom scenario. The first run below uses the unchanged reference inputs.

```powershell
.venv\Scripts\python.exe code/bmw_scm_nrm_model.py --sensitivity
New-Item -ItemType Directory -Force scenarios | Out-Null
Copy-Item data/assumptions_lock.csv scenarios/alternative.csv
# Edit the copy in UTF-8 before running the alternative.
.venv\Scripts\python.exe code/bmw_scm_nrm_model.py --sensitivity --inputs scenarios/alternative.csv
.venv\Scripts\python.exe code/check_exports.py
```

[DISCLOSED] Each sensitivity run replaces the previous CSVs in `data/sensitivity/` and leaves baseline tables and charts untouched. Keep the structure, units, row order and review statuses intact. Identify L188 and L190 by the combination of parameter and unit. Only change the value column of supported synthetic rows. The quoted stress ranges are engineering judgments, not automatic parameter sweeps.

| Input | [SYNTHETIC] Interpretation and regression check |
|---|---|
| Pack size L159 | At 75 kWh the partial BOM is 1,470.62 kg. Lithium, cobalt, nickel, natural graphite and manganese scale at fixed baseline kg/kWh. Other materials and the vehicle reference mass stay fixed. |
| Material masses L160–164 | Vary individual material masses with pack size unchanged. Simultaneous changes to pack size and these masses raise an error to prevent double scaling. |
| Q4 proxy L173 | A €100 proxy gives a weighted price of €83.24. Export notes reflect the selected price. The actual price remains on hold. |
| Import shares L175 | Use `0.04 / 0.0375` to test 50 t. Upstream liability is zero in both factor cases. The additional downstream scenario is assessed separately on its own total. |
| Origin paid L179 | Keep zero. The research range is descriptive. Nonzero credit remains blocked until qualifying payments and emissions can be verified. |
| Rail and truck payload L249 | Vary within 12–24 t. Lane quotes remain fixed while allocated tonne costs change. |

## Baseline and diagnostic boundaries

[DISCLOSED] The public release retains the approved 20 result CSVs and five PNGs. Its code applies the annual threshold to both upstream factor tests, reports the active price and links battery size to the installed material masses. The model uses separate annual populations for new vehicles and prior-fleet returns.

[SYNTHETIC] [Lane checks](data/freight_distance_audit.csv) preserve 11,000 and 10,500 km as physical route assumptions independent of commercial prices. ID 13 pp. 148 and 150 give example rates and totals without establishing identical end points. Dividing one by the other is a counterfactual. Air control uses actual mass only (p. 146). The 650 km EU delivery uses the regional truck screen because the long-haul full-load quote has different utilization, distance and commercial terms.

[SYNTHETIC] [Hub tests](data/hub_sensitivity_audit.csv) rank distinct open-site combinations. Bavaria uses 240/240 slots with no local buffer. Rotterdam instead of CEE adds 20 network slots at €3,795/year (+1.86%) without relieving Bavaria. CEE ranks fourth at 7.20 despite selection on cost. Ecosystem loses every pair and therefore has zero weight, a preference artifact. Equal weights shift first place to Ruhr. ADR uplifts are hypothetical.

[SYNTHETIC] [Other diagnostics](data/phase1_sensitivity_audit.csv) treat €30,000 over 35 days as blended inbound work in progress. Attributing it entirely to 0.55 t implies €54,545/t. A separate ten-day buffer would cost €65.75 per vehicle on calendar days or €96 on operating days. Use one convention only and avoid counting in-transit inventory twice. Neither amount enters baseline TLC.
