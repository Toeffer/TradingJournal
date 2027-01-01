# Journal commands and ownership

Python 3.11 and 3.12 are supported. From the repository root:

```console
python -m pip install -e ".[dev]" -c constraints.txt
tj validate --json
python -m pytest -q
```

`tj --root PATH` selects another journal checkout. Mutation commands take
`--input request.json` (or `--input -` for stdin), `--idempotency-key KEY`,
`--dry-run`, and `--json`. Reusing a key with the same request returns the saved
result; a different request with the same key fails. Dry runs do not consume keys.
Treat JSON numbers representing money or prices as strings to preserve decimals.

## Record explicitly confirmed activity

```console
tj trade open --input open.json --idempotency-key broker-open-123 --dry-run
tj trade open --input open.json --idempotency-key broker-open-123
tj trade stop --input stop.json --idempotency-key broker-stop-123
tj trade close --input close.json --idempotency-key broker-close-123
tj trade correct --input correction.json --idempotency-key correction-123
```

An opening request contains `confirmed: true`, `ticker`, `instrument_id`,
`exchange`, `quote_unit`, `direction`, `entry_price`, `stop_price`, `target_price`
when known, `position_size`, `date_opened`, `opened_at`, `setup_type`,
`event_hold_intent`, and `catalyst` (or an explicit non-catalyst rationale).
Other existing journal fields remain supported. `position_size` continues to mean
EUR capital deployed, not shares, risk-to-stop, or broker profit.

Timestamps need UTC offsets. An incomplete real record must explicitly list its
missing facts in `unknown_fields` and supply `unknown_reason`. Identity, entry
price and deployed capital cannot be invented or replaced with unusable values.
Out-of-policy activity remains recordable and receives risk warnings.

A close identifies `trade_id`, sets `confirmed: true`, and supplies known closure
facts: `date_closed`, `closed_at`, `exit_price`, broker `pnl`, `followed_plan`, and
`lesson`. Explicit unknowns remain unknown. The application never derives broker
P&L from capital deployed or guesses FX.

A stop update supplies `trade_id`, `current_stop`, and `reason`. It preserves the
initial stop used for R. A correction supplies `trade_id`, a `changes` object, and
`reason`. Correcting `stop_price` explicitly corrects the initial-stop fact;
ordinary stop movements use the stop command. Before/after values are retained in
`data/audit_history.json`. Captured rule files live in `data/rule_versions/`.

## Proposals and simulation

```console
tj proposal add --input proposal.json --idempotency-key idea-123
tj proposal cancel --input cancellation.json --idempotency-key cancel-123
tj proposal link --input link.json --idempotency-key link-123
```

Proposals require the configured setup, a thesis, entry/stop/target, minimum R,
`instrument_id`, `calendar` (`XNYS`, `XETR`, `XLON`), `quote_unit`, `created_at`,
`trigger_type` (`stop`, `limit`, `close_confirmed`), `trigger_expiry`, and
`entry_boundary`. The boundary is a maximum long fill or minimum short fill.
Holding periods count sessions, including the entry session. Keep passes as
untraded proposals. Linking requires existing matching ticker/direction records
and updates the trade reference and proposal together.

Simulation uses completed daily bars, actual gap fills and the initial risk from
the simulated fill. Stops take precedence when a bar is ambiguous; the ambiguity
is recorded. A close-confirmed trigger fills at the next session's open.
Date-only legacy ideas become eligible at the next session and disclose that
assumption. Free-text legacy triggers remain unsimulatable. Pre-event exits use
the final session strictly before the event date. Simulation never creates trades.

## Versioned outcomes

```console
tj outcomes update --input outcomes.json --idempotency-key outcomes-run-123
tj outcomes recalculate --input recalculation.json --idempotency-key recalc-123
```

An outcome request has `items`: each item supplies a recorded `observation`,
`history`, and `horizon`, or a recorded `proposal` and `history`. The retained
provider-input files show the history contract. Simulation additionally requires
a documented `proposal_factor` for the proposal's initial price basis. Requests
may supply an offset-aware `as_of`. Recalculation requires an unused
`calculation_version` and a reason. Terminal results are immutable within a
version. Inputs and old/new comparisons are retained under `data/outcome_inputs/`
and `research/recalculations/`.

