"""Onderdelen van de toestand rond 1910, en het samenvoegen van de twee toestanden. Wordt met exec ingelezen door bouw_model.py.
Herkomst: ansichtkaarten SSTF048 en SSTF049 (ca. 1910) en foto BOZ102000623 (jaren dertig) van het West-Brabants Archief. Plaatsen langs de gevel teruggerekend uit SSTF048, ca. 5 tot 10 cm.
Aangenomen: de kleur van het houtwerk, de indeling van de voordeur, de lengte van de tuinmuur."""
import pickle
kapel_later=[]
def NU(F,*q):
    """alleen in de huidige toestand"""
    if not TOEN: F(*q)
# ---------------------------------------------------------------- begane grond
def gordijn(F,x0,x1,z0,z1,y,d=.36):
    """twee lichte gordijnen met plooien en een kort valletje"""
    b=(x1-x0)*d
    for a,e in((x0,x0+b),(x1-b,x1)):
        t=np.linspace(0,1,41); v=[(a+(e-a)*q,y+7*math.sin(q*b/24)) for q in t]; F('gordijnen','gordijn',prisma(v+[(x,y_+5) for x,y_ in v[::-1]],z0,z1))
def woonraam(F,x0,x1,stijl):
    """hoog venster van de woning: schuifraam met bovenlicht, tussen waterslag en boog"""
    raam(F,x0,x1,1450,4012,3150,stijl,nm='ramen begane grond'); bandkant(F,x0,x1,3060,3240); F('raamdorpels begane grond',WIT,profiel([(-74,1335),(-74,1395),(110,1470),(110,1335)],x0-15,x1+15))
    for z0,z1 in((1515,3100),(3200,3950)): gordijn(F,x0+112,x1-112,z0,z1,104)
def kelder(F,c,a,top):
    """kelderlicht met getoogde lichte omlijsting; top = hoogte van de boog (m); geeft het vlak zonder baksteen"""
    h=100; top*=1000; zb=20; z=top-h; I=Polygon([(c+a,zb),(c-a,zb)]+[(c-x,z+y) for x,y in boogvorm(a,h,False)]).buffer(0); O=I.buffer(185,join_style=1).intersection(sbox(c-a-185,-300,c+a+185,3000)).union(sbox(c-a-185,-300,c+a+185,500))
    F('kelderlichten - omlijsting','plintlicht',pp(O.difference(I),-58,90)); F('kelderlichten - kozijn','houtoud',pp(ring(I,48),120,175)); F('kelderlichten - glas','glasdonker',pp(I,160,168)); F('kelderlichten - dorpel','hardsteen',box(c-a,c+a,-50,175,zb-40,zb+18))
    F('kelderlichten - spijlen','ijzer',*[box(x-8,x+8,60,76,zb,z+40) for x in np.linspace(c-a,c+a,int(2*a/115)+2)[1:-1]]); return O
