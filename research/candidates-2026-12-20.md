# Weekly Research and Decision Review — 2026-12-20
DRAFT for human review. Not financial advice.

## Run metadata
- Model / research mode: Claude Opus 5 (Claude Code cloud session); continuity-first, catalyst-first discovery, separate skeptical red-team pass.
- Repository commit: `56f26f517cad81ea9c2936aca13641a8d91eea24`.
- Input snapshot: `data/research_snapshot.csv`, SHA-256 `564467de230c68e0f3429fa65168d4b551a892a28f1b2f963063c07841a81334`, regenerated with `--archive` at 2026-12-20T21:35:47Z. **0 rows.** Archived copy: `research/snapshots/research_snapshot-2026-12-20.csv`.
- Market regime (repository, `data/market_regime.csv` 2026-12-19): **mixed** — SPY 727.31 below the 50-day MA at 742.03, breadth 77.4% above 20-day MA, cross-asset score 1/±3.
- Prior reports reviewed: 2026-11-22, 2026-11-15, 2026-11-08, 2026-11-01, 2026-10-25 plus their manifests, the full review ledger and all decision archives. **The newest prior report is 28 days old — the routine did not produce a report on Nov 29, Dec 6 or Dec 13.**
- Active recommendations reviewed: **0** (registry holds 5 rows, all terminal). Open positions reviewed: **0** (`trades.csv` has no `status=open` row). Proposals: **0**.
- New leads: 12 (5 EU/XETRA, 7 US). Classifications: **0 ACTIONABLE / 0 EARLY_WATCH / 12 REJECT**. Earnings-driven Actionable: 0 of 2 allowed. Scanner candidates: 0 of 5 allowed.
- Weekly decision for December 21–28: **NO NEW TRADE**.

## ⚠️ Verification gate failed for infrastructure reasons — read this first

This session's network policy permitted outbound HTTPS to GitHub only. Every issuer IR
page, regulator page, exchange/index notice and structured market-data provider was
refused at the proxy with HTTP 403 (`this session's network settings don't allow this
host`). Hosts confirmed blocked this run include `stoxx.com`, `www.sec.gov`,
`live.deutsche-boerse.com`, `www.boerse-frankfurt.de`, `ir.immunitybio.com`,
`www.tuigroup.com`, `investors.paychex.com`, `stockanalysis.com`, `finance.yahoo.com`,
`query1.finance.yahoo.com`, `stooq.com`, `data.alpaca.markets` and `www.etoro.com`.
The Quartr primary-source MCP server, the one remaining route to filings and issuer
events, returned `needs you to sign in again` and disconnected.

Web **search** worked, because it is served through the model API rather than session
egress. Under `research_method/verification.md` and the brief's source policy, a search
snippet is explicitly a lead and never a verified date: *"The synthesizing pass must open
the primary source itself."* Nothing could be opened, so:

- no candidate this week can hold `date_status: verified`;
- therefore no candidate may be classified `ACTIONABLE` or `EARLY_WATCH`;
- no dated structured market data (price, market cap, 20-day ADV) could be obtained for
  any name, so no setup math could be built even where a date looked solid;
- **eToro tradeability could not be verified for a single candidate**, which is an
  independent hard rejection under `ETORO_TRADEABILITY.md`.

The method's instruction for this situation is explicit: *"A model that cannot obtain the
required evidence must downgrade or remove the object rather than compensating with more
prose."* All 12 leads are therefore recorded as REJECT with their genuine blocking reason,
and the manifest records `source_counts.opened = 0` and `primary = 0` rather than dressing
search summaries up as opened sources. The leads themselves are logged below so a
network-enabled run can pick them up without repeating the discovery work.

This is a tooling failure, not a market observation. Fixing the egress allowlist (or
re-authorizing Quartr) is the prerequisite for the next run producing anything stronger
than this.

## Prior recommendation audit

