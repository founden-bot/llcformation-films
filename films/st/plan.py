# plan.py: the seven spoken parts of each state film, from the site's own computed costs (states.json) and words.py.
import sys,os,json,re
T=os.environ['TMPDIR']+'/st'; sys.path.insert(0,T)
from words import W
D={s['code']:s for s in json.load(open(os.environ['TMPDIR']+'/states.json'))}
def usd(n): return f"${n:,.0f}" if float(n).is_integer() else f"${n:,.2f}"
def short(s): return 'dc' if s['code']=='DC' else s['slug'].replace('-','')
def name(s): return 'Washington, D.C.' if s['code']=='DC' else s['name']
Y={c:s['row']['stateFirstYear'] for c,s in D.items()}
FULL=[c for c,s in D.items() if s['row']['complete']]
NUM={1:'one',2:'two',3:'three',4:'four',5:'five',6:'six',7:'seven',8:'eight',9:'nine'}
def num(n): return NUM.get(n,str(n))
def rank(c):
    lo=sum(Y[x]<Y[c] for x in FULL); hi=sum(Y[x]>Y[c] for x in FULL); return lo,hi
def segs(c):
    s=D[c];w=W[c];n=name(s);one=s['cost']['oneTime'];yr=s['cost']['yearly'];y1=Y[c];ag=s['agent']['usd'];full=s['row']['complete'];lo,hi=rank(c)
    every2=any((l['fee'] or {}).get('frequency')=='biennial' and not l['excluded'] and l['usd'] for l in s['cost']['lines'])
    after=f"and {usd(yr)} a year after that" if yr else "and no yearly state fee after that"
    hook=f"How much does an LLC cost in {n}? {usd(y1)} in the first year, {after}. Here is where it goes." if full else f"How much does an LLC cost in {n}? At least {usd(y1)} in the first year, plus a newspaper notice the state requires. Here is where it goes."
    hook=w.get('hook',hook); assert usd(y1) in hook and (not yr or not full or usd(yr) in hook),c
    f=w['f']
    if yr: tot=f"So that is {usd(one)} to form it, and {usd(yr)} for every year you keep it{', with the two-year report counted at half' if every2 else ''}: {usd(y1)} for the first year."
    else: tot=f"So the state's part is {usd(one)}, once."
    tot=w.get('tot',tot)
    tot+=f" If you do not live in {'D.C.' if c=='DC' else n}, add a registered agent, the address that receives legal mail for the LLC. The lowest price we found is {usd(ag)} a year."
    if not full: rk=f"And every total here leaves the newspaper out, because no list can tell you what yours will charge."
    elif lo==0:
        o=[name(D[x]) for x in FULL if Y[x]==y1 and x!=c]; rk=f"No state costs less in the first year. {', '.join(o[:-1])} and {o[-1]} cost the same."
    elif hi==0: rk="No other state costs this much in the first year."
    else:
        a=f"{num(lo)} cost less" if lo!=1 else "only one costs less"; b=f"{num(hi)} cost more" if hi!=1 else "only one costs more"
        rk=f"Of the states we could add up in full, {a} in the first year, and {b}."
    sp='D C' if c=='DC' else s['name'].lower() if ' ' not in s['name'] else s['name'].lower()+', in one word'
    end=f"Want a service to file it for you? We added up what each one really costs for {'a D.C. LLC' if c=='DC' else n}. It is at [llcformation.cc/{short(s)}|L L C formation dot C C, slash, {sp}]."
    return [('hook',hook),('f',f),('y',w['y']),('tot',tot),('k',w['k']),('rank',rk),('end',end)]
ORDER="TX FL CA WY DE NY GA NV NM CO AZ NC OH MI NJ VA WA PA IL TN MA MD MO UT SC AL OR MN WI IN OK LA KY CT KS AR IA MS NH ID MT NE ME HI RI WV SD ND VT AK DC".split()
assert len(set(ORDER))==51
if __name__=='__main__':
    for c in (sys.argv[1:] or ORDER):
        t=segs(c); print('##',c,sum(len(x[1].split()) for x in t),'words'); [print('  ',a,':',b) for a,b in t]