# ---------------------------------------------------------------- balkon en voordeur van nr. 12
def voorhuis1910(F):
    d,x0,x1,z0,z1,zt=950,100,3640,4660,4920,5660; H='houtoker'; B=lambda nm,*q:F('balkon - '+nm,H,*q)
    B('vloer',box(x0+30,x1-30,-d+30,0,z1-60,z1-20)); B('rand',box(x0,x1,-d,-d+70,z0,z1),*[box(a,a+70,-d,0,z0,z1) for a in(x0,x1-70)]); B('lijst',box(x0-25,x1+25,-d-25,0,z1-20,z1+25).cut(box(x0+80,x1-80,-d+80,10,z1-40,z1+40)),box(x0-15,x1+15,-d-15,0,z0,z0+45).cut(box(x0+80,x1-80,-d+80,10,z0-10,z0+60)))
    B('leuning',box(x0-30,x1+30,-d-35,-d+75,zt-50,zt),*[box(a,a+100,-d,0,zt-50,zt) for a in(x0-30,x1-70)]); B('onderregel',box(x0+10,x1-10,-d+15,-d+60,z1+50,z1+95),*[box(a,a+45,-d+15,0,z1+50,z1+95) for a in(x0+12,x1-57)])
    n=5; xs=np.linspace(x0+45,x1-45,n+1); B('stijlen',*[box(x-42,x+42,-d+2,-d+80,z1,zt-45) for x in xs],*[box(x-42,x+42,-70,0,z1,zt-45) for x in(xs[0],xs[-1])])
    a,b=z1+95,zt-50; zm=(a+b)/2; hz=(b-a)/2
    def vak(p0,p1):                                # kruis met ring tussen twee stijlen; p = (x, y)
        P=lambda t,z:V(p0[0]+(p1[0]-p0[0])*t,p0[1]+(p1[1]-p0[1])*t,z); L=math.dist(p0,p1); r=min(L/2,hz)*.93
        B('hekwerk',*[staaf(tuple(P(0,q)),tuple(P(1,w)),34,26) for q,w in((a,b),(b,a))]); t=np.linspace(0,2*math.pi,49)[:-1]; n_=(p1[1]-p0[1],-(p1[0]-p0[0]),0)
        F.m('balkon - hekwerk ringen',H,veeg(np.array([tuple(P(.5+r*(1 if L<2.2*hz else 1.12)*math.cos(q)/L,zm+r*math.sin(q))) for q in t]),PLAT(24,26),vn=tuple(c/L for c in n_),dicht=True))
    for p,q in zip(xs,xs[1:]): vak((p+42,-d+38),(q-42,-d+38))
    for x in(xs[0],xs[-1]): vak((x,-d+80),(x,-70))
    for x in(x0+70,1860,x1-70):                    # gebogen schoren
        q=bez((-10,z0-430),(-d*.38,z0-300),(-d+90,z0-40),n=12); n_=np.gradient(q,axis=0); n_/=np.linalg.norm(n_,axis=1)[:,None]; n_=np.stack([-n_[:,1],n_[:,0]],1)*38; F('balkon - schoren',H,profiel([tuple(c) for c in q+n_]+[tuple(c) for c in(q-n_)[::-1]],x-40,x+40),box(x-40,x+40,-d+70,0,z0-75,z0),box(x-40,x+40,-70,0,z0-520,z0))
    # voordeur: bovenlicht, enkele deur met kussens en een geslepen ruit, twee treden
    a,b=DC-DB_,DC+DB_; F('voordeur nr. 12 - kozijn',H,pp(ring(sbox(a,300,b,4012),65),90,210),box(a+60,b-60,70,210,3060,3240)); F('voordeur nr. 12 - bovenlicht',H,pp(ring(sbox(a+65,3240,b-65,3947),45),110,160),box(DC-22,DC+22,112,160,3240,3947)); F('voordeur nr. 12 - glas','glas',box(a+65,b-65,140,146,3240,3947)); gordijn(F,a+112,DC-25,3290,3900,128,.5); gordijn(F,DC+25,b-112,3290,3900,128,.5)
    F('voordeur nr. 12 - deur','deurdonker',box(a+65,b-65,150,205,330,3060)); g=[(sbox(a+150,1560,b-150,2920),1)]+[(sbox(p,470,q,1380),0) for p,q in((a+150,DC-35),(DC+35,b-150))]
    for P,ruit in g:
        F('voordeur nr. 12 - lijsten','deurdonker',pp(ring(P,34),128,152))
        if ruit: F('voordeur nr. 12 - ruit','glasdonker',pp(P.buffer(-34,join_style=2),142,149)); F('voordeur nr. 12 - rooster','ijzer',*[pp(ring(P.buffer(-90-60*i,join_style=2),12),132,142) for i in(0,2)],*[box(x-6,x+6,132,142,1600,2880) for x in(DC-130,DC,DC+130)])
        else: F('voordeur nr. 12 - kussens','deurdonker',pp(P.buffer(-70,join_style=2),138,152))
    F('voordeur nr. 12 - knop en brievenbus','brons',box(DC-120,DC+120,138,150,1440,1500),Part.makeSphere(32,V(b-112,110,1470))); F('voordeur nr. 12 - dagkanten','voeg',box(a-4,a,0,250,300,4010),box(b,b+4,0,250,300,4010))
    F('voordeur nr. 12 - stoep','hardsteen',box(a,b,-40,210,-200,325),box(a-60,b+60,-330,0,-200,165))
    # donkere borden naast de ramen (opschrift niet leesbaar)
    for G,c in((F,1860),(F8b,(PT[RE][0]-4.935)*1000)): G('borden','zwart',box(c-300,c+300,-34,0,1880,2250)); G('borden - rand','houtoud',pp(ring(sbox(c-300,1880,c+300,2250),22),-44,-30))
# ---------------------------------------------------------------- Wassenaarstraat: kalf boven de deur en tuinmuur in plaats van de lage aanbouw
def tuinmuur():
    B2('deur - kalf','houtoker',box(x0,x1,70,190,2775,3060)); wl=lambda x,y:(x*math.cos(RO)+y*math.sin(RO),y*math.cos(RO)-x*math.sin(RO)); A_,B_=wl(3.10,-15.10),wl(6.40,-2.62); F=Vlak(W1,A_,B_); L=F.L-12
    F('tuinmuur - kern','voeg',box(0,L,0,210,-300,2380)); F.steen(sbox(0,-300,L,2380),G3); F('tuinmuur - afdekking','plintlicht',profiel([(-45,2380),(-45,2440),(105,2490),(255,2440),(255,2380)],0,L)); F('tuinmuur - plint','plintlicht',box(0,L,-40,0,-300,480))
