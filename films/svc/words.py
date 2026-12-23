# words.py: nine films on what a formation service comes to; every figure from svc.json, which the site's own functions computed.
import json,os
T=os.path.dirname(os.path.abspath(__file__));A={s['slug']:s for s in json.load(open(T+'/../svc.json'))}
M=lambda v:f"${v:,.0f}"
def rng(st):
    v=sorted(b['y1']+4*b['yr'] for s in A.values() for b in [s['bills'].get(st)] if b and b.get('y1') is not None and b.get('yr') is not None and s['slug']!='registered-agents-inc' and not(st=='WY' and s['slug']=='stripe-atlas'));return v[0],v[-1],len(v)
DIY=dict(WY=(249,149),DE=(599,489))
S=[('legalzoom','LegalZoom','LegalZoom',"LegalZoom advertises forming an LLC for $0. In Wyoming, the first year comes to {y1}, and five years come to {y5}. Here is the whole bill, line by line.",
 "LegalZoom sells the EIN for $79, and the IRS gives it for free. And the registered agent is the line that repeats. With an address of your own in the state, you can usually be your own agent.",
 [['The EIN','$79 at LegalZoom, free from the IRS'],['The registered agent','$249 every year, unless you act as your own']],['$79','And the registered']),
('zenbusiness','ZenBusiness','Zen Business',"ZenBusiness advertises forming an LLC for $0. In Wyoming, the first year comes to {y1}, and five years come to {y5}. Here is the whole bill, line by line.",
 "ZenBusiness sells the EIN for $99, and the IRS gives it for free. And the registered agent goes from $99 in the first year to $199 in the second.",
 [['The EIN','$99 at ZenBusiness, free from the IRS'],['The registered agent','$99 in the first year, $199 every year after']],['$99','And the registered']),
('bizee','Bizee','Busy',"Bizee, which used to be called Incfile, advertises forming an LLC for $0. In Wyoming, the first year comes to {y1}, and five years come to {y5}. Here is the whole bill, line by line.",
 "Bizee sells the EIN for $70, and the IRS gives it for free. And the registered agent is included for the first year only. After that it renews at $149 a year.",
 [['The EIN','$70 at Bizee, free from the IRS'],['The registered agent','Included for one year, then $149 every year']],['$70','And the registered']),
('tailor-brands','Tailor Brands','Tailor Brands',"Tailor Brands advertises forming an LLC for $0. In Wyoming, the first year comes to {y1}, and five years come to {y5}. Here is the whole bill, line by line.",
 "Tailor Brands sells the EIN for $99, and the IRS gives it for free. And the registered agent is the line that repeats. With an address of your own in the state, you can usually be your own agent.",
 [['The EIN','$99 at Tailor Brands, free from the IRS'],['The registered agent','$199 every year, unless you act as your own']],['$99','And the registered']),
('inc-authority','Inc Authority','Ink Authority',"Inc Authority advertises forming an LLC for $0. In Wyoming, the first year comes to {y1}, and five years come to {y5}. Here is the whole bill, line by line.",
 "The registered agent is included for the first year only. After that it renews at $249 a year. And the EIN is part of the $0 plan, so there is no reason to pay for one.",
 [['The registered agent','Included for one year, then $249 every year'],['The EIN','Part of the $0 plan, and free from the IRS']],['The registered','And the EIN']),
('doola','doola','Doola',"doola sells its Starter plan for $297 a year. With Wyoming's own fees, the first year comes to {y1}, and five years come to {y5}. Here is the whole bill, line by line.",
 "The Starter plan renews every year. It is not a one-time price. And tax filings are not part of it. The plan with tax filings costs $1,999 a year.",
 [['The Starter plan','$297 every year, not a one-time price'],['Tax filings','In the $1,999 a year plan, not in Starter']],['The Starter','And tax']),
('firstbase','Firstbase','First Base',"Firstbase forms an LLC for $99. In Wyoming, the first year comes to {y1}, and five years come to {y5}. Here is the whole bill, line by line.",
 "The registered agent costs $299 a year, three times the price of the plan. And if you own the LLC alone and live outside the US, you generally file Form [5472|54 72]. Firstbase charges $899 for it.",
 [['The registered agent','$299 every year, on top of the $99 plan'],['Form 5472, for a sole owner abroad','$899 at Firstbase']],['The registered','And if']),
('stripe-atlas','Stripe Atlas','Stripe Atlas',"Stripe Atlas costs $500, once. It forms companies in Delaware only, and an LLC owes Delaware $400 every year. So the first year comes to {y1}, and five years come to {y5}. Here is the whole bill, line by line.",
 "Atlas forms companies in Delaware only. A Wyoming LLC owes its state $60 a year, where a Delaware LLC owes $400. And Atlas does not give tax advice. Your yearly filings stay yours.",
 [['The state','Delaware only: $400 a year, where Wyoming takes $60'],['Tax filings','Not included: Atlas gives no tax advice']],['Atlas forms','And Atlas'])]
