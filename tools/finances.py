# Checks data/finances.json: the lines of each budget must add up to the printed total, or a note must say why not
import json,sys
D=json.load(open('data/finances.json')); C={c[0] for c in D['cats']}|{'fb'}; bad=0
for y in D['years']:
    L=y['lines']; assert all(l[1] in C and l[2]>0 for l in L),y['fy']
    s=round(sum(l[2] for l in L if not(y.get('main') and l[1] in('sep','fb'))),2); d=round(s-y['total'],2)
    if L and d and 'off' not in y: bad+=1; print('BAD',y['fy'],'lines',s,'printed',y['total'],'difference',d)
    i=round(sum(x[1] for x in y.get('inc',[])),2)
    if '-v' in sys.argv: print(y['fy'],s,y['total'],d,'income',i or '')
print('finances',len(D['years']),'budgets,',bad,'do not add up'); sys.exit(bad>0)