# ---------------------------------------------------------------- dak: leien met afgeschuinde onderhoeken (honingraat), zoals op de oude foto's
def schubben(as_,P,rijen,groep,W=214.,H=158.,e=66.):
    if P.is_empty or P.area<2e4: return
    O_,U,V_,N=[np.array(tuple(a),float) for a in as_]; x0,z0,x1,z1=P.bounds; r=np.random.default_rng(int(abs(O_@[1.,7.,13.])+abs(x0)*3+abs(U@[11.,17.,3.])*100)); shapely.prepare(P); per=[[],[],[]]; t2=lambda c,zb:O_+np.multiply.outer(c[:,0],U)+np.multiply.outer(c[:,1],V_)+np.multiply.outer(16-11*(c[:,1]-zb)/(H+e),N)
    vorm_=np.array([(-.5,e/H),(-.20,0),(.20,0),(.5,e/H),(.5,1+e/H),(-.5,1+e/H)])*[W-5,H]
    for j in range(int(z0//H)-1,int(z1//H)+1):
        for i in range(int(x0//W)-1,int(x1//W)+2):
            c=vorm_+[(i+.5*(j%2))*W,j*H]; G=Polygon(c); k=r.integers(0,3)
            if not P.intersects(G): continue
            g=[G] if P.covers(G) else [q for q in getattr(G.intersection(P),'geoms',[G.intersection(P)]) if q.geom_type=='Polygon' and q.area>300]
            for q in g:
                l=[c[[0,1,2]],c[[0,2,3]],c[[0,3,4]],c[[0,4,5]]] if q is G else [np.array(shapely.geometry.polygon.orient(d).exterior.coords)[:3] for d in shapely.constrained_delaunay_triangles(q).geoms]
                per[k]+=[t2(d,j*H) for d in l]
                if q is G: f=t2(c[:4],j*H); b=f-N*9; per[k]+=[x for m in range(3) for x in(np.array([b[m],b[m+1],f[m+1]]),np.array([b[m],f[m+1],f[m]]))]
    for k in range(3):
        if per[k]: naar_buf((groep,'leioud%d'%k),np.array(per[k]))
def windvaan():
    """pijnappel, vier hangende klokbloemen, windstreken en vaantje (foto jaren dertig: 2,65 mm per beeldpunt)"""
    x,y=CT[0]*1000,CT[1]*1000
    P1.m('loden peer en piron','lood',rev((x,y,0),[(150,19540),(118,19700),(95,19900),(92,20180),(95,20220),(155,20290),(155,20320),(95,20400),(88,20600),(150,20630),(190,20690),(150,20760),(75,20800),(66,20980),(66,21040),(130,21080),(120,21120),(50,21150),(50,21190),(0,21200)],32))
    P1.m('windvaan - stang','zinkdonker',rev((x,y,0),[(50,21180),(28,22240),(44,22260),(44,22290),(20,22310),(18,22700),(34,22740),(34,22770),(8,22800),(0,22860)],16))
    for k in range(4):
        t=math.radians(45+90*k); c,s=math.cos(t),math.sin(t); q=bez((40,21190),(190,21640),(440,21600),(470,21390),n=18); P1.m('windvaan - klokbloemen','zinkdonker',rond([(x+r*c,y+r*s,z) for r,z in q],9,8),rev((x+470*c,y+470*s,0),[(0,21410),(40,21395),(62,21330),(66,21250),(105,21170),(92,21172),(50,21255),(0,21330)],14)) if False else [P1.m('windvaan - klokbloemen','zinkdonker',T) for T in(rond([(x+r*c,y+r*s,z) for r,z in q],9,8),rev((x+470*c,y+470*s,0),[(0,21410),(40,21395),(62,21330),(66,21250),(105,21170),(92,21172),(50,21255),(0,21330)],14))]
    for l,k in(('N',90),('Z',270),('O',0),('W',180)):   # draait met de werkelijke windstreken: gevelassen staan 3 graden gedraaid
        t=math.radians(k-2.9995); c,s=math.cos(t),math.sin(t); P1.m('windvaan - windstreken','zinkdonker',rond([(x,y,21870),(x+390*c,y+390*s,21870)],8,6)); F=Vlak(P1,M=App.Matrix(c,-s,0,x, s,c,0,y, 0,0,1,0, 0,0,0,1)); F('windvaan - letters','zinkdonker',pp(letters(l,320,21955,150,'DejaVu Sans'),-5,5))
    F=Vlak(P1,M=App.Matrix(.86,-.51,0,x, .51,.86,0,y, 0,0,1,0, 0,0,0,1)); F('windvaan - vaantje','zinkdonker',pp(Polygon([(130,22300),(-20,22290),(-730,22270),(-480,22420),(-610,22560),(130,22560),(185,22450),(290,22435),(185,22415)]),-4,4))
# ================================================================ samenvoegen
def bladen(s): return [x for c in s.childShapes() for x in bladen(c)] if s.ShapeType=='Compound' else [s]
def merk(s): b=s.BoundBox; return tuple(round(q,0)+0. for q in(b.XMin,b.XMax,b.YMin,b.YMax,b.ZMin,b.ZMax,s.Area/1e3))
def bewaar(f):
    pickle.dump(dict(ob={k:(None if s is None else [q.exportBrepToString() for q in bladen(s)],g,kl) for k,(s,g,kl) in OB.items()},mes={k:np.asarray(MES[k]) for k,(s,_,_) in OB.items() if s is None},plek={k:[tuple(m.A) for m in l[0]] for k,l in IN.items()}),open(f,'wb'))
def voegsamen(f):
    """OB (nu) en de toestand van 1910 naar drie lagen: gedeeld, 'B Nu' en 'C Rond 1910'"""
    D=pickle.load(open(f,'rb')); nu=dict(OB); mn={k:np.asarray(MES[k]) for k,(s,_,_) in nu.items() if s is None}; pn={k:list(l[0]) for k,l in IN.items()}; OB.clear(); IN.clear(); B_,C_='B Nu/','C Rond 1910/'
    def uitlees(q): s=Part.Shape(); s.importBrepFromString(q); return s
    leeg=lambda a:np.zeros((0,3,3)); sl=lambda a:np.ascontiguousarray(np.round(a.reshape(-1,9),0)+0.).astype(np.int64).view([('',np.int64)]*9).ravel()
    def netzet(k,t,g,kl,pl=None):
        if len(t): mesh(k,t,g,kl,pl)
    for k in list(nu)+[k for k in D['ob'] if k not in nu]:
        a,b=nu.get(k),D['ob'].get(k)
        if k in pn or k in D['plek']:                 # onderdeel dat vaak geplaatst is: plaatsingen vergelijken
            ma=[tuple(m.A) for m in pn.get(k,[])]; mb=D['plek'].get(k,[]); r=lambda m:tuple(round(q,2)+0. for q in m); sa,sb={r(m) for m in ma},{r(m) for m in mb}; t=mn.get(k) if a else D['mes'][k]; g,kl=(a or b)[1:]
            assert a is None or a[0] is None,k
            for nm,g_,l in((k,g,[m for m in ma if r(m) in sb]),(k+' (nu)',B_+g,[m for m in ma if r(m) not in sb]),(k+' (1910)',C_+g,[m for m in mb if r(m) not in sa])):
                if l: mesh(nm,t,g_,kl,[App.Matrix(*m) for m in l])
            continue
        if a and b and a[2]==b[2] and (a[0] is None)==(b[0] is None):
            if a[0] is None: ta,tb=mn[k],D['mes'][k]; ka,kb=sl(ta),sl(tb); ia,ib=np.isin(ka,kb),np.isin(kb,ka); netzet(k,ta[ia],a[1],a[2]); netzet(k+' (nu)',ta[~ia],B_+a[1],a[2]); netzet(k+' (1910)',tb[~ib],C_+a[1],a[2])
            else:
                la,lb=bladen(a[0]),[uitlees(q) for q in b[0]]; ka,kb=[merk(q) for q in la],[merk(q) for q in lb]
                for nm,g_,l in((k,a[1],[q for q,m in zip(la,ka) if m in kb]),(k+' (nu)',B_+a[1],[q for q,m in zip(la,ka) if m not in kb]),(k+' (1910)',C_+a[1],[q for q,m in zip(lb,kb) if m not in ka])):
                    if l: zet(nm,comp(l),g_,a[2])
            continue
        if a: (netzet(k+' (nu)',mn[k],B_+a[1],a[2]) if a[0] is None else zet(k+' (nu)',a[0],B_+a[1],a[2]))
        if b: (netzet(k+' (1910)',D['mes'][k],C_+b[1],b[2]) if b[0] is None else zet(k+' (1910)',comp([uitlees(q) for q in b[0]]),C_+b[1],b[2]))
    n={q:sum(1 for _,g,_ in OB.values() if g.startswith(q)) for q in(B_,C_)}; print('samengevoegd:',len(OB),'onderdelen, waarvan',n)
