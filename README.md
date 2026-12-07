# BTC Ledger — Buy-and-Hold 20/20/20 Basket

[![make.fun](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![rank](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/lumuti118/makefun-btc-ledger-bh2020/rank.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![reward](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/lumuti118/makefun-btc-ledger-bh2020/reward.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)

A bot for the make.fun bounty
[BTC Ledger: Trade 3 Assets, Keep the Most BTC](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4):
one program trades ETH, SOL and RAY against BTC over 288 fifteen-minute
candles (Dec 11–14, 2026), starting from 1.0 BTC of paper money, and is
scored on final BTC times one minus the worst drawdown.

## Strategy note

Buy-and-hold 20/20/20. On the first candle seen for each asset the bot buys
20% of total holdings; afterwards it holds forever. 40% stays in BTC the
whole run. No sells, no signals, no fitted parameters, no regime detection —
two backtested signal strategies (dip-buy/momentum and a core-satellite
deep-dip design with a drawdown budget) both failed to beat buy-and-hold on
out-of-sample windows, so this entry is the simple basket instead: it wins
only if the final window rips like the practice window did, and loses
gracefully (bounded by the 40% BTC core) if it does not.

## Local score (practice window, Dec 1–4 2026, 288 steps)

**1.033407** — exact-integer simulator mirroring the house engine
(`work/sim.py`): final 1.049009 BTC, worst drawdown 1.487%, 3 filled trades
(one 20% buy per asset, all filled at the next candle open). Out-of-sample
windows measured 0.9896 mean / 0.9606 min, so the final window decides
everything. Two runs of the shipped file are byte-identical over all 864
decisions, stderr empty.

## Run it

Python 3.13, standard library only, nothing to install, deterministic.

```sh
python3 -P -s main.py
```

It reads one JSON candle per line on stdin
(`{"asset":"ETH","t":...,"open":"...","high":"...","low":"...","close":"...","volume":"0"}`,
one line per asset per step, ETH, SOL, RAY) and answers exactly one JSON
decision per line on stdout (`{"action":"hold"}` or
`{"action":"buy","pct":20}`), then exits at end of input.
