# Rollout, evidence and rollback

The source baseline is commit `ee57be9`. `data/migrations/ee57be9-baseline.json`
records committed CSV/JSON hashes, byte counts, row counts and completeness.
Original trade values, research archives and original returns are preserved.
The CRLF trade ledger is exempted from automatic Git normalization; hashed
CSV/JSON artifacts use LF. New snapshot/run archives cannot overwrite different
content under the same name.

## Verify before cutover

1. Install from `constraints.txt` and run the full test suite, lint and `tj validate`.
2. Require the Linux/Windows × Python 3.11/3.12 CI matrix to pass.
3. Create an isolated `codex/journal-fixture/...` branch from the implementation.
   Its CI first runs quality checks, then acquires US/EU bundles using existing
   repository credentials and publishes exclusively to that fixture branch.
   Inspect provider coverage, retained inputs, validation and both publication
   jobs. Failed acquisitions retain diagnostic artifacts and do not publish data.
4. After the fixture cycle succeeds, enable repository variable
   `TJ_V2_PUBLISH=true`. This activates the consolidated schedules and disables
   every superseded writer in the same cutover.

The local Git regression independently creates a temporary fixture branch,
injects a human commit between checkout and push, publishes both markets, and
replays an identical bundle without creating another commit. This is offline
publication evidence, not a substitute for verifying live provider access.

The new writer uses one concurrency group per target branch, `queue: max` and
`cancel-in-progress: false`. GitHub documents queue preservation in its
[concurrency reference](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency).
Every push-conflict retry uses a fresh checkout and the same immutable bundle.
There are at most three retries after the initial attempt. No force push or CSV
conflict resolution occurs. Report/snapshot dependencies run explicitly in the
publisher because bot pushes are not used as a workflow dependency mechanism.

Existing Berlin discovery slots are preserved across CET/CEST. A daily 12:00 UTC
run provides fresh history after all supported exchanges' 06:00 finalization
boundaries. The Monday report request selects the correct Berlin season.

## Rollback

Set `TJ_V2_PUBLISH=false` to stop new automatic publication. Restore the previous
compatible code if needed, while keeping new bundles, outcome inputs, calculation
versions and audit history. Do not reset canonical data to an old commit. Replay
retained bundles after repairing the publisher. The legacy workflows remain
gated as the temporary rollback path; their publication requires successful
validation and failed scans retain diagnostics as Actions artifacts.

## Health and the data decision

`tj report health` records validation counts, missing new-record facts, outcome
coverage, research rejection reasons and published-run status. Failed publication
runs are visible in Actions diagnostics. Weekly structured reports retain the
measurement history.

IBKR funding, subscriptions and integration remain deferred. The current baseline
has 15 closed trades with recorded R and no logged proposals. It does not satisfy
the existing Phase 0 gates. Evaluation must also demonstrate scanner usefulness
and four complete weekly health records before a paid-data decision is considered.

The decision report distinguishes provider limitations (for example unverified
split coverage or unavailable fundamentals) from journal facts a data subscription
cannot recover (unknown initial stops, execution times, quantities or broker FX).
Do not treat a provider failure alone as evidence that a paid account is useful.
