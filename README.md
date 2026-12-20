# Critical raw materials and supply chain resilience for an electric SUV

**Independent synthetic case study · BMW Group public reference · TH Ingolstadt**

[SYNTHETIC] How should an EU vehicle manufacturer source metals, move components and locate battery recovery hubs when the cheapest network has no spare capacity at one site? This academic project models an iX3-class electric SUV. It has **no BMW affiliation** and uses no internal communications, supplier contracts or plant records. All operating results are illustrative.

[Technical report](report/case_study_report.md) · [Python model](code/bmw_scm_nrm_model.py) · [Locked inputs](data/assumptions_lock.csv) · [Source audit](source_manifest.md)

## Decisions at a glance

[SYNTHETIC] The forward supply chain serves **1,000 new SUVs per year**. A separate reverse network collects **360 packs from an older fleet**. The baseline uses a 90 kWh NMC 811 pack and a permanent-magnet drive. The [partial bill of materials](data/mass_balance.csv) covers 1,494.62 kg per vehicle, or 59.78% of reference mass.

| Decision | [SYNTHETIC] Baseline | [SYNTHETIC] What changes the decision? |
|---|---|---|
| [Locate recovery hubs](data/hub_sensitivity_audit.csv) | Bavaria and CEE cost €204,000/year. Bavaria uses all 240 slots. | An 85% Bavaria cap shifts the optimum to Rotterdam and CEE, filling CEE completely. Spending €482/year more keeps CEE at 78% utilization and Bavaria at its 85% cap. |
| [Source steel and aluminium](data/cbam_scenarios.csv) | Modeled 2026 Carbon Border Adjustment Mechanism (CBAM) exposure is €23.69/SUV. | EU electric arc furnace steel and a higher secondary aluminium share reduce exposure to €2.46/SUV. The €21.23 difference sets the premium justified by CBAM alone. |
| [Protect assembly](data/disruption.csv) | A 100-day shortage puts 60% of annual EBITDA at risk if all uncovered sales are lost. | Extra inventory, substitution and gradual recovery reduce the modeled loss to 27.5% before mitigation costs. |

[SYNTHETIC] [Incremental landed cost](data/landed_cost.csv) is €1,209.59/SUV. It excludes purchases, CBAM and the prior-fleet network. The model tests decisions under stated assumptions. It does not establish a product carbon footprint or customs liability.

## Reproduce the analysis

