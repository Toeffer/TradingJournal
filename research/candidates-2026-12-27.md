# Weekly Research and Decision Review — 2026-12-27
DRAFT for human review. Not financial advice.

## Run metadata
- Model / research mode: Claude Opus 5 (`claude-opus-5`), scheduled weekly run; continuity-first, `catalyst-first` discovery, separate skeptical red-team pass.
- Repository commit: `8d8b5f5aa03ba6b95d7742f7d90df1073da60ac7`, branch `claude/cool-shannon-mds83q`.
- Input snapshot: `data/research_snapshot.csv`, SHA-256 `564467de230c68e0f3429fa65168d4b551a892a28f1b2f963063c07841a81334`, regenerated with `--archive` at 2026-12-27T21:35:16Z — **0 rows**. Archived as `research/snapshots/research_snapshot-2026-12-27.csv`.
- Prior reports reviewed: `candidates-2026-11-22.md` (the newest committed report, 35 days old) and its manifest; the registry and review ledger back to 2026-08-09; digests through `digest-2026-12-21.md`. **No weekly report exists for the five cycles between 2026-11-22 and today** — see "Process failures this run".
- Active recommendations reviewed: 0 active (5 terminal: TUI1.DE, PATH, FTK.DE, LW expired/invalidated; CELC archived). Open positions reviewed: 0 — every row in `trades.csv` is `closed`. Proposals: 0.
- Discovery: `catalyst-first`. 12 preliminary leads (8 US, 4 XETRA), meeting `MIN_EU_PRELIMINARY: 4`. Scanner leads contributed 0 of the 12 because there are none to contribute (see below).
- Classifications: **0 ACTIONABLE / 0 EARLY_WATCH / 12 REJECT**. Earnings-driven Actionable: 0 of a maximum 2. Special situations: 0 of 1.
- Sources opened by the synthesizing pass: **0 primary, 0 structured market-data**.
- Weekly decision for the next five trading sessions (approximately 2026-12-28 to 2027-01-04; exact exchange holiday calendar unverified): **NO NEW TRADE**.

## Process failures this run

This run could not meet the evidence standard, and the reasons are mechanical rather than a matter of judgement. They are recorded here because they, not the shortlist, are this week's actual finding.

1. **The canonical snapshot is empty for the fifth week running.** `build_research_snapshot.py --archive` produced 0 rows. There is no input to produce: the US scanner has recorded no signal above threshold since **2026-12-05** (ticker `S`), the EU scanner's most recent run on 2026-12-22 scored 46 tickers and recorded 0, and `data/finviz_watchlist.csv` holds no manual seeds. The snapshot hash is byte-identical to the one the 2026-11-22 report used, which is the signature of an empty file, not of a stable market.
2. **This session cannot open any primary source or market-data provider.** Its network policy refused every host attempted — `stockanalysis.com`, `www.sec.gov`, `www.morningstar.com`, `www.boerse.de` — with a proxy 403 or DNS failure. Web *search* works and returns summaries; web *fetch* does not work at all. `verification.md` requires the synthesizing pass to open the primary source itself, and `RESEARCH_BRIEF.md` states plainly that a search snippet cannot verify a final date. It therefore could not be done for a single name this week.
3. **The Quartr connector, the one configured primary-source tool, requires re-authentication** and returned a sign-in error. It would have been the natural substitute for the blocked filing and transcript sources.
4. **eToro tradeability could not be verified for any name**, because `etoro.com` is equally unreachable. `ETORO_TRADEABILITY.md` makes verified broker availability a hard gate, so this alone rejects all twelve leads independently of everything above.

The consequence follows from the rules rather than from taste: with `date_status` at best `secondary_only` and no dated structured market-data row for any candidate, nothing may enter the Actionable shortlist or Early Watch, and no entry, stop, target or ≥1.5R can be built on price structure that was never observed. Padding the decision sheet with a pseudo-setup priced off an indicative broker-page quote is precisely what `analysis.md` forbids.

What would fix it: allow `stockanalysis.com` (or an equivalent dated market-data host), `www.sec.gov`, and the issuer IR domains in the session's network settings, re-authorise Quartr in the claude.ai connector settings, and investigate why the scanners have produced nothing for three weeks.

## Prior recommendation audit

