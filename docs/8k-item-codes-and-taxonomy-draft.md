# Form 8-K Item Codes and Formal Fine-Grained Event Labels

This document summarizes two things:

1. What the official SEC Form 8-K item codes are.
2. What the 119 fine-grained Form 8-K event labels returned by the Massive disclosure taxonomy API are.

Note: Form 8-K item codes are the official SEC disclosure categories. The 119 fine-grained labels are not official SEC categories; they are the event taxonomy used by the paper's method and by the Massive data product.

## How to Count the 32/33 Item Codes

Using the current official Form 8-K item titles, the common list contains 32 item codes. This count includes `Item 9.01 Financial Statements and Exhibits`.

In quantitative event-classification work, however, `Item 9.01` is often not treated as an independent economic event. It is usually an attachment or supporting financial-statement carrier. Therefore:

- 32 official Form 8-K item codes: includes `9.01`.
- 31 event-oriented item codes: excludes `9.01`.
- If a source says there are 33 item codes, first check whether it includes historical items, vendor-specific fields, or a further split of sections or sub-items. That is not the standard count used in the current official Form 8-K item list.

## Official Form 8-K Item Codes

| Item Code | Section | Official Meaning | Event Role |
|---|---|---|---|
| 1.01 | Registrant's Business and Operations | Entry into a Material Definitive Agreement | Event |
| 1.02 | Registrant's Business and Operations | Termination of a Material Definitive Agreement | Event |
| 1.03 | Registrant's Business and Operations | Bankruptcy or Receivership | Event |
| 1.04 | Registrant's Business and Operations | Mine Safety - Reporting of Shutdowns and Patterns of Violations | Event |
| 1.05 | Registrant's Business and Operations | Cybersecurity Incidents | Event |
| 2.01 | Financial Information | Completion of Acquisition or Disposition of Assets | Event |
| 2.02 | Financial Information | Results of Operations and Financial Condition | Event |
| 2.03 | Financial Information | Creation of a Direct Financial Obligation or an Obligation under an Off-Balance Sheet Arrangement of a Registrant | Event |
| 2.04 | Financial Information | Triggering Events That Accelerate or Increase a Direct Financial Obligation or an Obligation under an Off-Balance Sheet Arrangement | Event |
| 2.05 | Financial Information | Costs Associated with Exit or Disposal Activities | Event |
| 2.06 | Financial Information | Material Impairments | Event |
| 3.01 | Securities and Trading Markets | Notice of Delisting or Failure to Satisfy a Continued Listing Rule or Standard; Transfer of Listing | Event |
| 3.02 | Securities and Trading Markets | Unregistered Sales of Equity Securities | Event |
| 3.03 | Securities and Trading Markets | Material Modification to Rights of Security Holders | Event |
| 4.01 | Matters Related to Accountants and Financial Statements | Changes in Registrant's Certifying Accountant | Event |
| 4.02 | Matters Related to Accountants and Financial Statements | Non-Reliance on Previously Issued Financial Statements or a Related Audit Report or Completed Interim Review | Event |
| 5.01 | Corporate Governance and Management | Changes in Control of Registrant | Event |
| 5.02 | Corporate Governance and Management | Departure of Directors or Certain Officers; Election of Directors; Appointment of Certain Officers; Compensatory Arrangements of Certain Officers | Event |
| 5.03 | Corporate Governance and Management | Amendments to Articles of Incorporation or Bylaws; Change in Fiscal Year | Event |
| 5.04 | Corporate Governance and Management | Temporary Suspension of Trading Under Registrant's Employee Benefit Plans | Event |
| 5.05 | Corporate Governance and Management | Amendment to Registrant's Code of Ethics, or Waiver of a Provision of the Code of Ethics | Event |
| 5.06 | Corporate Governance and Management | Change in Shell Company Status | Event |
| 5.07 | Corporate Governance and Management | Submission of Matters to a Vote of Security Holders | Event |
| 5.08 | Corporate Governance and Management | Shareholder Director Nominations | Event |
| 6.01 | Asset-Backed Securities | ABS Informational and Computational Material | Event |
| 6.02 | Asset-Backed Securities | Change of Servicer or Trustee | Event |
| 6.03 | Asset-Backed Securities | Change in Credit Enhancement or Other External Support | Event |
| 6.04 | Asset-Backed Securities | Failure to Make a Required Distribution | Event |
| 6.05 | Asset-Backed Securities | Securities Act Updating Disclosure | Event |
| 7.01 | Regulation FD | Regulation FD Disclosure | Event/disclosure |
| 8.01 | Other Events | Other Events | Catch-all event |
| 9.01 | Financial Statements and Exhibits | Financial Statements and Exhibits | Attachments/supporting materials |

