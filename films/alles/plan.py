# plan.py: the film of all 51, most to least expensive. Every figure comes from the site's own computed costs.
import sys,os,json
T=os.environ['TMPDIR']+'/alles'; sys.path.append(os.environ['TMPDIR']+'/st')
import importlib.util,re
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
def m(n):
    a,b=int(n),round((n-int(n))*100); return f"[{usd(n)}|{a if a!=1000 else 'mil'} dólares{f' con {b}' if b else ''}]"
v=lambda c:m(Y[c])
SEGS=[
('hook',f"¿Cuánto cuesta una LLC en cada estado? Entre {m(min(Y[c] for c in FULL))} y {m(max(Y[c] for c in FULL))} el primer año. Leímos las tasas en las páginas de cada estado y sumamos todo lo que el estado cobra: el registro, los informes, y los impuestos que se pagan aunque no ganes nada. Estos son los 50 estados y el Distrito de Columbia, del más caro al más barato."),
('t1',f"Massachusetts es el más caro: {v('MA')} el primer año. Son {m(one('MA'))} para formarla, y {m(yr('MA'))} por su informe anual. Le sigue Tennessee, con {v('TN')}. Y después Rhode Island, con {v('RI')}, porque allí una LLC debe un impuesto de al menos {m(400)} al año, gane lo que gane."),
('t2',f"Después hay tres estados entre {m(500)} y {m(575)}. Nevada, {v('NV')}. Delaware, {v('DE')}. Allí, formar la LLC cuesta solo {m(one('DE'))}, pero su impuesto de {m(yr('DE'))} vuelve cada año. Y California, {v('CA')}, si tu LLC empieza en 2027. Una ley nueva baja su impuesto a {m(400)}, pero solo el primer año. Después son {m(800)} cada año."),
('t3',f"Maryland cuesta {v('MD')}. Carolina del Norte, {v('NC')}. Alaska y Texas, {v('TX')}. En Texas, eso es todo lo que el estado cobra a la mayoría. Con menos de [$2,650,000|dos millones seiscientos cincuenta mil dólares] de ingresos no se paga impuesto de franquicia."),
('t4',f"Otros once están entre {m(200)} y {m(270)}. Entre ellos, Washington, con {v('WA')}, Florida, con {v('FL')}, Alabama, con {v('AL')}, e Illinois, con {v('IL')}."),
('t5',f"Dieciséis están entre {m(100)} y {m(200)}. Georgia cuesta {v('GA')}. Wyoming, {v('WY')}. Virginia, {v('VA')}. Y Pensilvania, {v('PA')}."),
('t6',f"Y doce cuestan menos de {m(100)}. Ohio, {v('OH')}. Colorado y Míchigan, {v('CO')}. Kentucky y Montana, {v('KY')}. Los cuatro más baratos, con {m(50)}, son Arizona, Misisipi, Misuri y Nuevo México. Ninguno de los cuatro cobra una tasa anual."),
('news',f"Dos estados no se pueden sumar. Nueva York empieza en {v('NY')}, y Nebraska en {v('NE')}. Pero los dos obligan a la LLC nueva a publicar un aviso en un periódico, y el precio lo pone el periódico."),
('later',f"El primer año no lo es todo. Formar la LLC en Arkansas cuesta {m(one('AR'))}, y luego son {m(yr('AR'))} cada año. Y diez estados no cobran nada a una LLC pequeña después del primer año."),
('trap',f"Si vives fuera de Estados Unidos, y no tienes allí oficina ni empleados, puedes elegir cualquier estado. Entonces importa más lo que pagas cada año. Pero si trabajas desde un estado, casi siempre te conviene ese. Si formas la LLC en Wyoming y la llevas desde California, también la registras en California. Son {m(70)}, más su impuesto. En 2027 son {m(400)} el primer año, y luego {m(800)} cada año."),
('agent',f"Si no tienes dirección en el estado, suma un agente registrado. Es la dirección que recibe los documentos legales de la LLC. El precio más bajo que encontramos es de {m(89)} al año, en casi todos los estados."),
('end',"¿En qué estado abrirla si vives fuera? En nuestra página están ordenados por lo que cuestan en cinco años, con los servicios que aceptan fundadores del extranjero. Está en [llcformation.cc/estodos|L L C formation punto C C, barra, E S todos, todo junto]."),
]
assert sum(D[c]['agent']['usd']==89 for c in D)>=49
if __name__=='__main__': print(sum(len(t.split()) for _,t in SEGS),'words'); [print(k,':',t) for k,t in SEGS]