| Ticker | First mentioned | Previous action | Since mention | Trigger result | New status | This week |
|---|---|---|---|---|---|---|
| TUI1.DE | 2026-11-01 @ €6.956 | remove (expired 11-22) | — | never triggered | expired (terminal) | no change; stays removed |
| PATH | 2026-11-08 @ $13.00 | remove (expired 11-15) | — | never triggered | expired (terminal) | no change; stays removed |
| FTK.DE | 2026-09-06 @ €37.74 | remove (invalidated 09-20) | — | never triggered | invalidated (terminal) | no change; stays removed |
| LW | 2026-09-13 @ $47.37 | remove (expired 09-20) | — | never triggered | expired (terminal) | no change; stays removed |
| CELC | 2026-08-09 | remove (archived 08-10) | — | n/a | archived (terminal) | no change; stays removed |

All five registry rows are terminal. No non-terminal recommendation exists, so no review
row was due and none was fabricated; `data/recommendations.csv` and
`data/recommendation_reviews.csv` are unchanged by this run, and the December 20 decision
archive is correctly empty.

Two of these — TUI1.DE and PATH — had catalysts that have since passed (December 9 FY26
results and December 3 FY27 Q3 results). Neither is resurrected here. A post-results
thesis for either would need new evidence this run could not obtain, and re-opening a
terminal object on the strength of its own old research is precisely the sunk-cost move
`red_team.md` tells this routine to refuse.

## Existing positions

None. `trades.csv` contains no `status=open` row; the last close was trade `2026-0020` on
2026-07-01. No management review is due and no execution is implied or inferred.

## Coming-week decision sheet

**NO NEW TRADE for December 21–28.** No `enter_if_triggered` row, and no
proposal-quality `wait_pullback` row, survived verification. Nothing is written to
`data/proposals.csv`.

Three independent reasons, any one of which is sufficient:

1. **Verification gate** — no primary source could be opened (see above).
2. **No structure data** — the canonical snapshot is empty (0 rows) and has been for
   every run since September, so no 20-day high, retest level, moving-average distance or
   stop basis exists for any name. Every setup in `SETUPS.md` requires one.
3. **Calendar** — the decision window straddles Christmas. Volume thins, spreads widen and
   the holiday session calendar itself could not be checked against the exchanges, which
   is a poor week to accept slippage on a first entry even if a setup existed.

## New research — the 12 leads (all REJECT this run)

Discovery mode: **catalyst-first**. The scanner contributed nothing: `data/scanner_signals.csv`
holds **0 rows inside the 7-day lookback** (the newest observations are SMMT on 2026-12-02
and S on 2026-12-05, both outside it and both already flagged extended at the time), and the
US and EU scanners recorded zero candidates at or above score 60 on every run from
December 15 through December 19. Per `discovery.md` that is a normal reason to use
catalyst-first rather than to pad with stale rows, and no manual Finviz seeds exist
(`data/finviz_watchlist.csv` is empty).

### Europe — 5 preliminaries (meets the 4-name EU minimum)

Four come from one dated structural event: the Deutsche Börse / STOXX December index
review, announced December 3 and **effective December 21, 2026 — one session away**.

- **BFSA.DE — Befesa SA (XETRA, EUR) — REJECT.** Promoted SDAX → MDAX effective Dec 21.
  Blocking: index notice could not be opened (`stoxx.com`, `live.deutsche-boerse.com` both
  403); eToro availability unverifiable; no dated market cap or ADV obtainable — the only
  price point surfaced was a secondary €39.90 close for December 3. Red team: the addition
  has been public for 17 days, which is long enough for the index flow to be arbitraged; an
  effective date one session out leaves no room for a setup to form, and index membership
  is not itself a thesis. Pre-mortem: buying the index print into the rebalance and holding
  the post-rebalance give-back.
- **SMHN.DE — SUSS MicroTec SE (XETRA, EUR) — REJECT.** Relegated MDAX → SDAX effective
  Dec 21, after joining the MDAX only in June 2026 under fast entry. Same blocking set. The
  only market-cap figure surfaced (~€1.87bn) came from a June announcement page and is
  stale. Red team: forced index selling is dated and public, so the easy side is gone; a
  demotion is also a weak long thesis on its own. Pre-mortem: catching the relegation dip
  before the de-rating finishes.
- **GXI.DE — Gerresheimer AG (XETRA, EUR) — REJECT.** SDAX addition effective Dec 21. Same
  blocking set. Red team: the addition follows a long de-rating; an index technical does
  not repair an operating thesis this run could not examine.
