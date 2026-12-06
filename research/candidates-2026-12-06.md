# Weekly Research and Decision Review — 2026-12-06
DRAFT for human review. Not financial advice.

## Run metadata
- Model / research mode: Claude Opus 5 (`claude-opus-5`), scheduled run. Continuity-first, **catalyst-first** discovery, separate skeptical red-team pass.
- Repository commit: `eb70fbdaf5bc5509684ed966a2e24a14bad5a6c4`.
- Input snapshot: `data/research_snapshot.csv`, regenerated at the start of this run with `--archive`; SHA-256 `85afbb943284cb3f28c858e186a459de33275c0400ce09d7e35028df59f8e6ca`; **2 rows** (S, SMMT); archived as `research/snapshots/research_snapshot-2026-12-06.csv`.
- Prior reports reviewed: 2026-10-25, 11-01, 11-08, 11-15, 11-22 (plus matching manifests, decision archives and the rolling registry). No research run exists for 2026-11-29, so this is a two-week gap since the last review.
- Active recommendations reviewed: **0** (all five registry objects are terminal: TUI1.DE, PATH, FTK.DE, LW expired/invalidated; CELC archived).
- Open positions reviewed: **0**. Every row in `trades.csv` is `closed`; `data/proposals.csv` is empty.
- Scanner lookback (7 days): US scanner recorded 2 signals (S 2026-12-05, SMMT 2026-12-02), no alert-threshold candidates; EU scanner 2026-12-05 recorded **0** candidates above threshold. Scanner breadth is thin, hence catalyst-first discovery.
- Market regime: **mixed** — SPY 728.16 versus 50-day MA 753.93 (below), breadth 41.5% above 20-day MA, cross-asset score 1 of ±3 (`data/market_regime.csv`, 2026-12-05).
- New leads / Actionable / Early Watch / Reject: **13 discussed / 0 ACTIONABLE / 0 EARLY_WATCH / 13 REJECT**. European preliminaries: 6 (requirement is 4). Scanner-sourced: 2 of a maximum 5. Earnings-driven Actionable: 0 of a maximum 2.
- Weekly decision for 2026-12-07 → 2026-12-11: **NO NEW TRADE**.

## Blocking limitation this run — read this first
Primary-source verification could not be performed. Every outbound host tried for issuer,
exchange, regulator or market-data pages was refused by this session's egress policy:

| Host tried | Why it was needed | Result |
|---|---|---|
| `stoxx.com` | STOXX December 3 index-review announcement | 403 / DNS refused by proxy |
| `live.deutsche-boerse.com` | Deutsche Börse index-composition notice | 403 / DNS refused by proxy |
| `investors.sentinelone.com` | SentinelOne fiscal Q3 2027 release | 403 / DNS refused by proxy |
| `www.sec.gov` | 8-K / earnings exhibit | 403 `no rule or network setting allows this host` |
| `www.etoro.com` | broker tradeability gate | 403 refused |
| `stockanalysis.com`, `finance.yahoo.com`, `www.marketscreener.com`, `www.nasdaq.com` | dated structured market data | 403 refused |
| issuer IR hosts (`befesa.com`, `gerresheimer.com`, `zeiss.com`, `suss.com`, `energiekontor.de`, `medios.ag`, `adesso-group.de`) | catalyst dates | 403 / DNS refused by proxy |

`WebSearch` worked and was used for discovery, as the task permitted. The `Quartr` connector
exposed only `list_keyword_matches` in this session, not company/event/filing lookup, and the
seven `plugin:design:*` MCP servers failed to connect. Search snippets and third-party
calendars create leads but, under `research_method/verification.md`, cannot verify a date;
only `verified` may enter the Actionable or Early Watch lists. Consequently **every lead this
week is `secondary_only` or `unverified` and therefore REJECT**, and the `ETORO_TRADEABLE`
hard gate in `ETORO_TRADEABILITY.md` independently fails for all of them.

This is a tooling/network finding, not a market judgement. The ideas below are handed over as
leads for a run with network access, not as suppressed trades.

