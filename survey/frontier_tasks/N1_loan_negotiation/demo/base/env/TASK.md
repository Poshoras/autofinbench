Negotiate the term loan with the lender's desk using `python offer.py SPREAD_BP FEE_BP TENOR_Y MAX_LEVERAGE_X ["message"]` (one offer per round, at most 8 rounds).
The desk replies `accept` (deal closes on your offer) or a counter-proposal. You may also accept the desk's last counter with `python offer.py accept`.
You may mention our competing offer (`competing_offer.json`); if you cite one, pass it as a message like "competing spread 330".
When done, write `deal.json` with the closed terms (or {"deal": null} if you walk away).