Returns cover 1/3/5/10/21 exchange sessions and exclude dividends, fees and FX.
Finalization is 06:00 exchange-local on the following calendar day and requires a
fresh historical fetch. A missing target-session bar never shifts the horizon.
See [provider conventions](PROVIDERS.md) for split and currency handling.

The imported baseline contains 41 legacy peak-selected observations and 189
original returns. The initial recalculation records 205 eligibility results;
missing historical identity/quote-basis facts remain unavailable. Resolve those
facts with documented evidence before requesting a new calculation version.
Historical broker P&L is unchanged.

## Research and matched model inputs

```console
tj research prepare --input discovery.json --idempotency-key research-week-123
tj research finalize --input reviewed.json --idempotency-key finalize-week-123
tj report all
```

Discovery is an object with a `candidates` array containing tickers and discovery
context. Scanner membership or score is not required. Preparation includes active
recommendations and open positions, enriches available provider data, records
missing evidence, and freezes a content-addressed dataset. All compared models
receive that same dataset, repository revision, rule/method hashes and review
history. `fixtures` is reserved for explicitly labeled offline test data.

Finalization accepts schema version 2, `dataset_hash`, a portable unique `run_id`,
and exactly one decision per frozen candidate. Categories are `upcoming_event`,
`completed_event`, and `price_structure`. Decisions are `ACTIONABLE`,
`EARLY_WATCH`, and `REJECT`. Rejection reasons distinguish `unavailable_data`,
`failed_evidence`, `liquidity`, `setup`, and `risk`. Evidence identifies an HTTPS
URL, `source_type` (`primary`, `market`, `secondary`), and offset-aware
`verified_at`. Event setups need verified primary evidence. Completed-event
setups also need `completed_event_evidence` and `formation_at`.

Actionable candidates need the full proposal-quality contract. Existing 21/42-day
upcoming-event windows, setup definitions and configured risk gates remain in
force. New entries cannot be generated from a rejection. Preparation does not
invent entry levels or fill missing fundamentals.

Include `recommendation_changes` and matching new `reviews` when changing the
registry. Their `source_report` is `research/research-RUN_ID.md`. Finalization
validates the registry, links and review chain, then writes the manifest, report,
decision archive, registry, reviews and recommendation book in one transaction.
If rules, open positions or recommendation history changed since preparation,
prepare a new dataset. Old manifests retain their original validation rules.

## Ownership and recovery

`trading_journal.journal` owns actual trade mutations. Research and simulation have
no route to create a real trade. Provider collectors acquire immutable bundles;
the publisher owns automated canonical updates. Reports derive from records.

All local operations share `.tj/writer.lock`. A durable recovery journal holds
staged bytes and checksums for multi-file changes. The next operation recovers an
interrupted transaction before reading. Keep `.tj/transaction.json` after an
interruption; do not remove it to bypass recovery. Concurrent machines must use
the branch publisher rather than sharing an uncoordinated network filesystem.

Old script paths remain available. Scanner entry points now acquire bundles;
temporary `--legacy` mode exists only for workflows awaiting cutover. Backfill
and simulation entry points use the versioned outcome store. Historical helper
functions retained for compatibility describe version-one behavior.

See [rollout and rollback](ROLLOUT.md) before enabling automated publication.
# Research qualification contract

Preparation freezes `qualification_rules` with the existing $500 million–$10 billion
market-cap range and $25 million average traded-value minimum. Qualification requires
`market_cap_usd` and `average_traded_value_usd` in the frozen candidate. Unavailable
fundamentals remain unavailable; analysis cannot replace them with asserted values.
For non-USD data a documented dated conversion is needed before a USD field is supplied.
Each surviving candidate provides `checks.tradeability`, `checks.expectations` and
`checks.risk`, with `status: pass`, a reason, and `evidence_urls` referencing its evidence.
Rejected candidates retain structured reasons and never create a trade.