SHOW=lambda v:M(v)
L={}
for slug,name,say,hook,tip,cards,tm in S:
    a=A[slug];st='DE' if slug=='stripe-atlas' else 'WY';state=dict(WY='Wyoming',DE='Delaware')[st];b=a['bills'][st];ln={l['key']:l['usd'] for l in b['lines']};yl={l['key']:l['usd'] for l in b['yl']}
    y1,yr,y5=b['y1'],b['yr'],b['y1']+4*b['yr'];lo,hi,n=rng(st);d1,d2=DIY[st];d5=d1+4*d2;assert all(float(x).is_integer() for x in (y1,yr,y5,lo,hi)),slug
    plan=next(p for p in a['plans'] if p['name']==b['plan']);pn={'Basic (Lite)':'Basic','Authority (free formation)':'free'}.get(plan['name'],plan['name']);per=plan.get('billing')=='per year'
    ag=ln['agent'];ar=yl['agent-renewal']
    B=[f"The {pn} plan is {M(plan['usd'])}{' a year' if per else ''}."] if st=='WY' else ["Atlas is $500, with Delaware's filing fee included."]
    B.append(f"Wyoming charges {M(ln['state'])} to form the LLC, and {M(ln['state-yearly'])} for its yearly report." if st=='WY' else f"Delaware's yearly tax on an LLC is {M(ln['state-yearly'])}.")
    B.append("The registered agent, the address in the state that receives legal mail, "+(f"costs {M(ag)}." if ag else "is included"+(" in the plan." if per else " for the first year.")))
    inc='ein' in ln and any(l['key']=='ein' and (l.get('note') or '').startswith('Included') for l in b['lines'])
    B.append("The EIN, the company's tax number, is "+("included too." if inc and not ag else "included." if inc else "free from the IRS."));B.append(f"That makes {M(y1)} in the first year.")
    bill=' '.join(B)
    after=f"Every year after that, you pay {state} {M(yl['state-yearly'])}, "+(f"and the plan renews at {M(yl['plan-renewal'])}, registered agent included." if per else f"and the registered agent {M(ar)}.")+f" That is {M(yr)} a year, and {M(y5)} after five years."
    rg=f"Is that a lot? We added up {n} formation services the same way. Over five years, they run from {M(lo)} to {M(hi)}. Filing it yourself, with the cheapest registered agent we found, comes to {M(d5)}."
    short=slug.replace('-','')
    end=f"Fees differ by state. See what {say if False else name} comes to in yours, next to the other services. It is at LLCformation.cc, slash, {dict(incauthority='ink authority',bizee='busy, spelled B, I, Z, E, E').get(short,name)}."
    ONLY={'stripe-atlas':"Next to it, we keep the same bill for the services that also form companies in other states.",'firstbase':"Firstbase forms companies in Delaware and Wyoming. See both bills, next to the other services."}
    if slug in ONLY: end=ONLY[slug]+' It is at'+end.split(' It is at')[1]
    rows=[[f"{'Atlas' if slug=='stripe-atlas' else pn[0].upper()+pn[1:]+' plan'}{', a year' if per else ''}",M(plan['usd'])]]+([['Wyoming, to form it',M(ln['state'])],['Wyoming, yearly report',M(ln['state-yearly'])]] if st=='WY' else [['Delaware, filing fee','Included'],['Delaware, yearly tax',M(ln['state-yearly'])]])+[['Registered agent',M(ag) if ag else 'Included'],['EIN','Included' if inc else '$0']]
    yrows=[[f"{state}, every year",M(yl['state-yearly'])]]+([['Plan renewal',M(yl['plan-renewal'])],['Registered agent','Included']] if per else [['Registered agent',M(ar)]])
    fill=lambda s:s.format(y1=M(y1),y5=M(y5))
    def sp(s): return s if say==name else s.replace(name,f"[{name}|{say}]")
    L[slug]=dict(kind='svc',lang='en',voice='',name=name,opens=f"LLCformation.cc/{short}",order=['hook','bill','after','range','tip','end'],
     hook=sp(fill(hook)),bill=sp(bill),after=after,range=rg,tip='Two things to check before you pay. '+sp(tip),end=end if slug in('incauthority',) else (sp(end.split(' It is at')[0])+' It is at'+end.split(' It is at')[1]).replace('slash, busy, spelled B, I, Z, E, E','slash, [bizee|busy, spelled B, I, Z, E, E]').replace('slash, ink authority','slash, [incauthority|ink authority]').replace('slash, Stripe Atlas','slash, [stripeatlas|Stripe Atlas]').replace('slash, Tailor Brands','slash, [tailorbrands|Tailor Brands]').replace('slash, LegalZoom','slash, [legalzoom|LegalZoom]').replace('slash, ZenBusiness','slash, [zenbusiness|Zen Business]').replace('slash, Firstbase','slash, [firstbase|First Base]'),
     marks=dict(hook=[M(y1),M(y5)],bill=([M(plan['usd']),M(ln['state'])+' to',M(ln['state-yearly'])+' for','The registered','The EIN','That makes'] if st=='WY' else ['$500',"Delaware's filing",M(ln['state-yearly']),'The registered','The EIN','That makes']),after=[M(yl['state-yearly']),('and the plan' if per else 'and the registered')]+(['registered agent included'] if per else [])+[M(yr)+' a year',M(y5)],range=['We added',M(lo),M(hi),'Filing it'],tip=tm,end=['It is at']),
     fig=dict(st=state,y1=M(y1),yr=M(yr),y5=M(y5),bars=[y1]+[yr]*4,rows=rows,yrows=yrows,rng=sorted([[f'Lowest of {n} services',lo,1],['Filing it yourself',d5,3],[name,y5,0],[f'Highest of {n} services',hi,2]],key=lambda r:r[1]),cards=cards,k=f"{name}, LLC in {state}",h='What $0 comes to' if plan['usd']==0 else 'The whole bill',n=n),nums=dict(y1=y1,yr=yr,y5=y5,plan=plan['usd'],d5=d5,lo=lo,hi=hi,state=state,pn=pn,per=per))
