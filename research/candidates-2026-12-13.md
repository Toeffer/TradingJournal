# Weekly Research and Decision Review — 2026-12-13
DRAFT for human review. Not financial advice.

## Run metadata
- Model / mode: Claude Opus 5 (Claude Code cloud session), continuity-first, **catalyst-first** discovery, separate skeptical red-team pass.
- Repository commit: `a354f7c1fee7c74f526e2bb9a43a48ec5040cbc6`.
- Canonical input: `data/research_snapshot.csv`, SHA-256 `564467de230c68e0f3429fa65168d4b551a892a28f1b2f963063c07841a81334`, regenerated for this run at 2026-12-13T21:35:33Z and archived to `research/snapshots/research_snapshot-2026-12-13.csv`. **0 rows** — the snapshot's 7-day scanner lookback found no qualifying signal (newest US scanner row is 2026-12-05).
- Prior reports reviewed: 2026-10-25, 11-01, 11-08, 11-15, 11-22 (committed reports only; **no report exists for 2026-11-29 or 2026-12-06** — the weekly routine did not produce artifacts on those two dates).
- Active recommendations reviewed: **0**. Open positions: **0**. Open proposals: **0**.
- Discovery: 13 leads (7 XETRA/EU, 6 US), European preliminary requirement met (7 ≥ 4).
- Classifications: **0 ACTIONABLE / 0 EARLY_WATCH / 13 REJECT**. Earnings-driven Actionable: 0 of max 2.
- Market regime (`data/market_regime.csv`, 2026-12-12): **defensive** — SPY 705.35 vs 50d MA 748.96, breadth 32.1% above 20d MA, cross-asset score −1/±3.
- Next five trading sessions (Dec 14–18): **NO NEW TRADE**.

