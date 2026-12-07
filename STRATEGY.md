# Strategy note — BTC Ledger: Buy-and-Hold 20/20/20 Basket

## How the bot decides

On the first candle seen for each asset (ETH, SOL, RAY) the bot buys 20% of
total holdings in that asset. Afterwards it holds forever: no sells, no
signals, no fitted parameters, no regime detection. 40% stays in BTC for the
whole run. Exactly three filled trades per run (one 20% buy per asset, filled
at the next candle open). The bot is deterministic: two runs of the shipped
file are byte-identical over all 864 decisions, stderr empty.

## Why a plain basket

Two backtested signal strategies both failed to beat buy-and-hold on
out-of-sample windows: a dip-buy/momentum family (best mean 0.9957) and a
core-satellite deep-dip design with a hard drawdown budget (best mean 1.0006,
zero trades in 10 of 11 windows — a one-window fluke). Forward 15-minute
alt/BTC returns are ~0 gross for every signal tested, and the 0.6% round-trip
fee makes them all negative. The score (final BTC x (1 - worst drawdown))
punishes interim drawdown, so even profitable trades pay for it. With no
online edge left in the data, this entry is the simple basket instead: it
wins only if the final window rips like the practice window did, and loses
gracefully (bounded by the 40% BTC core) if it does not.

## Measured numbers (exact-integer simulator mirroring the house engine)

- Practice window (Dec 1-4, 2026, 288 steps): score 1.033407, final
  1.049009 BTC, worst drawdown 1.487%, 3 filled trades.
- Out-of-sample windows (10 independent windows): mean 0.9896, min 0.9606.
- The foresight optimum on practice is 1.4292; this bot does not chase it.
  The final window (Dec 11-14, 2026) decides everything.