- **ADN1.DE — adesso SE (XETRA, EUR) — REJECT.** SDAX addition effective Dec 21. Same
  blocking set, plus a well-founded concern that adesso sits below the €/$5M non-US daily
  value floor — unverifiable here, and a liquidity floor that cannot be checked is a
  rejection, not a conditional-watchlist entry.
- **STM.DE — Stabilus SE (XETRA, EUR) — REJECT.** Secondary reporting puts a Q1 FY2027
  quarterly statement on **January 25, 2027** (36 days — the Early Watch band). Blocking:
  date `secondary_only`; issuer calendar unreachable. Separately, the secondary €13.52
  share price suggests a market cap well under the $500M core-universe floor, which would
  reject it on the universe gate even with a verified date — but that cap figure is itself
  unverified and should be checked, not assumed, next run.

### United States — 7 preliminaries

- **IBRX — ImmunityBio (NASDAQ, USD) — REJECT. Strongest lead of the week; carry it
  forward.** Multiple independent sources, including the issuer's own newsroom and an
  apparently verbatim press-release reprint, state the FDA accepted the supplemental BLA
  for ANKTIVA + BCG in BCG-unresponsive NMIBC with papillary disease and set a **PDUFA
  target action date of January 6, 2027** (17 days — inside the Actionable window). Blocking:
  `ir.immunitybio.com` returned 403, so the date stands at `secondary_only`, and no dated
  price, cap or ADV could be obtained. Red team: even with the date verified this is a
  binary regulatory decision, and `RISK_RULES.md` caps a hold-through at €75 with an
  explicit `exit_before_catalyst = no`; the journal already shows what pre-PDUFA
  anticipation costs — VERA was entered twice around the same atacicept decision
  (`2026-0005`, `2026-0018`) and stopped out both times, −1.0R and −1.1R, while CELC only
  worked because it was exited eight days *before* its PDUFA. Note also that the FDA had
  previously refused to file this same application, which is a materially different
  risk profile from a clean first-cycle review. Pre-mortem: a pre-decision run-up is
  chased on an unverified date, and a CRL or label fight gaps straight through any stop.
- **PAYX — Paychex (NASDAQ, USD) — REJECT.** Fiscal Q2 results reported for December 22.
  Rejected on the universe gate before verification even matters: Paychex is a
  mega-cap well above the $50B bucket-3 exclusion in `ETORO_TRADEABILITY.md`. Date also
  `secondary_only`.
- **KBH — KB Home (NYSE, USD) — REJECT, and a clean example of why the gate exists.**
  Secondary calendars put Q4 on **December 22, December 17 and December 11** depending on
  which one is read, and one aggregator states the company has not announced a date at all.
  The event may therefore already have occurred — `verification.md` requires confirming
  that it has not, and that check cannot be run without the issuer page.
- **EPAC — Enerpac Tool Group (NYSE, USD) — REJECT.** Fiscal Q1 reported for December 22 by
  a single secondary calendar; no corroboration, nothing openable. Core-universe cap and
  liquidity plausible but unverified.
- **CALM — Cal-Maine Foods (NASDAQ, USD) — REJECT.** Fiscal Q2 reported for January 6
  (17 days), one secondary calendar, explicitly described as an estimate; a follow-up
  search returned no confirmation at all.
- **CMC — Commercial Metals (NYSE, USD) — REJECT.** Fiscal Q1 reported for January 7
  (18 days), one secondary calendar, no confirmation on follow-up.
- **DYNE — Dyne Therapeutics (NASDAQ, USD) — REJECT.** One aggregator listed a PDUFA for
  DYNE-251 in Duchenne on January 21, 2027 (32 days). A targeted follow-up search found
  **no corroborating source whatsoever** — not the issuer, not news, not a second calendar.
  A single uncorroborated third-party calendar row is `unverified`, which is a Reject, and
  it is the weakest lead in the pool rather than a near-miss.