### Blocking run limitation — read this first
**No primary source could be opened in this session.** Outbound HTTP from this environment resolved
no external host: `stoxx.com`, `stockanalysis.com`, `www.tuigroup.com` and `www.sec.gov` all failed
identically (`getaddrinfo ENOTFOUND` — outside the session's allowed network domains). Web *search*
worked; web *fetch* did not.

`research_method/verification.md` makes opening the primary source a hard gate: only `verified`
(primary source opened in the synthesizing pass) may support ACTIONABLE or EARLY_WATCH, and a search
snippet "can create a lead but cannot verify a final date." Every catalyst below therefore sits at
`secondary_only` at best, which is REJECT by rule — **not because the theses are weak, but because
this run could not satisfy the evidence standard.** Per `research_method/README.md`, the correct
response is to downgrade rather than compensate with prose, so that is what this report does.

Two names (TUI1.DE, and to a lesser degree the Dec 21 index-review cohort) would plausibly have
reached at least EARLY_WATCH with working network access. They are recorded as leads with explicit
promotion conditions rather than quietly dropped.

## Prior recommendation audit
No recommendation carries a non-terminal status. All five registry objects reached a terminal state
in earlier runs and are **not** reopened or re-reviewed here (re-reviewing a terminal object would
only create hindsight optics).

| Ticker | First mention | Last action | Terminal status | Latest reference | Why it stays closed |
|---|---|---|---|---|---|
| TUI1.DE | 2026-11-01 @ €6.956 | remove (2026-11-22) | expired | €7.442, Dec 12 XETRA (repo history) | Pre-results watch expired without a setup before the Dec 9 event. Price is now +7.0% vs first mention, but that watch is not retroactively reinstated. A post-results thesis is a **new** object — see New research. |
| PATH | 2026-11-08 @ $13.00 | remove (2026-11-15) | expired | not refreshed | Dec 3 earnings already passed; no new verified evidence this run. |
| FTK.DE | 2026-09-06 @ €37.74 | remove (2026-09-20) | invalidated | not refreshed | Thesis invalidated; no new event. |
| LW | 2026-09-13 @ $47.37 | remove (2026-09-20) | expired | not refreshed | Catalyst passed without a setup. |
| CELC | 2026-08-09 | remove (2026-08-10) | archived | n/a | Linked trade 2026-0004 closed and reconciled. |

No registry row and no review row changed this week. `research/decisions/decisions-2026-12-13.csv`
is therefore a zero-row archive, which is the honest record of a week with no active book.

## Existing positions
`trades.csv` contains **no `status=open` row** — the 20 recorded trades are all closed. No
management review is due, and no execution, stop change or size change is implied anywhere in this
report.

## Coming-week decision sheet
**NO NEW TRADE** for December 14–18. No `enter_if_triggered` row exists, and no `wait_pullback` row
with defensible stop/target math survived verification. The active book remains empty; nothing is
promoted into `data/proposals.csv`.

## New research

Thirteen leads were discussed. All are REJECT this week; the first is the one worth re-running first
next week.

### TUI1.DE — TUI AG (XETRA, EUR) — REJECT (highest-value lead)
- **Discovery origin:** lineage of terminal `REC-TUI1-2026-1101` plus the repository's own dated EU
  quote history (`data/eu_quote_history.csv`), not a scanner row.
- **What happened:** the Dec 9 FY2026 results — the exact catalyst the expired watch was built around
  — occurred, and the stock moved hard. Repo history: close €6.808 on Dec 9 → **€7.438 on Dec 10
  (+9.3%) on 11.59m shares versus a ~2–3m typical session**, then €7.246 (Dec 11, partial snapshot)
  and **€7.442 on Dec 12**, the highest close in the recorded window. 20-row average turnover
  ≈ **€19.8m/day**, above the €5m non-US floor.
- **Secondary reporting (not verified, not opened):** search results describe FY26 underlying EBIT of
  €1.28bn at the upper end of the €1.2–1.3bn guidance, revenue ≈ €23.5bn (−3% cc), a proposed
  dividend of €0.18 (from €0.10), FY27 EBIT guidance of **€1.3–1.5bn**, and an AGM on 2027-02-09.
  Coverage is inconsistent on comparatives (prior-year EBIT given as both €1.41bn and €1.35bn), which
  is itself a reason not to treat the numbers as established.
- **Shape it would take:** `post-earnings-drift` — the binary event is behind it, the move is ≥ +5%,
  and both subsequent closes held above the gap's midpoint (≈ €7.12). That is the one setup family in
  `SETUPS.md` that fits a name whose catalyst has already fired.
- **Why REJECT anyway — two independent gates:**
  1. **Evidence.** The issuer release could not be opened (`www.tuigroup.com` unreachable). The
     "raised guidance" precondition for `post-earnings-drift` rests entirely on secondary coverage,
     so `date_status = secondary_only`.
  2. **Levels.** The repo's own price history cannot carry a stop. The Dec 10 gap bar is internally
     impossible — `open 6.884, high 7.756, **low 7.238**` — a low above the open, so the gap-day low
     that the stop must sit beneath does not exist in the data. See the data-integrity note below.
- **Expectations / priced-in:** FY26 EBIT landed inside guidance that was already tightened on
  Sep 22, so the incremental news is the FY27 range and the dividend. A +9% single-session repricing
  into a defensive tape is not evidence of support, and this is the fourth consecutive week TUI has
  been written up without a tradeable structure.
- **Risks:** execution gap on a news-reactive name; fuel, late bookings and geopolitical cost
  pressure flagged in the FY27 commentary; XETRA spread/slippage; eToro availability was verified
  publicly in prior runs but **not re-verified this run**.
- **Red team: REJECT.** Strongest argument: this is a +9% move already made, and the instinct to find
  a way into it the week after a watch expired at the lows is textbook. Buying the second day after a
  gap, with a stop derived from a corrupt bar, manufactures R rather than measuring it.
- **Pre-mortem:** the gap gets filled on the first weak European session, the stop placed "just below
  the gap-day low" turns out to be below a number that never traded, and the loss is larger than 1R.
- **Promotion condition for 2026-12-20:** (a) open the TUI FY26 release and confirm the FY27 EBIT
  range and dividend from the issuer; (b) obtain trustworthy OHLC for Dec 10–18 (gap-day low and
  consolidation high); (c) re-verify eToro tradeability. With all three, a `post-earnings-drift`
  trigger above the consolidation high with a stop below the true gap-day low becomes constructible.

### Dec 21 index-review cohort — REJECT (XETRA, EUR)
STOXX announced the December DAX-family review on **2026-12-03**, effective **2026-12-21** (8 days),
per multiple secondary reports; `stoxx.com` could not be opened, so the notice itself is unverified.
`special-situation` requires the mechanism **and** date verified from a primary source.

- **BFSA.DE — Befesa:** promoted SDAX → MDAX. Not in `scanner/universe_eu.txt`, so the repository has
  **no dated price or liquidity row for it at all**; secondary snapshots suggest ≈ €39.90 without a
  timestamp. Red team: the announcement is ten days old, index funds trade the Dec 18 close, and one
  outlet notes the shares are already +48% over twelve months — entering now is buying in front of a
  fully public flow event whose usual sequel is mean reversion. Pre-mortem: inclusion completes and
  the stock gives back the front-run premium the following week.
- **GXI.DE — Gerresheimer:** returns to SDAX after an April removal. Same gates: no repo market data,
  no opened notice. "Re-admitted to an index after a collapse" is not a thesis; the April removal is
  the more informative fact.
- **SMHN.DE — SUSS MicroTec:** demoted MDAX → SDAX, i.e. the forced-selling side. No repo data, no
  opened notice, and a short-side expression is not established as available on the account.
- **ADN1.DE (adesso, SDAX addition), EKT.DE (Energiekontor) and MDG1.DE (Medios) (deletions)** were
  screened out at discovery: no repo market data, liquidity below the preferred non-US floor on any
  reasonable estimate, and no primary source available.

### LHA.DE — Deutsche Lufthansa (XETRA, EUR) — REJECT
Discovery origin: repo EU quote history. Closed **€9.298 on Dec 12**, the highest close in the
recorded window, +5.2% over five rows, 20-row turnover ≈ **€30.1m/day**. Rejected for three separate
reasons: no verified forward catalyst inside 21 days (the move is a one-session, 9.77m-share
repricing with no event attached in any source I could open); market cap sits in the **$10–50bn
larger-cap exception bucket**, and `ETORO_TRADEABILITY.md` requires the exception to be *earned* by
being clearly the best available setup — it is not, in a defensive regime, on day one of a move; and
the structure would again rest on the same unreliable H/L fields. Red team: REJECT — breakout on
unverified news is the pattern that produced trades 2026-0013 and 2026-0016.

### HAG.DE — Hensoldt and R3NK.DE — Renk Group (XETRA, EUR) — REJECT
Discovery origin: repo EU quote history. HAG €94.18 (+18.6% over 20 rows, within 0.4% of the window
high, ≈ €23.6m/day); R3NK €37.41 (+13.9%, within 1.8% of the window high, ≈ €13.5m/day). Both fail
the same gate: **no verified catalyst inside the 21-day window** — the move is European defence
sector sympathy, which `research_method/red_team.md` names explicitly as a disqualifier ("merely a
high-beta, sector-sympathy, scanner, or thematic move"). HAG also likely sits in the exception
bucket. Pre-mortem: the sector trade unwinds on a single headline and both gap through any stop
together, which would also breach the two-per-sector limit if taken as a pair.

### US leads — REJECT
No US name has a current structured market-data row anywhere available to this run: the snapshot is
empty, the newest scanner signal is **2026-12-05** (outside the 7-day lookback), and no market-data
host could be fetched. That alone fails the "non-rejected candidate needs at least one structured
market-data source" requirement, before the primary-source gate is considered.

- **WOR — Worthington Enterprises (NYSE, USD):** Q2 FY2027 results indicated for **Dec 15** by
  secondary earnings calendars only; the calendars disagree with each other on that day's reporters.
  Core-cap, but `secondary_only` date, no price data, no setup. Red team: REJECT.
- **WGO — Winnebago Industries (NYSE, USD):** results indicated for **Dec 18**, same calendars, same
  failure. Red team: REJECT.
- **MLYS — Mineralys Therapeutics (NASDAQ, USD):** lorundrostat PDUFA target **Dec 22** (9 days).
  The IR release and 8-K appeared in search results but could not be opened. Beyond the evidence
  gate, this book has already tested pre-PDUFA anticipation twice on VERA (trades 2026-0005 and
  2026-0018) and lost 1R each time, the second at full €150 rather than the €75 binary half-size
  `RISK_RULES.md` requires. Red team: REJECT — "has the same thesis already failed in the rolling
  book?" is answered yes, twice, and nothing verified is different.
- **PRAX — Praxis Precision Medicines (NASDAQ, USD):** relutrigine PDUFA **Dec 27**, ulixacaltamide
  **Jan 29**; both `secondary_only`. The January date would fall at day 47, outside the 42-day
  discovery horizon. Red team: REJECT.
- **COGT — Cogent Biosciences (NASDAQ, USD):** **catalyst removed, not merely unverified.** On
  Dec 7 the company said the FDA will require a REMS for bezuclastinib in NonAdvSM and that the
  **Dec 30 PDUFA date is expected to be extended**; the shares fell about 30% after hours. The event
  this lead existed for no longer sits inside the window. Red team: REJECT — and this is discovery
  working correctly: a stale aggregator calendar still lists Dec 30.
- **DYNE — Dyne Therapeutics (NASDAQ, USD):** DYNE-251 PDUFA indicated for **Jan 21** — day 39, which
  is the Early Watch band (22–42). This is the single lead whose horizon fits Early Watch, and it
  fails purely on evidence: aggregator-sourced date, no opened primary source, no market data.
  Red team: REJECT, revisit next week.

**Market-cap-excluded context (not leads):** ORCL, MU, NKE, HEI, NDSN, DRI, CCL, LEN and ACN report
inside the decision window but are above the $50bn exclusion or are crowded headline names;
they are recorded as tape context only.

## Removed or expired
Nothing was removed this week, because the active book was already empty when the run began. The five
terminal objects (TUI1.DE expired, PATH expired, FTK.DE invalidated, LW expired, CELC archived)
retain their statuses and their history.

## Data-integrity findings (repository, not market)
Two defects materially limited this run and are worth fixing before the next one.

1. **`data/eu_quote_history.csv` cannot support structure-based levels.** Measured across the file:
   - **261 rows (2.3%)** have `high < max(open, close)` and **287 rows (2.5%)** have
     `low > min(open, close)` — internally impossible bars. **TUI's Dec 10 gap bar is one of them**,
     which is precisely why no stop could be placed this week.
   - **Phantom sessions:** in the last 25 rows per ticker, 222 consecutive row-pairs share an
     identical high/low/close, concentrated on five dates — **2026-11-17, 11-24, 12-01, 12-05 and
     12-08** — each affecting 42–46 of the 46 tickers. One duplicated session per week means a
     20-*row* window covers roughly 16 real sessions, so any "20-day high" computed from this file is
     not a 20-day high.
   - **2026-12-11 is a partial snapshot, not a session:** 32 of 46 tickers show sub-10,000-share
     volume (TUI: 404 shares). It should be excluded from any window calculation.
2. **The canonical snapshot has been empty for months.** `data/research_snapshot.csv` has produced
   0 rows in every run back to at least September. The cause is visible: the 7-day scanner lookback
   finds nothing because `data/scanner_signals.csv` has recorded only **9 signals since August** and
   nothing since 2026-12-05, while the scanners themselves run many times a day and report
   "0 candidates ≥ 60". Either the scoring threshold is mis-calibrated for a defensive tape, or the
   universe is too narrow — but as configured, the routine's canonical structured input is
   permanently empty, which is why five consecutive weeks have reported "no canonical structure
   exists."

A third, procedural gap: **no weekly artifacts exist for 2026-11-29 or 2026-12-06**, so the rolling
six-week continuity requirement is being met against four reports, not six.

## Sources used
Primary sources: **none opened — all outbound hosts unreachable from this session** (`stoxx.com`,
`stockanalysis.com`, `www.tuigroup.com`, `www.sec.gov`).

Repository (dated, structured): `data/eu_quote_history.csv` through 2026-12-12 (46 XETRA tickers,
247 days); `data/market_regime.csv` through 2026-12-12; `data/scanner_signals.csv`;
`research/scans/scan-2026-12-12-1130.md` and `research/scans/scan-eu-2026-12-12-0922.md` (both: zero
candidates ≥ 60); `data/research_snapshot.csv` (0 rows, SHA-256 above);
`research/snapshots/research_snapshot-2026-12-13.csv`; `data/recommendations.csv`;
`data/recommendation_reviews.csv`; `trades.csv`; prior reports 2026-10-25 through 2026-11-22.

Secondary (leads only, none verifying a date): Investing.com and ad-hoc-news coverage of TUI's FY26
results; finanzen.net, stock3 and ntg24 coverage of the STOXX December review; Earnings Whispers,
Kiplinger and TheStreet earnings calendars for Dec 14–18; pdufa.bio, PharmaWire, BiotechSign and
dansfera PDUFA calendars; GlobeNewswire/Seeking Alpha/HCPLive coverage of the Cogent REMS update.

**NO NEW TRADE.** Evidence gaps this week are structural, not marginal: no primary source could be
opened, no US market data was obtainable, and the EU price history cannot carry a stop. No changes
were made to `trades.csv`, `data/proposals.csv`, `data/recommendations.csv` or
`data/recommendation_reviews.csv`.
