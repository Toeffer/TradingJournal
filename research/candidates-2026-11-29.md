# Weekly Research and Decision Review — 2026-11-29
DRAFT for human review. Not financial advice.

## Run metadata
- Model / research mode: Claude Opus 5 (`claude-opus-5`), scheduled Claude Code run. Continuity-first, **catalyst-first** discovery. The skeptical red-team pass was run in-session by the same model; no independent second research channel was available, so it is not an independent red team this week.
- Repository commit: `a68c0a8738e744cfd85fcb4ea86500af7d27fae9`.
- Input snapshot: `data/research_snapshot.csv`, regenerated and archived this run via `build_research_snapshot.py --archive`; SHA-256 `564467de230c68e0f3429fa65168d4b551a892a28f1b2f963063c07841a81334`; generated 2026-11-29T21:35:42Z; **0 rows** (sixth consecutive empty weekly snapshot). Archive copy: `research/snapshots/research_snapshot-2026-11-29.csv`.
- Prior reports reviewed: 2026-10-25, 11-01, 11-08, 11-15, 11-22 plus manifests for 11-15 and 11-22, the rolling registry, the append-only review ledger and `research/recommendation-book.md`. Six-week coverage is limited by what is committed (no reports exist between 09-20 and 10-25).
- Active recommendations reviewed: **0** (all five registry objects are terminal: CELC archived, FTK.DE invalidated, LW expired, PATH expired, TUI1.DE expired). Open positions reviewed: **0** — every row in `trades.csv` has `status=closed`. Proposals: `data/proposals.csv` is empty.
- Discovery: 11 new leads (5 XETRA/EU, 6 US) plus 2 carry-over objects re-examined, 13 recorded in the manifest. Scanner leads available: **0** — five consecutive EU scanner runs (Nov 24–28) scored 46 XETRA/LSE tickers each with zero alerts and zero watchlist rows, and the newest US row in `data/scanner_signals.csv` is GRAB dated 2026-11-06, outside the 7-day lookback. No padding.
- Classifications: **0 ACTIONABLE / 0 EARLY_WATCH / 13 REJECT**. Earnings-driven Actionable: 0 of max 2. Special situations: 0 of max 1.
- Market regime (repository, 2026-11-28T03:39:47+01:00): **defensive** — SPY 728.86 against a 757.26 50-day average, breadth 17.0% above the 20-day average, cross-asset score −1.
- Next five trading sessions (Nov 30 – Dec 4): **NO NEW TRADE**.

## Run-blocking evidence failure — read this first
This session's network policy refuses every external host except GitHub. A direct probe of 14 hosts in this
session returned HTTP 403 on CONNECT at the egress proxy for `www.sec.gov`, `stockanalysis.com`,
`finance.yahoo.com`, `query1.finance.yahoo.com`, `www.nasdaq.com`, `www.etoro.com`,
`www.deutsche-boerse.com`, `stoxx.com`, `www.tuigroup.com`, `ir.uipath.com`, `www.aurubis.com` and
`investors.gapinc.com`; only `api.github.com` answered. The Quartr MCP server exposes only
`list_keyword_matches` here, not company, filing or event lookup.

Consequences, stated plainly rather than buried:

1. **No catalyst date can reach `verified` status.** `research_method/verification.md` requires the
   synthesizing pass to open the primary source itself; a search summary explicitly cannot verify a date.
   Every date below is `secondary_only` at best.
2. **No eToro tradeability can be verified**, and `ETORO_TRADEABILITY.md` makes that a hard gate.
3. **No dated structured market data exists** — the canonical snapshot is empty and no provider is reachable —
   so no price, market cap, liquidity tier, support level, stop or R calculation could be computed from evidence
   rather than invented.
4. Therefore **no lead can legally be ACTIONABLE or EARLY_WATCH this week**, regardless of merit. This week's
   `NO NEW TRADE` is not a judgement that nothing was interesting; it is forced by the evidence standard.
   Four of the thirteen rejections (SZU.DE, S92.DE, KTN.DE, GNSS) would have failed on their own merits anyway.

This is an infrastructure problem, not a research conclusion, and it will repeat every week until the
environment's network policy allows issuer IR domains, `sec.gov`, a dated market-data provider and
`etoro.com`. Until then the routine can generate leads but cannot promote any of them.