## Massive 119 Fine-Grained Event Labels

Source: Massive `/stocks/taxonomies/vX/disclosures` API with parameters `limit=200&sort=taxonomy.desc`. The response used here reports `taxonomy=1.0`, with 8 primary categories, 29 secondary categories, and 119 tertiary leaf labels.

### leadership_and_governance

| # | secondary_category | tertiary_category | description |
|---:|---|---|---|
| 1 | executive_leadership | ceo_appointment | New CEO appointment with background, employment terms, and compensation. |
| 2 | executive_leadership | ceo_departure | CEO departure, resignation, retirement, termination, or death with circumstances and transition. |
| 3 | executive_leadership | cfo_appointment | New CFO appointment with background, terms, and transition timeline. |
| 4 | executive_leadership | cfo_departure | CFO departure with circumstances and transition arrangements. |
| 5 | executive_leadership | executive_officer_appointment | Other named executive officer appointment with position and terms. |
| 6 | executive_leadership | executive_officer_departure | Other named executive officer departure with circumstances. |
| 7 | executive_leadership | executive_compensation_change | Material executive or director compensation changes including new employment agreements, amendments, severance, change-in-control provisions, or equity awards. Consolidates all compensation-related events into a single tag. |
| 8 | board_of_directors | director_appointment | New director election or appointment with background, qualifications, and committee assignments. |
| 9 | board_of_directors | director_departure | Director resignation, removal, retirement, or decision not to stand for re-election, including any disagreements causing departure. |
| 10 | corporate_control | control_acquisition | Acquisition of controlling interest by new shareholder, investor group, or entity. |
| 11 | corporate_control | control_disposition | Loss of controlling interest through sale, dilution, or other transaction. |
| 12 | corporate_control | going_private_transaction | Going-private, management buyout, or similar transaction ending public trading. |
| 13 | corporate_control | reverse_merger | Reverse merger where private operating company merges with public shell, becoming publicly traded. Includes shell company status changes. |
| 14 | governance_documents | charter_amendment | Certificate or articles of incorporation amendment, including changes to shareholder voting, dividend, or liquidation rights. Use this for the governance action; use preferred_stock_modification for preferred-specific term changes. |
| 15 | governance_documents | bylaw_amendment | Bylaw amendment with nature of changes and impact on governance or shareholder rights. |
| 16 | governance_documents | code_of_ethics_change | Code of ethics amendment or waiver for principal executive, financial, or accounting officers. |
| 17 | governance_documents | shareholder_rights_plan | Adoption, amendment, or termination of a shareholder rights plan (poison pill) or similar anti-takeover mechanism. |
| 18 | governance_documents | preferred_stock_modification | Material modification of preferred stock terms including conversion, dividend, redemption, or voting provisions. |
| 19 | governance_documents | fiscal_year_change | Fiscal year end change with old and new dates, transition period, and rationale. |

### financial_results

| # | secondary_category | tertiary_category | description |
|---:|---|---|---|
| 20 | earnings_and_performance | quarterly_earnings | Quarterly financial results including revenue, net income, EPS, and key operating metrics with management commentary. |
| 21 | earnings_and_performance | annual_earnings | Annual financial results with year-over-year comparisons, key metrics, and forward outlook. |
| 22 | earnings_and_performance | preliminary_results | Preliminary or unaudited financial results before formal statement preparation. |
| 23 | earnings_and_performance | nav_per_share | Net asset value per share for BDCs, closed-end funds, interval funds, or non-traded REITs. |
| 24 | guidance_and_outlook | guidance_issuance_or_update | Issuance, revision, or reaffirmation of financial guidance including revenue projections, earnings estimates, and key metric forecasts. Consolidates all guidance-related disclosures regardless of disclosure mechanism. |
| 25 | guidance_and_outlook | guidance_withdrawal | Withdrawal or suspension of previously issued financial guidance. |
| 26 | impairments_and_charges | goodwill_impairment | Goodwill impairment charge when carrying value exceeds fair value, with amount and affected reporting unit. |
| 27 | impairments_and_charges | asset_impairment | Long-lived or intangible asset impairment or write-down with asset nature and circumstances. |
| 28 | impairments_and_charges | investment_impairment | Other-than-temporary impairment on investments or securities with amount and nature. |
| 29 | impairments_and_charges | material_charge_or_gain | Material nonrecurring charges, gains, or unusual items significantly affecting results (e.g., restructuring charges, legal settlements, one-time gains). |
| 30 | financial_integrity | financial_restatement | Prior financial statements should not be relied upon due to material errors requiring restatement. |
| 31 | financial_integrity | accounting_error_correction | Material accounting error correction not requiring full restatement but requiring disclosure. |
| 32 | financial_integrity | audit_opinion_withdrawal | Withdrawal of auditor opinion on prior statements requiring reissuance. |
| 33 | financial_integrity | internal_control_weakness | Material weakness in internal control over financial reporting requiring disclosure and remediation. |

