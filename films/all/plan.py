# plan.py: the film of all 51, most to least expensive. Every figure comes from the site's own computed costs.
import sys,os,json
T=os.environ['TMPDIR']+'/all'; sys.path.append(os.environ['TMPDIR']+'/st')
import importlib.util
sp=importlib.util.spec_from_file_location('stplan',os.environ['TMPDIR']+'/st/plan.py'); P=importlib.util.module_from_spec(sp); sp.loader.exec_module(P)
D,Y,FULL,usd,name=P.D,P.Y,P.FULL,P.usd,P.name
yr=lambda c:D[c]['cost']['yearly']; one=lambda c:D[c]['cost']['oneTime']
def tier(lo,hi): return sorted([c for c in FULL if lo<=Y[c]<hi],key=lambda c:(-Y[c],D[c]['name']))
T1,T2,T3,T4,T5,T6=tier(600,2000),tier(500,600),tier(300,500),tier(200,300),tier(100,200),tier(0,100)
assert [len(x) for x in (T1,T2,T3,T4,T5,T6)]==[3,3,4,11,16,12] and sum(map(len,(T1,T2,T3,T4,T5,T6)))==49
FREE=sorted([c for c in D if yr(c)==0],key=lambda c:D[c]['name']); assert len(FREE)==10 and all(D[c]['row']['complete'] for c in FREE)
u=lambda c:usd(Y[c])
assert (T1,T2,T3)==(['MA','TN','RI'],['NV','DE','CA'],['MD','NC','AK','TX']) and D['TN']['llc']['tax']['usd']==100 and D['RI']['llc']['tax']['usd']==400 and T6[-4:]==['AZ','MS','MO','NM'] and all(Y[c]==50 and yr(c)==0 for c in T6[-4:])
assert (u('RI'),u('TN'),u('WA'),u('MA'))==('$608.50','$700','$270','$1,040') and u('AK')==u('TX')=='$300' and (u('IL'),u('AL'))==('$225','$236') and u('CO')==u('MI')=='$75' and u('KY')==u('MT')=='$55' and yr('OH')==0
SEGS=[
('hook',f"What does an LLC cost in every state? Between {usd(min(Y[c] for c in FULL))} and {usd(max(Y[c] for c in FULL))} in the first year. We read the fees on each state's own pages, and added up everything the state takes: the filing fee, the reports, and any tax you owe even with no income. Here are all 50 states and D.C., from the most expensive to the cheapest."),
('t1',f"Massachusetts is the most expensive, at {u('MA')} in the first year. That is {usd(one('MA'))} to form the LLC, and {usd(yr('MA'))} for its annual report. Tennessee is next, at {u('TN')}. And then Rhode Island, at {u('RI')}, because an LLC there owes a tax of at least $400 a year, whatever it earns."),
('t2',f"Then three states between $500 and $575. Nevada, at {u('NV')}. Delaware, at {u('DE')}. Forming the LLC costs just {usd(one('DE'))} there, but its {usd(yr('DE'))} tax comes back every year. And California, at {u('CA')}, if your LLC starts in 2027. A new law halves its LLC tax to $400, but only for the first year. Then it is $800 every year."),
('t3',f"Maryland costs {u('MD')}. North Carolina, {u('NC')}. Alaska and Texas, {u('TX')}. In Texas, that is all the state takes from most LLCs. Below $2.65 million in revenue, there is no franchise tax to pay."),
('t4',f"Eleven more land between $200 and $270. Among them are Washington, at {u('WA')}, Florida, at {u('FL')}, Alabama, at {u('AL')}, and Illinois, at {u('IL')}."),
('t5',f"Sixteen land between $100 and $200. Georgia is {u('GA')}. Wyoming, {u('WY')}. Virginia, {u('VA')}. And Pennsylvania, {u('PA')}."),
('t6',f"And twelve cost less than $100. Ohio is {u('OH')}. Colorado and Michigan, {u('CO')}. Kentucky and Montana, {u('KY')}. The four cheapest, at $50, are Arizona, Mississippi, Missouri and New Mexico. None of those four charges an LLC a yearly fee."),
('news',f"Two states cannot be added up. New York starts at {u('NY')}, and Nebraska at {u('NE')}. But both make a new LLC publish a notice in a newspaper, and the newspaper sets that price."),
('later',f"The first year is not the whole story. Arkansas costs {usd(one('AR'))} to form, and then {usd(yr('AR'))} every year. And ten states charge a small LLC nothing at all after the first year."),
('trap',"Before you pick the cheapest one, look at where you work. If you form in Wyoming and run the business from California, you register in California too. That is $70, plus its LLC tax. In 2027 that is $400 for the first year, and then $800 every year. So for most people, the right state is the one they live in. If you live outside the United States, and have no office or staff there, you can pick any state."),
('agent',"If you have no address in the state, add a registered agent. That is the address that receives legal mail for the LLC. The lowest price we found is $89 a year, in almost every state."),
('end',"Find your state's full list, in the state's own words, and what each formation service would really cost you there. It is at [llcformation.cc/allstates|L L C formation dot C C, slash, all states, in one word]."),
]
assert sum(D[c]['agent']['usd']==89 for c in D)>=49
if __name__=='__main__': print(sum(len(t.split()) for _,t in SEGS),'words'); [print(k,':',t) for k,t in SEGS]