FR=[('zenind','Zenind'),('bizee','Bizee'),('zenbusiness','ZenBusiness'),('tailor-brands','Tailor Brands'),('inc-authority','Inc Authority'),('legalzoom','LegalZoom'),('swyft-filings','Swyft Filings')]
fv=[(n,A[s]['bills']['WY']['y1'],A[s]['bills']['WY']['yr']) for s,n in FR];f5=[(n,a+4*b) for n,a,b in fv];assert f5==sorted(f5,key=lambda x:x[1]);g=dict(f5);assert g['Inc Authority']-g['Bizee']==400 and (fv[1][1],fv[4][1],fv[1][2],fv[4][2])==(160,160,209,309)
ZN='[Zenind|Zen Ind]';BZ='[Bizee|Busy]';IA='[Inc Authority|Ink Authority]';ZB='[ZenBusiness|Zen Business]'
L['free']=dict(kind='free',lang='en',voice='',name='free',opens='LLCformation.cc/freellc',order=['hook','why','table','two','tip','end'],
 hook=f"A $0 LLC still costs money. We took seven services that advertise one, and added up the same Wyoming LLC. Over five years, it comes to {M(f5[0][1])} at the lowest, and {M(f5[-1][1])} at the highest.",
 why="The $0 is what the service charges to file. The state still takes its own fee. In Wyoming, that is $100 to form the LLC, and $60 every year. And you need a registered agent, an address in the state that receives legal mail. That is where the services differ, from $99 to $596 a year.",
 table=f"Here are the five years. {ZN}, {M(g['Zenind'])}. {BZ}, {M(g['Bizee'])}. {ZB}, {M(g['ZenBusiness'])}. Tailor Brands, {M(g['Tailor Brands'])}. {IA}, {M(g['Inc Authority'])}. LegalZoom, {M(g['LegalZoom'])}. And Swyft Filings, {M(g['Swyft Filings'])}.",
 two=f"The first year tells you little. {BZ} and {IA} both start at $160. After that, {BZ} costs $209 a year, and {IA} costs $309. So with the same first year, they are $400 apart after five years.",
 tip="Two things to check before you pay. What the registered agent costs in the second year. And whether you are being sold an EIN, the company's tax number. The IRS gives it for free.",
 end="All the $0 plans are on one page, with the prices in your own state. It is at LLCformation.cc, slash, [freellc|free L L C, in one word].",
 marks=dict(hook=[M(f5[0][1]),M(f5[-1][1])],why=['The $0','The state','$60','And you need'],table=[M(v) for _,v in f5],two=['$160','$209','$309','So with'],tip=['What the','And whether'],end=['It is at']),
 fig=dict(st='Wyoming',lo=M(f5[0][1]),hi=M(f5[-1][1]),why=[['The service, to file','$0'],['Wyoming, to form it','$100'],['Wyoming, every year','$60'],['Registered agent, every year','$99 to $596']],tab=[[n,v] for n,v in f5],two=[['Bizee','$160','$209',M(g['Bizee']),g['Bizee']],['Inc Authority','$160','$309',M(g['Inc Authority']),g['Inc Authority']]],cards=[['The second year','What the registered agent costs once it renews'],['The EIN','Free from the IRS, so do not pay for it by accident']],k='Free LLC services, compared',h='What a $0 LLC comes to'),nums=dict(lo=f5[0][1],hi=f5[-1][1]))
if __name__=='__main__':
    for k,v in L.items(): print('\n##',k,v['opens'],v['fig'].get('rows'),v['fig'].get('yrows'),v['fig'].get('rng'));[print(' ',o+':',v[o]) for o in v['order']]