### strategic_transactions

| # | secondary_category | tertiary_category | description |
|---:|---|---|---|
| 34 | deal_agreements | acquisition_agreement | Definitive agreement to acquire a business, subsidiary, or division, specifying price, financing, and conditions. |
| 35 | deal_agreements | merger_agreement | Definitive merger or business combination agreement with exchange ratios and terms. |
| 36 | deal_agreements | divestiture_agreement | Definitive agreement to sell a business unit, subsidiary, or product line. |
| 37 | deal_agreements | joint_venture_agreement | Joint venture, partnership, or collaboration agreement defining shared activities and governance. |
| 38 | deal_agreements | licensing_agreement | Licensing or technology transfer agreement for patents, trademarks, or proprietary technology. |
| 39 | deal_completions | acquisition_completion | Completed business acquisition with final purchase price, financing, and integration plans. |
| 40 | deal_completions | merger_completion | Completed merger or business combination with resulting ownership structure. |
| 41 | deal_completions | divestiture_completion | Completed sale or divestiture with proceeds, gain/loss, and strategic rationale. |
| 42 | deal_completions | spinoff_completion | Completed spinoff, split-off, or separation creating independent entity with distribution details. |
| 43 | deal_completions | asset_purchase_or_sale | Completed purchase or sale of significant individual assets (real estate, equipment, IP) outside ordinary course. |
| 44 | deal_terminations | deal_termination | Termination, expiration, or non-renewal of a material agreement due to term completion, mutual agreement, or exercise of termination rights. |
| 45 | deal_terminations | deal_breach_default | Termination of a material agreement due to breach or default, with associated penalties or disputes. |
| 46 | deal_terminations | deal_withdrawal | Withdrawal from or cancellation of a pending agreement before completion, with rationale and any fees. |

### capital_and_financing

| # | secondary_category | tertiary_category | description |
|---:|---|---|---|
| 47 | debt_activity | debt_issuance | Bonds, notes, or debentures issuance with principal, rate, maturity, covenants, and use of proceeds. |
| 48 | debt_activity | credit_facility | Credit agreement, loan facility, or revolving credit arrangement. Includes amendments modifying capacity, rates, covenants, or maturity. |
| 49 | debt_activity | credit_facility_draw | Borrowing under existing credit facilities or term loans with amount and purpose. |
| 50 | debt_activity | debt_retirement | Purchase, redemption, tender, or early retirement of outstanding debt securities. |
| 51 | debt_activity | guarantee_or_letter_of_credit | Issuance or release of guarantees, letters of credit, or keepwell agreements. |
| 52 | debt_activity | off_balance_sheet_arrangement | Off-balance sheet obligations including VIEs, synthetic leases, or structured finance with real exposure. |
| 53 | debt_distress | debt_acceleration | Events triggering debt acceleration, interest rate increases, or debt term modifications. |
| 54 | debt_distress | covenant_violation | Breach or anticipated breach of financial covenants, with waivers obtained or amendments to cure. |
| 55 | debt_distress | payment_default | Actual failure to make required principal or interest payment on outstanding debt. |
| 56 | debt_distress | rating_downgrade_trigger | Credit rating downgrade triggering contractual consequences (increased rates, collateral, acceleration). |
| 57 | equity_activity | public_offering | Public equity offering or registered direct offering with underwriting terms. |
| 58 | equity_activity | private_placement | Private placement of unregistered equity to accredited investors or QIBs, with terms and registration rights. |
| 59 | equity_activity | pipe_transaction | PIPE transaction involving unregistered securities at market discount with registration rights. |
| 60 | equity_activity | warrant_or_conversion | Unregistered securities from warrant/option exercise or convertible security conversion. |
| 61 | equity_activity | equity_compensation_grant | Unregistered securities under equity compensation plans for employees, directors, or consultants. |
| 62 | equity_activity | acquisition_consideration_shares | Unregistered securities issued as merger or acquisition consideration. |
| 63 | equity_activity | rights_offering | Rights offering to existing shareholders to purchase additional shares at a discount. |
| 64 | equity_activity | underwriting_agreement | Underwriting or placement agent agreement for securities distribution in offerings. |
| 65 | shareholder_returns | dividend_declaration | Cash dividend, special dividend, or distribution declaration with amount, record date, and payment date. |
| 66 | shareholder_returns | dividend_policy_change | Material change to dividend policy including suspension, reduction, or significant increase. |
| 67 | shareholder_returns | share_repurchase_program | Share buyback program authorization, expansion, or update with amount and timing. |
| 68 | shareholder_returns | tender_offer | Tender offer to acquire outstanding securities (equity, debt, or trust preferred) with pricing and conditions. |
| 69 | shareholder_returns | stock_split | Forward or reverse stock split with ratio, dates, and share impact. |
| 70 | credit_ratings | credit_rating_change | Credit rating upgrade, downgrade, outlook modification, or watch placement by rating agencies. |

