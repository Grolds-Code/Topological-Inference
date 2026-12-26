# Can missing facility records create misleading maps of healthcare access?

**Concept note for a six-month Kenya feasibility collaboration**  
Proposed research lead: Grold Otieno Mboya  
For discussion with KEMRI investigators, a university methods group and interested county health departments. No participation, endorsement, funding or data access is presumed.

## Decision we want to support

A county team receives a revised facility map with apparent improvements in connectivity. Which changes reflect a verified service or transport change, and which could have appeared because records disappeared and the mapping software connected different neighbours?

We invite a local research and data partnership to design and test a quality check for that decision. The first request is a scoping meeting, a named technical contact and an inventory of available historical versions and access rules. No identifiable patient data or transfer of restricted files is requested.

## Why the question is worth testing

In a public Kisumu input, five previously separated graph queries appeared connected after deleting incomplete records and reconstructing links. In a different, ward-level exercise using historical opening schedules, controlled deletion produced at least one analogous change in 31 of 47 county graphs. Some alternative graph rules prevented this particular mechanism. None of these findings establishes that any county has overstated access. The unresolved question is which representation best matches documented services and routes.

## Proposed work

Start in western Kenya, subject to partner priorities. Kisumu and Siaya are candidates because a facility-level example and a separate road-distance compilation are available for discussion. Select a validation area before inspecting outcomes. Define one schedule or service, a geographic frame, a comparison period and an operational meaning for a link. Confirm how to handle islands, ferries, seasonal closures and referrals outside county boundaries.

| Period | Joint work | Output and decision |
|---|---|---|
| Month 1 | Map record provenance, inventory dated registers, agree ownership, permissions and oversight | Document whether independent verification is possible |
| Month 2 | Reconcile codes, dates, ward changes, closures, duplicates and missing entries | Freeze a versioned frame with explicit unknowns and a change log |
| Months 3–4 | Blind a verification team to model results. Sample apparent changes, stable links and unresolved cases with known sampling probabilities. Check facility logs and selected journeys independently | Produce adjudicated changes, reference uncertainty and a field-cost record |
| Month 5 | Compare fixed-frame, rebuilt, road-based and county-defined maps. Estimate weighted disagreement by area and missingness with uncertainty clustered by independent units | Independent reproduction and a report on failure modes, including hard-to-reach sites |
| Month 6 | Review findings with partners, return results locally and cost a larger evaluation | Decide whether to proceed, revise the endpoint or stop |

The proposed primary field endpoint is the proportion of newly inferred connections contradicted by adjudication under a pre-agreed definition. Report unresolved adjudications separately with best- and worst-case bounds. Also measure missed verified changes, staff time and journeys. A sampling statistician will determine feasible sample size and precision from eligible independent units before the confirmatory evaluation. A pilot without adequate reference information should report feasibility only.

## Roles, safeguards and funding

- **County informatics and service teams** would define the reporting workflow, maintain control of restricted records and adjudicate service changes through an independent team.
- **KEMRI or another epidemiology partner** would help design the measurement, sampling and local review process.
- **University geography and statistics collaborators** would test road and referral assumptions, reproduce the analysis independently and challenge the statistical design.
- **Project lead** would maintain reproducible Python tools, prepare the protocol and coordinate transparent reporting with partners.

Budget lines include local staff and supervision, record reconciliation, transport and route checks, secure computing, statistical review, partner workshops and dissemination. Price these with the host institution after confirming the number of sites, journeys and staff days. No unsupported funding amount or savings claim is proposed.

Agree approvals, data minimisation, publication rights, authorship and community feedback before accessing restricted data. Keep record linkage under custodian control. Share only approved aggregates. The methods are exploratory and must not be used to rank facilities, withhold services or make decisions about individual patients.

**Proposed first meeting:** 45 minutes to agree on one measurable service, identify independent verification sources and name a methods reviewer. The desired output is a joint feasibility decision and costed work plan.

[Methods manuscript](MANUSCRIPT.md) · [Reproducibility and source notes](README.md) · [Original facility analysis](../phase3m/README.md)
