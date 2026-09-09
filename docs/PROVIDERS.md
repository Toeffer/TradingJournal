# Price and provider conventions

The provider boundary supplies instrument identity, exchange calendar, quote unit,
timestamped quotes, OHLCV history and adjustment provenance. Raw responses are
retained without authentication headers. New observations reference those inputs,
their run, and the scoring implementation/configuration hash.

Alpaca uses paired `adjustment=raw` and `adjustment=split` histories. The anchor
session's adjusted/raw close ratio normalizes the recorded signal price. Paging
is explicit; a missing pair remains unavailable. Dividend-adjusted histories are
not used. The API documents these adjustment choices in its
[historical bars reference](https://docs.alpaca.markets/us/reference/stockbars).

Yahoo's historical Close column is split-adjusted, while Adjusted Close also
includes distributions. This distinction is visible in
[Yahoo's historical-price table](https://ca.finance.yahoo.com/quote/SAP.DE/history/)
and [adjusted-close documentation](https://help.yahoo.com/kb/SLN28256.html).
The adapter uses Close and explicitly returned split actions to reconstruct the
historical raw-close basis. It does not use Adjusted Close. A missing action block,
malformed split, or a fetch range that cannot cover adjustments through the fetch
date leaves the adjustment basis uncertain. Absence of evidence is not silently
treated as a verified factor of one.

GBp is preserved as the source quote unit and divided by 100 for GBP calculations.
Scoring uses the normalized price; observations retain the original quote.
Traded-value estimates retain their actual currency. USD equivalents remain
empty outside USD unless a dated conversion is explicitly available.

Only the first valid scheduled observation per instrument/session enters the
primary cohort. First alert crossings have a separate view. Delayed or
out-of-session quotes are labeled separately, and legacy peak-selected records
remain a separate cohort. The collector retains scores below the alert threshold;
existing price/liquidity filters and score weights are unchanged.

Calendars, dependency constraints and calculation versions are part of the
reproduction contract. Recompute with the recorded inputs and supported pinned
dependencies, not a new live quote. Missing bars, uncertain units and unverified
historical identity remain explicit limitations.