Names deliberately not carried into the pool: Micron and General Mills (listed for Dec 23
by one outlier calendar only, both mega-cap or near it), Constellation Brands and Delta
(Jan 7–8, both in or above the larger-cap exception bucket with no setup to justify an
exception), JPMorgan/Morgan Stanley/Wells Fargo (Jan 14, mega-cap), SAP and Deutsche Bank
(Jan 28, mega-cap), and Insmed and Praxis (Jan 28–29 PDUFAs, 39–40 days, binary, and no
better verified than DYNE). None of these would have displaced a carry-over name — and
with the active book empty, none had to.

## Removed or expired

Nothing removed this run; the book was already empty. No lead entered the registry, because
`analysis.md` is explicit that a REJECT never becomes a registry object.

## What would change the answer

- Restore egress to issuer IR, regulator, exchange/index and market-data hosts, or
  re-authorize the Quartr connector. Until then every weekly run has the same ceiling,
  regardless of what the market is doing.
- Get the snapshot producing rows again. It has been empty since at least September, and
  with it empty no setup in `SETUPS.md` can ever be built — four consecutive reports have
  now cited this as a reason for NO NEW TRADE, which makes it a standing defect rather than
  a weekly observation.
- The missing November 29, December 6 and December 13 reports should be noted in the next
  monthly self-grade; a 28-day gap in a weekly routine is itself a process finding.

## Sources used

No source below was opened; each was surfaced as a search-result summary only, and each is
recorded in the manifest as `reputable_secondary` or `other`, never as `primary`.

- Index review (Dec 21 effective date, Befesa/SUSS MicroTec/Gerresheimer/adesso): STOXX
  December 3 2026 announcement and Deutsche Börse newsroom, both via search summary —
  `https://stoxx.com/stoxx-announces-scheduled-adjustments-to-dax-blue-chip-indices-dec-3-2026/`,
  `https://live.deutsche-boerse.com/nachrichten/auswahlindizes-befesa-steigt-in-den-mdax-auf`.
- IBRX PDUFA January 6 2027: issuer newsroom and press-release reprint via search summary —
  `https://immunitybio.com/immunitybio-announces-fda-acceptance-of-supplemental-bla-for-anktiva-plus-bcg-in-bcg-unresponsive-non-muscle-invasive-bladder-cancer-with-papillary-disease-pdufa-date-set-for-january-6-2027/`,
  `https://www.biospace.com/press-releases/immunitybio-announces-fda-acceptance-of-supplemental-bla-for-anktiva-plus-bcg-in-bcg-unresponsive-non-muscle-invasive-bladder-cancer-with-papillary-disease-pdufa-date-set-for-january-6-2027`.
- US earnings-week leads: `https://www.marketbeat.com/earnings/next-week/`,
  `https://www.stocktitan.net/articles/earnings-calendar-week-of-december-21-2026`,
  `https://pro.thestreet.com/earnings/week/2027-01-04`, `https://www.earningstoday.com/earnings-calendar/daily/2027-01-04`,
  `https://therighttrader.com/earnings-calendar/kbh`, `https://unusualwhales.com/stock/KBH/earnings`.
- January PDUFA leads: `https://catalystalert.io/fda-decision`, `https://www.assyro.com/tools/pdufa-calendar/2027/january`,
  `https://theraradar.com/dashboards/pdufa-calendar/`.
- EU calendar leads: `https://aktiencheck.de/artikel/anleger-kalender-2027-ezb-zinsentscheide-quartalszahlen-termine`,
  `https://www.ad-hoc-news.de/boerse/news/vorboerse/stabilus-aktie-bei-13-52-euro-0-88-prozent-tiefer/70664810`,
  `https://quartalszahlen.info/earnings-season/Q1/2027`.
- Repository (read directly): `data/research_snapshot.csv` + `.meta.json`,
  `data/market_regime.csv`, `data/scanner_signals.csv`, `data/recommendations.csv`,
  `data/recommendation_reviews.csv`, `data/proposals.csv`, `trades.csv`,
  `research/scans/scan-2026-12-{15..19}*.md`, `research/scans/scan-eu-2026-12-1{5,6,7}*.md`,
  and the November 2026 reports and manifests.

**NO NEW TRADE.** No changes to `trades.csv`, `data/proposals.csv`,
`data/recommendations.csv` or `data/recommendation_reviews.csv`.