### operations_and_strategy

| # | secondary_category | tertiary_category | description |
|---:|---|---|---|
| 71 | restructuring | restructuring_plan | Restructuring or cost reduction initiative with expected charges, timeline, and anticipated savings. |
| 72 | restructuring | facility_closure | Facility closures, consolidations, or relocations with locations, employees, and charges. |
| 73 | restructuring | workforce_reduction | Significant layoffs, RIFs, or voluntary separation programs with positions, severance, and timeline. |
| 74 | restructuring | business_line_exit | Decision to exit or discontinue a business line, product category, or market segment. |
| 75 | business_developments | significant_contract_award | Material contract win or commercial agreement outside ordinary course affecting future revenues. |
| 76 | business_developments | product_or_service_launch | Significant new product, service offering, or technology development affecting future performance. |
| 77 | business_developments | clinical_trial_results | Clinical trial data for pharma, biotech, or medical devices including efficacy and safety findings. |
| 78 | business_developments | patent_milestone | Patent grants, issuances, or significant IP milestones from USPTO or international offices. |
| 79 | business_developments | regulatory_decision | Regulatory approvals, rejections, complete response letters, or information requests from FDA, EPA, or other agencies. |
| 80 | business_developments | strategic_initiative | Strategic plans, business transformation, or market entry/exit that represent material changes to business direction. |
| 81 | business_developments | esg_sustainability_commitment | Material ESG initiative, sustainability target, or environmental/social development the company considers significant. |
| 82 | material_agreements | supply_or_distribution_agreement | Material supply, distribution, or purchasing commitment establishing long-term obligations. |
| 83 | material_agreements | lease_agreement | Significant lease for real property, equipment, or facilities including operating, finance, and sale-leaseback. |
| 84 | material_agreements | settlement_agreement | Settlement resolving material litigation, regulatory proceedings, or disputes. Use this instead of material_litigation when the event is the settlement itself. |
| 85 | material_agreements | partnership_or_collaboration | Partnership, collaboration, or commercial relationship agreement affecting operations or competitive position. |

### risk_events

| # | secondary_category | tertiary_category | description |
|---:|---|---|---|
| 86 | legal_proceedings | material_litigation | Significant litigation updates, outcomes, or judgments not covered by settlement_agreement. |
| 87 | legal_proceedings | class_action_filing | Class action lawsuit filed against the company with claims and potential exposure. |
| 88 | legal_proceedings | regulatory_investigation | SEC, DOJ, or other regulatory investigation, Wells notice, or enforcement action. |
| 89 | bankruptcy_and_insolvency | voluntary_bankruptcy | Voluntary bankruptcy filing (Chapter 7, 11, 15) with circumstances and expected impact. |
| 90 | bankruptcy_and_insolvency | involuntary_bankruptcy | Involuntary bankruptcy petition by creditors with petitioner identity and amounts. |
| 91 | bankruptcy_and_insolvency | receivership_appointment | Appointment of receiver, trustee, or conservator to control assets with scope and duration. |
| 92 | bankruptcy_and_insolvency | bankruptcy_emergence | Confirmation of reorganization plan or emergence from bankruptcy with creditor treatment and new capital structure. |
| 93 | bankruptcy_and_insolvency | going_concern | Going concern doubt expressed by auditors or management, substantial doubt about ability to continue operations. |
| 94 | security_and_safety | cybersecurity_incident | Material cybersecurity incident, data breach, ransomware, or information security event affecting systems or data. |
| 95 | security_and_safety | natural_disaster_impact | Natural disaster, catastrophic event, or force majeure impact on operations, facilities, or financial condition. |
| 96 | security_and_safety | mine_safety_violation | Mine safety violations, citations, or penalties from MSHA requiring corrective action or fines. |
| 97 | security_and_safety | mine_closure | Mining operations closure due to safety concerns or violation patterns with production impact. |