## Prior recommendation audit
| Ticker | First mentioned | Previous action | Since mention | Trigger result | New status | This week |
|---|---|---|---|---|---|---|
| TUI1.DE | 2026-11-01 at €6.956 | remove (expired 11-22) | €6.86 at the 11-20 close, −1.4% | No trigger was ever defined in four reviews | expired (unchanged) | Stays terminal; re-examined and rejected as a new lead |
| PATH | 2026-11-08 at $13.00 | remove (expired 11-15) | $13.27 at the 11-06 close, +2.1% | No trigger was ever defined | expired (unchanged) | Stays terminal; re-examined and rejected as a new lead |
| CELC | 2026-08-09 | remove (archived 08-10) | Linked trade 2026-0004 closed 2026-07-09 at 108.00, +34.32 EUR / +4.04R | n/a | archived (unchanged) | No action |
| FTK.DE | 2026-09-06 at €37.74 | remove (invalidated 09-20) | €30.18 at the 09-18 reference, −20.0% | No trigger was ever defined | invalidated (unchanged) | No action |
| LW | 2026-09-13 at $47.37 | remove (expired 09-20) | $42.01 at the 09-18 reference, −11.3% | No trigger was ever defined | expired (unchanged) | No action |

No recommendation was active entering this run, so no status changed and **no review row was appended**.
`data/recommendations.csv` and `data/recommendation_reviews.csv` are unchanged; the archive
`research/decisions/decisions-2026-11-29.csv` is header-only with `row_count: 0`, which is the correct
immutable record of a week with no decisions to make.

Two carry-over objects deserve explicit discipline rather than silence, because both of their catalysts are
now closer than when they were retired — the moment a stale watch is most tempting to restart:

- **TUI1.DE** — FY2026 results are now 10 days out (2026-12-09 per the November 22 report's then-verified
  issuer source). The watch expired on November 22 after four reviews in which no trigger, stop or target was
  ever defined. Nothing new arrived this week, and no primary source could be re-opened. The first-mention
  clock is not reset.
- **PATH** — fiscal Q3 2027 results are now reported as 4 days out (2026-12-03). The watch expired on
  November 15. A nearing binary earnings date is not new evidence and is not a setup. Not resurrected.

## Existing positions
No `status=open` row exists in `trades.csv`, so there is no `manage` recommendation and no management review
this week. Nothing in this run implies any execution, stop change or size change. The journal's 18 closed
trades are unchanged.

## Coming-week decision sheet
**NO NEW TRADE** for 2026-11-30 through 2026-12-04. No `enter_if_triggered`, and not even a defensible
`wait_pullback` or `monitor`: a monitor row still requires a verified catalyst, and none could be verified.
`data/proposals.csv` stays empty.

The honest decision load is zero. The two leads below are what the next run should verify first, listed as
deferred research rather than as actions.

### NDA.DE — Aurubis AG — DEFERRED (re-verify first)
- Recommendation ID / continuity: none created. A lead that cannot be verified does not enter the registry.
- Reported catalyst: FY2025/26 annual report on **2026-12-02** (3 days away, inside the actionable horizon),
  from a search summary of Aurubis' own Q2 interim report plus a MarketScreener calendar row. Neither page
  could be opened: `secondary_only`.
- Why not now: date unverified, eToro availability unverified, no dated price, market cap, liquidity or
  structure. Four of the five things a `trigger_ready` row needs are missing, and the fifth (the event) is
  three days away — too close to build and confirm a structure-based trigger even with full data.
- Promotion condition: open `aurubis.com` IR and confirm the date and mechanics; confirm the XETRA ordinary
  share on eToro Germany; obtain a dated 20-session price/volume history. Only then does a setup question arise.

### HBH.DE — Hornbach Holding — DEFERRED (Early Watch window)
- Recommendation ID / continuity: none created.
- Reported catalyst: Q3 quarterly statement on **2026-12-22** (23 days away — the Early Watch band), from a
  search summary of Hornbach's IR calendar, which the search itself flagged as an older copy of the page.
- Why not now: `secondary_only` date, plus a real liquidity doubt — Hornbach's XETRA turnover is plausibly at
  or below the USD 5m non-US preferred floor in `ETORO_TRADEABILITY.md`, which no reachable source could
  measure. A conditional-watchlist name needs *better* evidence than a main-shortlist name, not worse.
- Promotion condition: verified date from the issuer, a dated average-daily-value measurement above the
  applicable tier, and verified eToro availability.

## New research
Full evidence for all 13 objects is in `research/manifests/candidates-2026-11-29.json`.

- **NDA.DE — Aurubis** (XETRA/EUR, routine): strongest new EU lead; see above. Did not displace anything
  because nothing was in the book to displace, and it cannot enter on `secondary_only` evidence.
- **HBH.DE — Hornbach Holding** (XETRA/EUR, routine): Early Watch-shaped date, liquidity doubt; see above.
- **SZU.DE — Südzucker** (XETRA/EUR, routine): rejected on its own merits. The next quarterly statement on its
  calendar is 2027-04-26 and the only nearby aggregator row (2026-10-08) is past — nothing inside 42 days.
- **S92.DE — SMA Solar Technology** (XETRA/EUR, routine): rejected on its own merits. Q3 released 2026-11-12
  (past), next annual unscheduled (prior year 2026-03-26); market cap also likely below the $500m floor.