| Ticker | First mentioned | Previous action | Since mention | Trigger result | New status | This week |
|---|---|---|---|---|---|---|
| TUI1.DE | 2026-11-01 at €6.956 | remove (expired 2026-11-22) | €6.86 at the last recorded reference | No trigger was ever defined | expired (unchanged, terminal) | none — stays terminal |
| PATH | 2026-11-08 at $13.00 | remove (expired 2026-11-15) | $13.27 at the last recorded reference | No trigger was ever defined | expired (unchanged, terminal) | none — stays terminal |
| FTK.DE | 2026-09-06 at €37.74 | remove (invalidated 2026-09-20) | €30.18 at the last recorded reference | No trigger was ever defined | invalidated (unchanged, terminal) | none — stays terminal |
| LW | 2026-09-13 at $47.37 | remove (expired 2026-09-20) | $42.01 at the last recorded reference | No trigger was ever defined | expired (unchanged, terminal) | none — stays terminal |
| CELC | 2026-08-09 | remove (archived 2026-08-10) | Linked trade 2026-0004 closed +4.04R | n/a | archived (unchanged, terminal) | none — stays terminal |

No recommendation is active, so no recommendation receives a new weekly action and **no review row is appended**. `research/decisions/decisions-2026-12-27.csv` is therefore an empty archive with a header and `row_count: 0`, which is the honest representation of a week in which nothing was decided about anything already in the book. Five terminal objects are retained in the registry for outcome analysis and are not resurrected.

Two of this week's leads touch closed history and are flagged for it rather than quietly re-proposed: **MSM** is the ticker of closed trade 2026-0013 (breakout into fiscal Q3 earnings, −0.31R), and **LW** — expired from the book on 2026-09-20 — appears on third-party calendars again for around 2027-01-01. Neither reopens on this week's evidence.

## Existing positions

No `status=open` row exists in `trades.csv`; all 20 recorded trades are closed. There is no position to manage, no stop to review and no execution implied anywhere in this report.

## Coming-week decision sheet

**NO NEW TRADE.** No `enter_if_triggered` row, and no `wait_pullback` row either — a `wait_pullback` still requires a defensible zone and removal condition derived from observed structure, and no structure was observable this week. Nothing survived verification, so nothing reached the red team with anything left to attack.

## New research

Twelve leads, all rejected. Dates in parentheses are days from this report.

### Early-January US reporters (the only dense catalyst cluster in the window)

- **APOG — Apogee Enterprises** (Jan 6, 10d) — fiscal 2027 Q3 before the open, per a December 16 issuer schedule notice reaching this run only as a repost summary. Indicative last price near $42.45–42.55 on December 18, down from roughly $46–48 in early December. `secondary_only`; no structured market data; eToro unverified. **REJECT.**
- **AZZ** (Jan 6 after close / call Jan 7, 10–11d) — December 15 schedule notice, same evidentiary standing. Quotes found for the same period disagree by roughly 5% ($120.66 against $126.78), which is itself a reason to distrust them as a level source. **REJECT.**
- **AIR — AAR Corp.** (Jan 5 or Jan 6, 9–10d) — aggregators actively disagree on the date and MarketBeat labels its own as estimated. A disputed date with no openable issuer source is the textbook case for `unverified`. **REJECT.**
- **CALM — Cal-Maine Foods** (Jan 6, 10d) — December 4 GlobeNewswire schedule release, repost summary only. **REJECT.**
- **PSMT — PriceSmart** (Jan 6 after close / call Jan 7, 10–11d) — December 1 schedule release, repost summary only; a competing TipRanks entry for the Swiss line PS8 says January 13, which only a primary source could settle. **REJECT.**
- **MSM — MSC Industrial Direct** (Jan 13, 17d) — the single source calls the date both confirmed and estimated from past schedules. Prior-loss ticker; see the audit above. **REJECT.**

Why none of these became a `wait_pullback` either: each is a binary quarterly print inside the actionable window, `RISK_RULES.md` defaults such a trade to `exit_before_catalyst = yes`, and a pre-event entry therefore needs observed support, an observed breakout level, or an observed consolidation to anchor a stop. None was observable.

### Binary FDA decisions