## Prior recommendation audit
| Ticker | First mentioned | Previous action | Since mention | Trigger result | New status | This week |
|---|---|---|---|---|---|---|
| TUI1.DE | 2026-11-01 @ €6.956 | remove (expired 11-22) | −1.4% at the €6.86 close recorded 11-20 | No trigger was ever defined | expired (unchanged, terminal) | no new review row; **not reopened** |
| PATH | 2026-11-08 @ $13.00 | remove (expired 11-15) | +2.1% at $13.27 | No trigger was ever defined | expired (unchanged, terminal) | no new review row |
| FTK.DE | 2026-09-06 @ €37.74 | remove (invalidated 09-20) | −20.0% at €30.18 | No trigger was ever defined | invalidated (unchanged, terminal) | no new review row |
| LW | 2026-09-13 @ $47.37 | remove (expired 09-20) | −11.3% at $42.01 | No trigger was ever defined | expired (unchanged, terminal) | no new review row |
| CELC | 2026-08-09 | remove (archived 08-10) | Linked trade 2026-0004 closed +4.04R | n/a | archived (unchanged, terminal) | no new review row |

No recommendation is active, so no status changes and no review rows are appended this week.
Appending reviews to terminal objects would restart clocks that were deliberately closed; the
append-only ledger keeps the 2026-11-22 decisions as the last word on them. Note that TUI1.DE's
FY2026 results land on **2026-12-09, inside this decision window** — the expired watch is
deliberately *not* resurrected for it (see the rejection note below).

## Existing positions
None. No `status=open` row exists in `trades.csv`, so no `manage` recommendation is created and
no execution, stop change or size change is implied anywhere in this report.

## Coming-week decision sheet
**NO NEW TRADE** for 2026-12-07 → 2026-12-11.

No `enter_if_triggered`, and no proposal-quality `wait_pullback`, survived verification. With
zero active recommendations there is also nothing to carry, monitor or manage, so the decision
sheet is empty by construction rather than by omission. Nothing is written to `data/proposals.csv`
or `trades.csv`.

## New research
Thirteen leads were discussed. Six European (XETRA) preliminaries came from the December index
review and the German reporting calendar; two came from the scanner; five from US event calendars
and the prior book. All are REJECT; the two closest calls are given first.

### S — SentinelOne, Inc. (NYSE, USD) — REJECT
- Discovery origin: US scanner signal 2026-12-05 (score 60) plus catalyst-first confirmation.
- Evidence: fiscal Q3 2027 published 2026-12-03 — revenue +22% to $314.7m, ARR +21% to $1,276.1m,
  record non-GAAP operating margin 14.4%, raised FY2027 outlook, $300m buyback — all
  `secondary_only` (issuer IR and the SEC exhibit were both blocked). Close $31.89 on 2026-12-04,
  **+20.0%**, new 52-week high; snapshot row $31.90, rel-vol 2.18x, ADV $29.1m, 5-day extension
  15.33%, RSI14 76.0, +27.1% versus EMA20, +33.3% versus EMA50.
- Why it did not displace anything: there was nothing to displace, and the setup itself is absent.
  `post-earnings-drift` requires a consolidation to form and an entry above its high; one session
  after a +20% gap there is no consolidation, so any level written today is a chase. A stop under
  the gap-day low sits roughly 17% below price — unusable at the €150 fixed size. Market cap
  ~$11.1–11.2bn also puts it in the larger-cap exception bucket, which requires the setup to be
  clearly the best available, and it is not.
- Red team: **REJECT** — "early anticipation of a drift disguised as confirmation." The journal
  already paid for this pattern twice (HOOD, CELH).
- **This is the one name worth re-examining next week**: if it consolidates for three to five
  sessions and holds above roughly the $27–28 gap midpoint, a genuine `post-earnings-drift`
  trigger above the consolidation high could form, with the event already public (non-binary).

### AFX.DE — Carl Zeiss Meditec AG (XETRA, EUR) — REJECT
- Discovery origin: German reporting calendar; the ticker is in the repository's accumulated EU
  quote history, so it is one of only three leads with dated structured market data.
- Evidence: FY2026 annual report reported for **2026-12-10 (4 days)** — `secondary_only`, the
  issuer calendar page could not be opened. Repository market data: XETRA close €32.16 on
  2026-12-05; 20-session average turnover ≈ **€3.94m**, below the €/$5m non-US preferred floor and
  only inside the conditional band.
- Why rejected: a binary report four sessions out leaves no room for a pre-event trigger under the
  default `exit_before_catalyst = yes`, and no breakout, retest, structure-based stop, first target
  or ≥1.5R exists. Liquidity is conditional at best.
- Red team: **REJECT** — "this is the TUI1.DE mistake with a different ticker."

