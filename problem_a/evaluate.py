#!/usr/bin/env python3
"""Score matches.csv against data/sample_key.csv (only rows of A that appear in the key)."""
import csv, sys, os
h=os.path.dirname(os.path.abspath(__file__))
m=sys.argv[1] if len(sys.argv)>1 else os.path.join(h,'matches.csv')
K=list(csv.DictReader(open(os.path.join(h,'data','sample_key.csv'))))
ka={r['a_record_id'] for r in K}; truth={(r['a_record_id'],r['b_record_id']) for r in K if r['b_record_id']}
ps={tuple(r) for r in csv.reader(open(m)) if r and r[0] in ka}
tp=len(ps&truth); P=tp/len(ps); R=tp/len(truth)
print(f"precision {P:.3f}  recall {R:.3f}  F1 {2*P*R/(P+R):.3f}  (on sample rows; optimistic, model was tuned on them)")