- **DYN — Dyne Therapeutics** (PDUFA Jan 21, 25d) — the best research object of the run. BLA for z-rostudirsen in exon 51 DMD, Priority Review, no advisory committee planned, no decision announced as of this run. 25 days sits in the Early Watch band, but only a `verified` date may enter Early Watch and this one is `secondary_only`. Even verified, it is a binary approval decision: `RISK_RULES.md` caps a hold-through at €75 with an explicit `exit_before_catalyst = no`, and no stop survives an overnight CRL. **REJECT — first name to re-verify once a primary source can be opened.**
- **PRAX — Praxis Precision Medicines** (PDUFA Jan 29, 33d) — ulixacaltamide in essential tremor. Outside the actionable window, and the bear case is concrete rather than hypothetical: the FDA declined to approve the same company's relutrigine in December 2026. **REJECT.**

### European preliminaries (4 of 4 required)

- **SZU.DE — Südzucker** (Jan 14, 18d) — strongest EU lead. The issuer's own financial calendar, as reproduced in its half-year report, schedules the Q1–Q3 2026/27 quarterly statement for January 14, 2027, but the PDF could not be opened and one December article says January 13. Turnover for a name this size sits near or below the €/$5m non-US liquidity floor, which at best makes it a Conditional Watchlist name at High risk. A weak, widely-reported sugar cycle is not an unpriced catalyst. **REJECT.**
- **AOF.DE — ATOSS Software** — a third-party calendar puts preliminary FY2026 figures in "January 2027" with no issuer date; the January release found in search belongs to FY2025. An undated month is a theme, which `discovery.md` rejects outright. **REJECT.**
- **BOSS.DE — HUGO BOSS** — the published calendar ends at the November 3, 2026 Q3 release with no FY2026 date; FY2025 came on March 10, 2026, pointing outside the horizon. The November 2 ad hoc EBIT cut to €250–300m is a known past event. **REJECT.**
- **PUM.DE — PUMA** — the published calendar ends at the October 29, 2026 Q3 statement; the FY2025 analogue was February 26, 2026, beyond the horizon. **REJECT.**

The European pass was genuinely attempted and genuinely thin: German mid-cap FY reporting clusters from late January onward (SAP is cited for January 28), so the 0–21 day window over the turn of the year contains almost nothing on this side of the Atlantic. That is a calendar fact, not a research shortfall.

### Checked and found empty

- **Index special situations:** the most recent S&P announcement found is dated December 16, 2026 for changes effective December 22. Nothing is pending with an effective date inside the window, so the one `MAX_SPECIAL_SITUATIONS` slot goes unused.
- **Scanner leads:** zero. `MAX_SCANNER_CANDIDATES: 5` could not be filled because `SCANNER_LOOKBACK_DAYS: 7` contains no signals at all.

## Removed or expired

Nothing was removed this week: the book was already empty when the run started. The five terminal objects (TUI1.DE, PATH, FTK.DE, LW, CELC) keep the statuses and reasons recorded at the time and are not re-litigated here.

## Sources used

No primary source and no structured market-data source could be opened from this session; every item below reached the run as a search-engine summary and is recorded in the manifest at that standing.

- Issuer schedule notices, via reposts: Apogee (Business Wire, Dec 16), AZZ (PR Newswire, Dec 15), Cal-Maine (GlobeNewswire, Dec 4), PriceSmart (Dec 1), AAR (date disputed).
- Regulatory/clinical: Dyne BLA acceptance and January 21, 2027 PDUFA date (Jul 20, 2026); Praxis NDA acceptance and January 29, 2027 PDUFA date, plus December 2026 reporting on the relutrigine refusal.
- European issuer calendars, via summaries: Südzucker financial calendar; ATOSS; HUGO BOSS financial releases and events; PUMA financial report.
- Index: S&P Dow Jones Indices press releases of December 4 and December 16, 2026.
- Repository: `data/research_snapshot.csv` (0 rows) and its archived copy, `data/recommendations.csv`, `data/recommendation_reviews.csv`, `research/recommendation-book.md`, `trades.csv`, `data/proposals.csv`, `research/candidates-2026-11-22.md`, `research/scans/scan-2026-12-22..26` and `scan-eu-2026-12-22`, `research/digest-2026-12-21.md`.

**NO NEW TRADE.** Evidence gaps, stated plainly rather than buried: every catalyst date in this report is `secondary_only` or `unverified`; no candidate has a dated structured market-data row; no candidate has verified eToro availability; no expectations or consensus revisions were independently confirmed; no financing, dilution, insider or short-interest check could be run. No changes were made to `trades.csv` or `data/proposals.csv`.