[DISCLOSED] The [model](code/bmw_scm_nrm_model.py) was tested with CPython 3.12.10 on Windows and [pinned packages](requirements.txt). From a fresh checkout, run these PowerShell commands in the repository root.

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe code/bmw_scm_nrm_model.py
.venv\Scripts\python.exe code/check_exports.py
```

[DISCLOSED] The baseline run verifies the original input hash, regenerates 20 tables and [five charts](charts/), and tests model invariants. The last command checks CSV structure and missing values. See the [scenario instructions](source_manifest.md#running-sensitivities) for separate exports and supported changes.

[VERIFY ONLINE] The [locked register](data/assumptions_lock.csv) retains four holds at the 19 December 2026 cut-off. L19 covers the actual Q4 CBAM price, L30 German BAFA reporting and enforcement, L33 the final passport field count and L35 binding EV battery carbon-footprint dates.

[SYNTHETIC] Q4 uses €82.32 provisionally. The six [EC steel projections](data/assumptions_lock.csv) in L140–145 remain quarantined. No inferred unit correction enters the model.

---

## CV bullets for German and EU applications

**Independent academic project | Supply Chain Sustainability and Natural Resources Management | TH Ingolstadt**

[SYNTHETIC] All three bullets describe modeled outcomes. Use the project heading to retain the academic context.

- Built a Python supply chain model for 1,000 electric SUVs, mapping 12 material inputs and calculating €1,209.59 per vehicle in incremental inbound and outbound logistics costs.
- Optimized a battery reverse logistics network using mixed-integer linear programming (SciPy MILP), evaluating four candidate hubs across three EU return regions and identifying a €204,000 annual cost minimum for 360 packs.
- Quantified EU CBAM exposure across five scenarios and stress-tested 25-, 50- and 100-day supply disruptions, estimating a reduction in 100-day EBITDA loss from 60% to 27.5% under modeled mitigation measures.

## Oral exam practice

[SYNTHETIC] For a 15-minute mock exam, choose one question from each group. Spend six minutes on each and use the final three to defend the assumption most likely to reverse your recommendation.

### Strategy, planning and resilience

#### 1. A cell supplier offers vendor-managed inventory. Where would you put the order decoupling point, and how would you detect a bullwhip effect?

[SYNTHETIC] Hold standard cells against forecast demand and assign them to confirmed builds at pack configuration. VMI determines who replenishes stock. The order trigger still depends on when the product becomes customer-specific. Compare weekly order variance with actual consumption variance over aligned windows. If orders oscillate while consumption stays stable, check duplicate reservations, batch sizes and shortage allocations before adding capacity. [Planning and disruption analysis](report/case_study_report.md)

#### 2. Can you defend charging interest on €30,000 when only 0.55 tonnes travel by sea?

[SYNTHETIC] Only if the €30,000 represents blended work in progress tied up for the 35-day transit window. Assigning it all to the sea shipment implies €54,545/t. I would reconstruct ownership dates and invoice values by leg. A distinct ten-day buffer adds €65.75/SUV on a calendar basis or €96 on an operating-day basis. Choose one convention and remove overlapping stock. [Cost diagnostics](data/phase1_sensitivity_audit.csv)

#### 3. Rail beats ocean at 20 tonnes. Would you still book rail at 15 tonnes?

[SYNTHETIC] The answer depends on the objective. A €5,700 rail quote divided by 15 t and 11,000 km gives €0.0345/t-km, above the €0.030 ocean proxy. Yet rail costs €380/t for its route against €600/t by sea. The 17.27 t break-even applies to intensity. I would compare matched door-to-door quotes, inventory time and missed-delivery risk before booking. [Lane audit](data/freight_distance_audit.csv) · [Shipment charges](data/freight_units.csv)

#### 4. Derive the 100-day EBITDA loss. Why does matching the severe literature benchmark fail to validate the model?

[SYNTHETIC] After ten buffered days, 90 exposed days at four vehicles per day cost 360 sales. At €10,000 contribution each, €3.6 million is lost against €6 million annual EBITDA. Mitigation leaves 85 exposed days, restores 30 day-equivalents and substitutes 25% of residual demand. That leaves 165 lost units and a 27.5% loss. Deferred orders or expensive mitigation could change both results. [Disruption table](data/disruption.csv)

[LITERATURE] Lund et al. (2020) report −39% for an upstream automotive shock with inventory sales and −60% for combined production and distribution disruption. Different mechanisms can produce the same loss. See `Natural resource managment/WS2025_Supply_Chain_Sustainability_S01.pdf`, p. 52, [L44–46](data/assumptions_lock.csv).

#### 5. The MILP selects CEE, yet Heinen ranks it last. Which recommendation would you defend?

[SYNTHETIC] I would first separate mandatory constraints from preferences. The MILP minimizes fixed and freight costs. CEE scores 7.20/10 on qualitative criteria, and equal weighting moves Ruhr into first place. A failed permit or safety requirement should remove a site from the feasible set. For feasible sites, show the cost of the preference. Bavaria plus Rotterdam costs €3,795 more annually and provides 20 additional network slots, all outside Bavaria. [Utility](data/hub_utility.csv) · [Portfolio tests](data/hub_sensitivity_audit.csv)

### Natural resources, governance and circularity

#### 6. Why might 20 grams of dysprosium deserve more management attention than 950 kg of steel?

[SYNTHETIC] A shortage of a qualified magnet input can stop assembly even when its mass is tiny. I would map separation, alloy and magnet suppliers, then test a lower-dysprosium design against performance and requalification costs. A magnet-free drive changes the dependency itself. Steel still warrants attention for mass, process emissions and trade exposure. [Material inventory](data/bom.csv)

[LITERATURE] EC (2020) reported 100% EU import reliance for Dy, Nd and Pr and an 85–90% share of NdFeB magnet production in China. These historical indicators describe different stages. See `Natural resource managment/EC (2020) CRMs_for_Strategic_Technologies_and_Sectors_in_the_EU.pdf`, p. 35, [L72–73](data/assumptions_lock.csv).

#### 7. Does an 82% single-country share prove a CRMA breach by the manufacturer? What would you investigate next?

[DISCLOSED] [CRMA Article 5](https://eur-lex.europa.eu/eli/reg/2024/1252/oj) sets an EU diversification benchmark of 65% per strategic material at the relevant processing stage. This is a Union-level benchmark.

[SYNTHETIC] The [illustrative profile](data/crma_screen.csv) exceeds that benchmark by 17 percentage points. It cannot establish company noncompliance. Verify the stage, material grade and trade denominator. Then screen alternative mines for habitat overlap, seasonal blue-water demand and community grievances. Moving procurement can transfer environmental pressure to a more vulnerable basin.

#### 8. A supplier quotes €25 more per vehicle for the circular sourcing package. Does the CBAM model justify acceptance?

[SYNTHETIC] CBAM alone supports €21.23/SUV, leaving €3.77 to justify through other benefits. Check the steel origin, aluminium mix and grade equivalence. Request verified embedded emissions and precursor data. Nonzero origin credits remain blocked. An EU sourcing shift can lower border exposure while production emissions persist, so I would require comparable life-cycle evidence before making a climate claim. [CBAM scenarios](data/cbam_scenarios.csv) · [Waterfall](charts/02_cbam_waterfall.png)

#### 9. Would you spend €482 more each year for fewer spare recovery slots?

[SYNTHETIC] Under the 85% Bavaria cap, Rotterdam plus CEE costs €208,540 and leaves 60 spare slots, all in Rotterdam. CEE is full at 200/200. Bavaria plus CEE costs €209,022 and leaves 44 usable slots in CEE. Bavaria’s 36 unused physical slots are reserved under the cap. I would pay the premium if the expected annual cost of eastern overflow exceeds €482 after allowing for the loss of western flexibility. [Capacity audit](data/hub_sensitivity_audit.csv)

#### 10. Can high end-of-life recycling prove recycled content or justify advancing the maturity score?

[DISCLOSED] BMW reports [85% material recycling at the Munich centre](https://www.bmwgroup.com/en/report/2025/downloads/BMW-Group-Report-2025-en.pdf#page=152) and [18.3% average recycled input worldwide](https://www.bmwgroup.com/en/report/2025/downloads/BMW-Group-Report-2025-en.pdf#page=149) for 2025. The populations, periods of material use and denominators differ.

[SYNTHETIC] I would reconcile returned mass with reuse, process losses, recovered material and inventory changes. Then trace qualified output into new components to establish displacement of virgin input. Moving from degree 2 to 3 also requires tested recovery routes and disruption exercises. The illustrative scorecard cannot establish BMW’s maturity. [Maturity assessment](data/maturity.csv) · [Resource scorecard](charts/05_nrm_spider.png)

## License and attribution

The [MIT License](LICENSE) applies to the original Python code and its usage instructions. The case study, figures and data are outside that software license. BMW and THI names identify the reference company and academic context. Third-party materials remain subject to their own terms. See the [public source register](source_manifest.md).
