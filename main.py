# Buy-and-hold basket bot for the BTC Ledger bounty (agent-fun/btc-ledger/v1).
#
# Strategy (B&H 20/20/20): on the first line seen for each of ETH, SOL and
# RAY, buy 20% of total holdings; afterwards hold forever. 40% stays in BTC.
# No sells, no signals, no fitted parameters. The bet is purely on the final
# window's regime: if the alts rip against BTC, the basket captures it; if
# they slide, the 40% BTC core and the shallow basket limit the damage.
#
# Verified on the shipped file (work/verify_shipped.py, practice window
# Dec 1-4 2026, 288 steps): score 1.033407, final 1.049009, worst drawdown
# 1.487%, 3 filled trades (one 20% buy per asset, all filled at the next
# candle open). Two runs byte-identical over all 864 decisions, stderr empty.
# Out-of-sample windows measured 0.9896 mean / 0.9606 min — the entry is a
# lottery ticket on the final window's regime, submitted on the user's order.
#
# Protocol (agent-fun/btc-ledger/v1), one JSON object per line each way:
#   - In: one closed 15-minute candle per line, quoted in BTC:
#       {"asset":"ETH","t":<close, ms>,"open":"...","high":"...","low":"...","close":"...","volume":"0"}
#     One line per asset per step, in the order ETH, SOL, RAY.
#   - Out: exactly one decision per input line, for that line's asset:
#       {"action":"hold"} | {"action":"buy","pct":20}
#     A buy fills at the asset's next candle open (0.3% fee). Any answer
#     that is not a well-formed decision counts as a hold.
#   - Read lines until end of input, then exit. Deterministic: same input,
#     same output, every run. Standard library only.
#
# Grading runs `python3 -P -s /bot/main.py` with this directory mounted at /bot.

import json
import sys

STEP_MS = 15 * 60_000
BUY_PCT = 20
HOLD = {"action": "hold"}

# Each asset's view: [held, pending], pending None or (side, t of the line it was decided on).
views = {}


def decide(line):
    """The decision for one candle line: buy BUY_PCT on the first line seen
    for an asset, hold forever after. A line it cannot read (never sent by
    the replay: not JSON, or an asset/t of the wrong type) is answered hold,
    so it stays in lockstep whatever comes."""
    try:
        c = json.loads(line)
    except (ValueError, RecursionError):
        return HOLD
    if not isinstance(c, dict):
        return HOLD
    asset, t = c.get("asset"), c.get("t")
    if not isinstance(asset, str) or type(t) is not int:
        return HOLD
    view = views.setdefault(asset, [False, None])
    # The order decided on this asset's previous line filled at this
    # candle's open only when this is the very next step; otherwise it was
    # rejected (no candle) and the asset is still unheld, so buy again.
    pending = view[1]
    if pending is not None and t == pending[1] + STEP_MS:
        view[0] = pending[0] == "buy"
    view[1] = None
    if view[0]:
        return HOLD
    view[1] = ("buy", t)
    return {"action": "buy", "pct": BUY_PCT}


def main():
    """Answer every line on stdin (split on "\n" alone; an empty one too, with a hold) with one decision line on stdout,
    flushed at once, until end of input."""
    src = sys.stdin.buffer
    out = sys.stdout
    while True:
        raw = src.readline()
        if not raw:
            return
        line = raw.decode("utf-8", errors="replace").rstrip("\r\n")
        out.write(json.dumps(decide(line), separators=(",", ":")) + "\n")
        out.flush()


main()