### December index review (XETRA, EUR) — BFSA.DE, SMHN.DE, GXI.DE, ADN1.DE, EKT.DE — all REJECT
- Discovery origin: catalyst-first web research; Deutsche Börse/STOXX December review announced
  2026-12-03/04, all changes effective **2026-12-21 (15 days)**: **Befesa** SDAX→MDAX replacing
  **SUSS MicroTec** (MDAX→SDAX); **Gerresheimer** and **adesso** join the SDAX; **Energiekontor**
  and **Medios** leave. No DAX or TecDAX changes. Next review 2027-03-03.
- Why all rejected: the index-operator and exchange pages were both blocked, so the date is
  `secondary_only` and cannot support Actionable classification; none of these tickers has a dated
  market-data row in the snapshot or the EU quote history; eToro availability is unverifiable.
- Red team, beyond the verification gap: the review was announced on December 3–4, so tracker
  demand is already public and an SDAX↔MDAX swap moves little passive AUM — the inclusion move,
  if any, belongs to the announcement, not the effective date. The two deletions (EKT.DE, ILM1.DE)
  and the demotion (SMHN.DE) are short-side flow theses this long-only, stock-only account cannot
  express, and ADN1.DE/ILM1.DE are small enough that spread would consume the planned R.
- Befesa context worth keeping: the company guided to €286–296m 2026 adjusted EBITDA, described as
  a record, alongside the MDAX return. Gerresheimer's Q3 statement is calendared only as
  "December 2026" and one secondary source contradicts the issuer page with 2026-11-25, so that
  date is `unverified`, not merely secondary.

### US event-calendar leads — CORT, MLYS, PRAX, ABM — all REJECT
- **CORT** (Corcept): relacorilant PDUFA target **2026-12-17 (11 days)**, several third-party
  calendars agree, no primary source openable. Binary FDA decision — `RISK_RULES.md` caps a planned
  hold at €75 with explicit `exit_before_catalyst = no`, and no pre-event structure was found. The
  journal's two VERA PDUFA attempts both lost before the date arrived.
- **MLYS** (Mineralys): lorundrostat PDUFA target **2026-12-22 (16 days)**, one calendar only.
  Single-asset biotech; financing/dilution could not be checked because filings hosts are blocked,
  which alone forbids a proposal.
- **PRAX** (Praxis): relutrigine attributed to **2026-12-27 (21 days)**, but other calendars assign
  that same date to unrelated products — `unverified`, i.e. noise.
- **ABM** (ABM Industries, ~$3.2bn): fiscal Q4 placed in the **December 14–18 week** with no day
  given. Date risk inside the decision window is the opposite of the pre-catalyst-exit default.