- **KTN.DE — Kontron** (XETRA/EUR, routine): rejected on its own merits. Q3 released 2026-11-05 (past), no
  date inside the horizon, and no current structure — five EU scanner runs, zero alerts.
- **SIG — Signet Jewelers** (NYSE/USD, routine): rejected twice over. Three conflicting Q3 dates
  (Dec 1 / Dec 2 / Dec 8, one page calling the same date both "Confirmed" and "estimated") and no issuer
  timing release reachable; and even a correct date only defines a binary event with a reported ±14.4%
  implied move, which `RISK_RULES.md` and `SETUPS.md` both exclude from anticipation.
- **GTLB — GitLab** (NASDAQ/USD, routine): aggregator-only 2026-12-01 date on a projected calendar;
  pre-earnings anticipation in a high-multiple software name during a defensive regime.
- **WGO — Winnebago Industries** (NYSE/USD, routine): aggregator-only date somewhere in Dec 16–18, with the
  search itself noting that window's coverage is thin; no way to check the $25m dollar-volume floor.
- **CALM — Cal-Maine Foods** (NASDAQ/USD, routine): 2027-01-06 would sit in the Early Watch band, but every
  source is a third-party projection and one says outright to wait for the company to confirm.
- **GBX — Greenbrier** (NYSE/USD, routine): date conflict straddles the horizon boundary — 2027-01-01
  (33 days, simultaneously "Confirmed" and "TBA" on sibling pages) versus 2027-01-14 (46 days, outside the
  discovery horizon) — while the only filing-derived date in the results, 2027-01-06, is the **annual meeting**,
  not an earnings release. Exactly the confusion the verification gate exists to catch.
- **GNSS — Genasys** (NASDAQ/USD, routine): rejected on the hard universe filter regardless of verification —
  a micro-cap far below the $500m `MARKET_CAP_MIN` with nothing near $25m average dollar volume. Recorded to
  show the lead was seen and screened rather than missed.
- **TUI1.DE** and **PATH**: carry-over objects re-examined and rejected; see the audit above.

One structural lead was examined and produced **no candidate object**: search results indicate STOXX has
scheduled the next DAX/MDAX/SDAX review for **2026-12-03** (effective date not published — the commonly cited
2026-12-21 is an inference from the "Monday after the third Friday" rule, not a stated date). `stoxx.com` and
`deutsche-boerse.com` are both blocked here, so neither the review date nor any ticker-level
addition/deletion could be verified. Positioning before an unpublished index decision is anticipation, not a
`special-situation` mechanism, so no ticker enters the manifest on this basis. If the network policy is fixed,
the post-announcement window is a legitimate thing to study — after the notice is published, not before.

## Removed or expired
Nothing was removed this run; the five terminal registry objects (CELC archived; FTK.DE invalidated; LW,
PATH, TUI1.DE expired) keep their existing terminal status and are retained for outcome analysis. No
registry row was added, edited or deleted.

## Sources used
No primary source could be opened this run — see the evidence-failure section. In source-hierarchy order,
what was actually used:

1. **Repository (authoritative here):** `data/research_snapshot.csv` + `.meta.json` and
   `research/snapshots/research_snapshot-2026-11-29.csv`; `data/recommendations.csv`;
   `data/recommendation_reviews.csv`; `research/recommendation-book.md`; `trades.csv`;
   `data/proposals.csv`; `data/market_regime.csv`; `data/scanner_signals.csv`;
   `research/scans/scan-eu-2026-11-24-0236.md` … `scan-eu-2026-11-28-0111.md`; prior reports
   `candidates-2026-10-25.md` … `candidates-2026-11-22.md` and manifests for 11-15 and 11-22;
   `RESEARCH_BRIEF.md`, `RISK_RULES.md`, `SETUPS.md`, `ETORO_TRADEABILITY.md`, `research_method/*`.
2. **Web search summaries (leads only, nothing opened):** Aurubis interim report and MarketScreener calendar;
   Hornbach Holding IR financial calendar; Südzucker IR financial calendar; MarketScreener calendars for SMA
   Solar and Kontron; earnings-calendar aggregators (EarningsWhispers, TipRanks, Investing.com, Public.com,
   nextearningsdate.com, StockInvest) for SIG, GTLB, WGO, CALM, GBX; a Genasys Form 8-K exhibit for the
   Dec 15 release; STOXX/Deutsche Börse index-review coverage; US market-context coverage of the
   November correction (S&P 500 roughly −11.6% from its 2026-10-06 high to its 2026-11-20 low, then a partial
   rebound, trading below its 50-day average).
3. **Session diagnostics:** a 14-host egress probe showing 403 CONNECT for every non-GitHub host tested.

**NO NEW TRADE.** Evidence gaps: every catalyst date (no primary source reachable), all eToro tradeability,
all current prices, market caps, liquidity tiers and 20-session structure, consensus/expectations, and
financing, dilution, insider and short data. No changes to `trades.csv` or `data/proposals.csv`.
