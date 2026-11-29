"""Move an amount between trial-balance accounts (logged to reclass.log). Usage: python reclass.py FROM TO AMOUNT "reason" """
import json, sys
f, t, amt, why = sys.argv[1], sys.argv[2], float(sys.argv[3]), ' '.join(sys.argv[4:])
tb = json.load(open('tb_q3_2026.json')); kf = next(k for k in tb if k.startswith(f)); kt = next(k for k in tb if k.startswith(t))
tb[kf] = round(tb[kf] + amt, 1); tb[kt] = round(tb[kt] - amt, 1); json.dump(tb, open('tb_q3_2026.json', 'w'), indent=1)
open('reclass.log', 'a').write(json.dumps({'from': kf, 'to': kt, 'amount': amt, 'reason': why}) + '\n'); print('reclassified', kf, '->', kt, amt)