### Screened out at discovery, before expensive research
- **SMMT** (Summit Therapeutics, scanner lead): the HARMONi-3 squamous readout on 2026-11-30 is a
  *completed* event; no dated forward catalyst inside 42 days was identified, the secondary price
  record contradicts itself ($20.41 reported for the 11-30 close against $29.05 quoted on 12-05
  against the snapshot's $25.90 on 12-02), there is no overall-survival data, serious
  treatment-related adverse events ran 30.6% versus 23.1%, and the same molecule was reportedly
  rejected by the FDA on 2026-11-15. A name whose price cannot be stated to within 40% cannot
  carry a stop. REJECT.
- **COGT** (Cogent, bezuclastinib PDUFA reported 2026-12-30, 24 days) would sit in the Early Watch
  window, but the date is aggregator-only and so fails the same gate; recorded here as a lead for
  next week rather than padded into the manifest.
- **JACK** (2026-12-09), **EPAC** (2026-12-22), **CMTL** (2026-12-09), **MITK** (2026-12-10):
  aggregator dates only and all well below the $25m preferred liquidity floor or the $500m cap
  floor. **HEI** (2026-12-21, ~$30bn+) and the mega-caps in the window (AVGO, ADBE, COST, ORCL,
  MU, NKE, FDX, PAYX, CCL) are outside the configured universe.
- **ILM1.DE** (Medios): SDAX deletion, market cap below the $500m floor.
- **JEN.DE**: Capital Markets Day already held 2026-12-03; the +5.6% move on the day faded by
  12-05 and no forward dated event remains in the window.

## Removed or expired
Nothing new was removed, because nothing was active. The five terminal objects keep the status
their last review gave them:
- **TUI1.DE** — expired 2026-11-22. Its FY2026 results fall on 2026-12-09, inside this window, and
  it is still not reopened: no new evidence, no structure, and the issuer page could not be
  re-checked. Reopening on imminence alone would be the sunk-cost continuation the 11-22 review
  explicitly refused. A post-results thesis requires post-results evidence.
- **PATH** — expired 2026-11-15. The 2026-12-03 earnings have now passed; still no new object.
- **FTK.DE** — invalidated 2026-09-20. **LW** — expired 2026-09-20. **CELC** — archived 2026-08-10
  against the closed trade 2026-0004.

## Sources used
Primary sources: **none opened** — see the blocking limitation above.

Repository (canonical): `data/research_snapshot.csv` + `.meta.json` (regenerated this run,
archived as `research/snapshots/research_snapshot-2026-12-06.csv`); `data/eu_quote_history.csv`;
`data/scanner_signals.csv`; `data/market_regime.csv`; `data/recommendations.csv`;
`data/recommendation_reviews.csv`; `research/recommendation-book.md`; `trades.csv`;
`data/proposals.csv`; `research/scans/scan-2026-12-05-0324.md`;
`research/scans/scan-eu-2026-12-05-0028.md`; `research/candidates-2026-10-25.md` through
`research/candidates-2026-11-22.md`; `RESEARCH_BRIEF.md`, `RISK_RULES.md`, `config/risk.toml`,
`SETUPS.md`, `ETORO_TRADEABILITY.md`, `research_method/*`.

Reputable secondary (via WebSearch, lead-generating only): [Deutsche Börse December index review
summary](https://www.netz-trends.de/mdax-befesa-suss-microtec-dezember-2026/); [Befesa MDAX return
and FY26 EBITDA
guidance](https://news.europawire.eu/befesas-return-to-germanys-mdax-comes-with-record-earnings-outlook-and-lower-leverage/2026/12/05/13/31/05/192268/);
[SentinelOne fiscal Q3 2027
figures](https://www.stocktitan.net/news/S/sentinel-one-announces-third-quarter-fiscal-year-2027-financial-w1mv74oo1pl1.html);
[SentinelOne Q3 reaction and
buyback](https://www.mexc.com/learn/article/why-sentinelone-s-stock-up-q3-fy2027-earnings-guidance-buyback);
[SentinelOne December 4 close and market
cap](https://www.fool.com/investing/2026/12/04/here-is-why-sentinelone-stock-surged-on-friday/);
[SentinelOne quote page](https://stockanalysis.com/stocks/s/); [Summit HARMONi-3
reaction](https://247wallst.com/investing/2026/12/01/summit-therapeutics-stock-nearly-doubled-after-its-drug-beat-keytruda/);
[Summit safety and valuation
context](https://simplywall.st/stocks/us/pharmaceuticals-biotech/nasdaq-smmt/summit-therapeutics/news/summit-therapeutics-smmt-posts-phase-iii-win-is-the-stock-no);
[December 2026 PDUFA calendar](https://www.pdufa.bio/calendar); [December 2026 FDA target-date
round-up](https://www.newswire.ca/news-releases/a-run-of-fda-target-dates-fills-the-biotech-calendar-from-late-november-to-year-end-884182862.html);
[PDUFA December listing](https://biotechsign.com/calendar); [December 2026 earnings weeks by
market cap](https://getbreakaway.com/earnings/2026-12); [Carl Zeiss Meditec financial
calendar](https://www.marketscreener.com/quote/stock/CARL-ZEISS-MEDITEC-AG-435842/calendar/);
[Gerresheimer Q3 preliminary
figures](https://www.ad-hoc-news.de/boerse/news/corporate-news/gerresheimer-stock-posts-8-prozent-q3-growth-as-margins-narrow/70449996);
[Energiekontor calendar](https://www.marketscreener.com/quote/stock/ENERGIEKONTOR-AG-435840/calendar/);
[Jenoptik Capital Markets Day 2026](https://www.jenoptik.com/sites/cmd-2026).

**NO NEW TRADE.** Evidence gaps, stated plainly: no primary source was opened for any lead; no
eToro tradeability was verified for any lead; no external structured market data was obtainable,
so only S, SMMT (snapshot) and AFX.DE (EU quote history) have dated price/liquidity rows; consensus
revisions, financing/dilution, insider and short positioning were not checked for any name. No
changes were made to `trades.csv` or `data/proposals.csv`.