### regulatory_and_compliance

| # | secondary_category | tertiary_category | description |
|---:|---|---|---|
| 98 | auditor_matters | auditor_resignation | Independent auditor resignation with date and any disagreements. |
| 99 | auditor_matters | auditor_dismissal | Independent auditor dismissal with reasons and reportable events. |
| 100 | auditor_matters | new_auditor_engagement | New auditor engagement with prior consultations and change disclosures. |
| 101 | auditor_matters | auditor_disagreement | Disagreements with auditors on accounting principles, disclosures, or audit scope. |
| 102 | exchange_listing | listing_deficiency_notice | Notice of failure to satisfy continued listing requirements with cure period. |
| 103 | exchange_listing | listing_compliance_regained | Regained listing compliance after previous deficiency notice. |
| 104 | exchange_listing | delisting_determination | Exchange determination to delist securities with effective date and reasons. |
| 105 | exchange_listing | listing_transfer | Transfer between exchanges or market tiers, or initial listing approval. |
| 106 | exchange_listing | voluntary_delisting | Voluntary decision to delist with rationale and alternative trading arrangements. |
| 107 | asset_backed_securities | abs_structural_change | Material changes to ABS structure including servicer/trustee replacement, credit enhancement modification, or trust document amendments. |
| 108 | asset_backed_securities | abs_distribution_failure | Failure to make required ABS distribution with missed amount, reasons, and expected remediation. |

### shareholder_activity

| # | secondary_category | tertiary_category | description |
|---:|---|---|---|
| 109 | shareholder_meetings | shareholder_meeting_notice | Annual or special meeting announcement with dates, agenda, and record date. |
| 110 | shareholder_meetings | annual_meeting_results | Annual meeting results including elections, ratifications, and proposal outcomes. |
| 111 | shareholder_meetings | special_meeting_results | Special meeting results on mergers, charter amendments, or other significant actions. |
| 112 | shareholder_activism | activist_investor_campaign | Activist engagement including demands, proxy contests, settlements, or board nominations. |
| 113 | shareholder_activism | shareholder_proposal_outcome | Shareholder proposal outcomes with support levels and management response. |
| 114 | shareholder_activism | director_nomination | Shareholder director nominations under proxy access or advance notice bylaws. |
| 115 | investor_communications | investor_presentation | Investor presentations, conference materials, or earnings call supplements disclosed for broad dissemination. |
| 116 | investor_communications | business_update | Business performance, market conditions, or operational updates communicated to investors. |
| 117 | investor_communications | capital_allocation_update | Capital allocation strategy, financial plan, or investment priorities communicated to investment community. |
| 118 | insider_trading | trading_plan_10b5_1 | Rule 10b5-1 trading plan adoption, modification, or termination by officers, directors, or affiliates. |
| 119 | insider_trading | benefit_plan_blackout | Blackout period notice during which benefit plan trading will be suspended. |

## Recommended Agent Output

The agent output should use the following fields:

```json
{
  "primary_category": "leadership_and_governance",
  "secondary_category": "board_of_directors",
  "tertiary_category": "director_departure",
  "item_code": "5.02",
  "supporting_text": "On July 8, 2026, ... resigned from the Board of Directors ...",
  "grounding_score": 1.0,
  "quality_score": 5,
  "factor_value": 1.0
}
```

Field notes:

- `item_code` is the official SEC coarse category.
- `tertiary_category` is the fine-grained text-factor label.
- `supporting_text` must come from the original Form 8-K text.
- `grounding_score` is computed with 4-word N-gram quote grounding.
- `quality_score` is assigned independently by the second-stage grader on a 1-to-5 scale.

## References

- SEC Form 8-K instructions: https://www.sec.gov/about/forms/form8-k.pdf
- Paper: `2607.08346v1.pdf`
- Repository interpretation document: `text-factor.md`
- Massive taxonomy API: `/stocks/taxonomies/vX/disclosures`
