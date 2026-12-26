"""Hoekpand Stationsstraat 12-12a / Wassenaarstraat 2, Bergen op Zoom (1884, C.P. van Genk, eigen woonhuis; rijksmonument 517145) - FreeCAD-model van de buitenkant.
Draaien: scripts/bouw.sh. Document in mm, x = oost, y = noord, z = 0 = straat (NAP +6,16 m). Getekend in gevelassen: u langs de Stationsstraat naar het oosten, v naar het noorden, z omhoog (m).
Herkomst van de maten: [F] vier foto's samen teruggerekend (enkele cm), [L] laserhoogte, [B] BAG-omtrek, [O] luchtfoto, [A] aangenomen."""
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NAAM='Stationsstraat_12'
for f_ in('gereedschap','bekleding','vrij','hulp'): exec(compile(open(ROOT+'/scripts/%s.py'%f_).read(),f_+'.py','exec'))
sys.path.insert(0,ROOT+'/scripts/lokaal'); import lok
from scipy import ndimage
uu=shapely.union_all; sbox=shapely.box; tl=shapely.affinity.translate; LS=shapely.LineString; R_=random.Random(1884)
G1,G2,G3,G4,G5,G6,G9='1 Toren','2 Gevel Stationsstraat','3 Gevel Wassenaarstraat','4 Dak','5 Torenspits','6 Achterkant','9 Straat'
STEEN['lei']=(218,218,3,8); LRIJ=[(i*115.,(i+1)*115.,'lei') for i in range(150)]; WIT='roomwit'
# ================================================================ assen en verzamelaars
RO=math.radians(2.9995); MW=App.Matrix(math.cos(RO),-math.sin(RO),0,0, math.sin(RO),math.cos(RO),0,0, 0,0,1,0, 0,0,0,1)
class Vak:
    """verzamelt onderdelen (in gevelassen) per naam en zet ze als een object op hun plaats"""
    def __init__(s,g,pre): s.g,s.d,s.t,s.p=g,{},{},pre
    def __call__(s,nm,kl,*q): s.d.setdefault((nm,kl),[]).extend(x for l in q for x in(l if isinstance(l,(list,tuple)) else [l]))
    def m(s,nm,kl,T): s.t.setdefault((nm,kl),[]).append(np.asarray(T,float).reshape(-1,3,3))
    def klaar(s):
        n_=lambda n,k:s.p+n if s.p+n not in OB else s.p+n+' ('+k+')'
        for (n,k),l in s.d.items(): zet(n_(n,k),_tr(comp(l),MW),s.g,k)
        for (n,k),l in s.t.items(): mesh(n_(n,k),zetm(np.concatenate(l),nm4(MW)),s.g,k)
class Vlak:
    """een gevelvlak van A naar B (van buiten gezien van links naar rechts), of een vrije plaatsing; tekent lokaal: x rechts, -y naar buiten (mm)"""
    def __init__(s,S,A=None,B=None,M=None):
        s.S=S; s.M=M if M is not None else vlak(A,B)[0]; s.L=math.dist(A,B)*1000 if A else 0; s.N=nm4(s.M)
    def __call__(s,nm,kl,*q): s.S(nm,kl,*[_tr(x,s.M) for l in q for x in(l if isinstance(l,(list,tuple)) else [l])])
    def m(s,nm,kl,T): s.S.m(nm,kl,zetm(np.asarray(T,float).reshape(-1,3,3),s.N))
    def steen(s,P,g,d=0.): bekleed(assen(MW*s.M*schuif(0,d,0)),P.buffer(0),RB('bak'),g)
    def plek(s,x,y,z): return MW*s.M*schuif(x,y,z)
T1=Vak(G1,'Toren - '); S1=Vak(G2,'Stationsstraat - '); W1=Vak(G3,'Wassenaarstraat - '); D1=Vak(G4,'Dak - '); P1=Vak(G5,'Spits - '); A1=Vak(G6,'Achtergevel - ')
ring=lambda P,b:P.difference(P.buffer(-b,join_style=2))
def pm(polys,y0,y1):
    """veelhoeken (x,z) als plat blokje van y0 (voor) tot y1, als driehoeken"""
    t=[]
    for P in polys:
        for g in getattr(P,'geoms',[P]):
            if g.geom_type!='Polygon' or g.area<60: continue
            for d in shapely.constrained_delaunay_triangles(g).geoms: c=list(shapely.geometry.polygon.orient(d).exterior.coords)[:3]; t.append([(x,y0,z) for x,z in c])
            for r in[g.exterior]+list(g.interiors):
                c=list((shapely.LinearRing(r.coords[::-1]) if r.is_ccw!=(r is g.exterior) else r).coords)
                for (a,b),(e,f) in zip(c,c[1:]): t+=[[(a,y0,b),(a,y1,b),(e,y1,f)],[(a,y0,b),(e,y1,f),(e,y0,f)]]
    return np.array(t,float).reshape(-1,3,3)
def glyf(t,fam='DejaVu Serif',gew='bold'):
    P=Polygon()
    for p in TextPath((0,0),t,size=100,prop=FontProperties(family=fam,weight=gew)).to_polygons():
        if len(p)>3: P=P.symmetric_difference(Polygon(p).buffer(0))
    return P
def letters(t,x,z,h,fam='DejaVu Serif',br=1.): P=glyf(t,fam); a=P.bounds; k=h/(a[3]-a[1]); P=shapely.affinity.scale(P,k*br,k,origin=(0,0)); a=P.bounds; return tl(P,x-(a[0]+a[2])/2,z-(a[1]+a[3])/2).simplify(.4)
def rev(p,pr,n=40): return lat(*[(max(r,.5),z) for r,z in pr],n=n,o=p)
rond=lambda P,r,n=8:veeg(np.array(P,float),ROND(r,n))
# ================================================================ omtrek [B, F]
CT=(6.476,5.161); AP=1.985; t8=math.tan(math.pi/8); AX=lambda k,ap:(CT[0]+ap*math.cos(math.radians(k)),CT[1]+ap*math.sin(math.radians(k)))
def oct_(ap,u=CT[0],v=CT[1]): return [(u+ap/math.cos(math.pi/8)*math.cos(math.radians(22.5+45*i)),v+ap/math.cos(math.pi/8)*math.sin(math.radians(22.5+45*i))) for i in range(8)]      # hoek i = einde van vlak i (0 = oost, tegen de klok in)
O8=oct_(AP); UE,UM,UG,UW=7.298,4.50,.45,-4.95; VM,VR=6.99,-2.85
PT=[(6.40,VR),(7.513,1.325),(UE,1.50),O8[6],O8[7],O8[0],O8[1],O8[2],(O8[2][0]-(O8[2][1]-6.90),6.90),(UM,6.90),(UM,VM),(UW,VM)]
S_=[0.]
for a,b in zip(PT,PT[1:]): S_.append(S_[-1]+math.dist(a,b))
BL,CH,DB,SE,OO,NO,NN,ST,RE,TR,HG=range(11); XG=(UM-UG)*1000      # vlaknummers; XG = grens 12a / 12 langs de hoofdgevel
def gordel(S,nm,kl,prof,gaten=(),pad=None,s0=0.,s1=None):
    """band langs de omtrek (profiel in m), onderbroken bij gaten (vlak, x0, x1 in mm)"""
    s1=S_[-1] if s1 is None else s1; g=sorted((S_[f]+a/1000,S_[f]+b/1000) for f,a,b in gaten); e=[s0]+sum([[a,b] for a,b in g],[])+[s1]; L=LS(PT)
    for a,b in zip(e[::2],e[1::2]):
        a,b=max(a,s0),min(b,s1)
        if b-a<.02: continue
        p=[tuple(L.interpolate(a).coords[0])]+[PT[i] for i,q in enumerate(S_) if a+1e-4<q<b-1e-4]+[tuple(L.interpolate(b).coords[0])]; S(nm,kl,omloop(prof,p))
def sg(f,x=0.): return S_[f]+x/1000
# ================================================================ bouwstenen van de gevel
KOPPEN=[[],[],[]]; ANKERS=[]
def kop(F,x,z,i=None): i=len(sum(KOPPEN,[]))%3 if i is None else i; KOPPEN[i].append(F.plek(x,-14,z))
def ruit(R,cx,cz,b=112,h=56,per=3,fase=0):
    """ruitpatroon van koppen: geel met donkerrode ruiten"""
    x0,z0,x1,z1=R.bounds; q={0:[],1:[]}
    for i in range(int((x0-cx)/b)-1,int((x1-cx)/b)+2):
        for j in range(int((z0-cz)/h)-1,int((z1-cz)/h)+2):
            c=sbox(cx+(i-.5)*b+4,cz+(j-.5)*h+4,cx+(i+.5)*b-4,cz+(j+.5)*h-4).intersection(R)
            if c.area>250: q[int((abs(i)+abs(j)+fase)%per==0)].append(c)
    return q[0],q[1]
def vlecht(R,cx,cz,hoek,p=70.):
    """gele strekken in keperverband op een donkerrode grond"""
    r=math.hypot(R.bounds[2]-R.bounds[0],R.bounds[3]-R.bounds[1]); n=int(r/p/2)+4; q=[]; e=11
    for t in range(-n,n+1):
        for s in range(-n//3-2,n//3+3):
            for a,b,w,h in((t+6*s,t,3,1),(t+6*s+3,t-2,1,3)):
                P=shapely.affinity.rotate(sbox(a*p+e,b*p+e,(a+w)*p-e,(b+h)*p-e),hoek,origin=(0,0)); P=tl(P,cx,cz)
                if P.intersects(R):
                    P=P.intersection(R)
                    if P.area>250: q.append(P)
    return q,[]
def mozaiek(F,R,soort,cx,cz,d,fase=0):
    """gekleurd metselwerk in vlak R op diepte d"""
    F('mozaiek - grond','mosrood',pp(R,d,d+60)); g,r=ruit(R,cx,cz,fase=fase) if soort=='ruit' else vlecht(R,cx,cz,soort)
    k=[[],[]]
    for x in g: k[R_.random()<.35].append(x)
    for i in(0,1):
        if k[i]: F.m('mozaiek - gele steen %d'%(i+1),'mosgeel%d'%i,pm(k[i],d-7,d+2))
    if r: F.m('mozaiek - rode steen','mosdonker',pm(r,d-6,d+2))
def boogvorm(a,h,vol):
    """binnenlijn van een boog, van rechts naar links; vol = halve ellips, anders cirkelsegment"""
    if vol: return np.array([(a*math.cos(t),h*math.sin(t)) for t in np.linspace(0,math.pi,97)])
    R=(a*a+h*h)/(2*h); t=math.asin(a/R); return np.array([(R*math.sin(q),h-R+R*math.cos(q)) for q in np.linspace(t,-t,49)])
def boog_(F,xm,z0,a,h,vol,soort,t=235.,sl=True,diep=70.,fase=0,kopi=None):
    """boogveld met mozaiek, rollaag van oranjerode strekken en sluitsteen met kop; geeft (veld, veld + rollaag)"""
    p=boogvorm(a,h,vol); T=tl(Polygon(list(p)),xm,z0).buffer(0); d=np.gradient(p,axis=0); n=np.stack([d[:,1],-d[:,0]],1); n/=np.linalg.norm(n,axis=1)[:,None]; n=n if n[len(n)//2][1]>0 else -n
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; m=max(7,int(s[-1]/66)); m+=1-m%2; q=[]; g=4.
    for i in range(m):
        e=[s[-1]*i/m+g,s[-1]*(i+1)/m-g]; P=[np.array([np.interp(x,s,p[:,k]) for k in(0,1)]) for x in e]; N=[np.array([np.interp(x,s,n[:,k]) for k in(0,1)]) for x in e]
        for r0,r1 in(((0,t*.48),(t*.48+8,t)) if i%2 else ((0,t),)): q.append(tl(Polygon([P[0]+N[0]*r0,P[1]+N[1]*r0,P[1]+N[1]*r1,P[0]+N[0]*r1]),xm,z0))
    G=tl(Polygon([tuple(x) for x in p]+[tuple(x) for x in(p+n*t)[::-1]]),xm,z0).buffer(0); k=[[],[],[]]
    for x in q: k[R_.randrange(3)].append(x)
    for i in range(3): F.m('rollagen %d'%(i+1),'borst%d'%i,pm(k[i],-15,4))
    F('rollagen - voeg','voeg',pp(G,-5,60)); mozaiek(F,T,soort,xm,z0+h*.42,diep,fase)
    if sl: kop(F,xm,z0+h+t*.5,kopi)
    return T,T.union(G).buffer(3).buffer(-3)
def raam(F,x0,x1,z0,z1,zk=None,stijl=False,scherm=0.,d=75,kz=62,nm='ramen',kl='taupe'):
    """crème kozijn, taupe ramen, glas en eventueel een half neergelaten wit rolgordijn"""
    K=sbox(x0,z0,x1,z1); F(nm+' - kozijn',WIT,pp(ring(K,kz),d,d+100)); vk=[(z0,z1)] if zk is None else [(z0,zk-45),(zk+45,z1)]; xs=[(x0,x1)] if not stijl else [(x0,(x0+x1)/2+18),((x0+x1)/2-18,x1)]
    if zk is not None: F(nm+' - kalf',WIT,box(x0+kz-5,x1-kz+5,d-18,d+95,zk-50,zk+50))
    for a,b in vk:
        for i,(c,e) in enumerate(xs):
            R=sbox(c+(kz if i==0 else 0),a+(kz if a==z0 else 0),e-(kz if i==len(xs)-1 else 0),b-(kz if b==z1 else 0)); F(nm+' - ramen',kl,pp(ring(R,52),d+22,d+70)); G=R.buffer(-52,join_style=2); F(nm+' - glaslat',kl,pp(ring(G.buffer(9,join_style=2),9),d+14,d+24)); F(nm+' - glas','glas',pp(G,d+44,d+50))
            if scherm: g=G.bounds; zt=max(g[1],z1-(z1-z0)*scherm); (F(nm+' - rolgordijnen','rolgordijn',box(g[0]-4,g[2]+4,d+38,d+44,zt,g[3]+4),box(g[0]-4,g[2]+4,d+34,d+44,zt-20,zt)) if zt<g[3]-10 else None)
def dorpel(F,x0,x1,z0,z1,uit=78): F('raamdorpels',WIT,profiel([(-uit,z0+25),(-uit,z1-62),(110,z1),(110,z0),(-uit+20,z0)],x0,x1))
def oren(F,xm,a,z=4170.,h=285.): F('banden - oren naast de bogen',WIT,*[pp(Polygon([(xm+s*(a+4),z-20),(xm+s*(a+185),z-20),(xm+s*(a+185),z+h*.62),(xm+s*(a+150),z+h),(xm+s*(a+75),z+h)]),-34,60) for s in(-1,1)])
def gevelsteen(F,P,g,open_=(),veld=(),weg=(),dik=300):
    """muur: massief met openingen; veld = verdiepte boogvelden, weg = waar geen baksteen komt"""
    F('muur (voegkleur)','voeg',pp(P.difference(uu(list(open_)+list(veld))) if open_ or veld else P,0,dik)); F.steen(P.difference(uu(list(open_)+list(veld)+list(weg))) if open_ or veld or weg else P,g)
def console(F,x,z0,z1,d,kl=WIT,b=88,st=True):
    """geschoorde houten console: muurstijl, ligger en licht gebogen schoor"""
    q=bez((-20,z0+90),(-d*.30,z0+(z1-z0)*.42),(-d+60,z1-60),n=9); n=np.gradient(q,axis=0); n/=np.linalg.norm(n,axis=1)[:,None]; n=np.stack([-n[:,1],n[:,0]],1)*46; F('consoles',kl,profiel([tuple(a) for a in q+n]+[tuple(a) for a in(q-n)[::-1]],x-b/2,x+b/2))
    if st: F('consoles',kl,box(x-b/2,x+b/2,-72,0,z0,z1),box(x-b/2,x+b/2,-d,0,z1-85,z1)); F('consoles - voet',kl,profiel([(0,z0-70),(-50,z0-45),(-92,z0-8),(-92,z0+14),(0,z0+14)],x-b/2-12,x+b/2+12))
# ================================================================ 1. toren [F]
TV=[Vlak(T1,PT[i],PT[i+1]) for i in(SE,OO,NO,NN)]; tm=TV[0].L/2; Lt=TV[0].L
for i,F in enumerate(TV):
    o=[sbox(tm-500,620,tm+500,3060),sbox(tm-500,3240,tm+500,4010),sbox(tm-490,5490,tm+490,7830),sbox(tm-430,9700,tm+430,11285)]; b0=boog_(F,tm,4170,520,165,False,'ruit',215); b1=boog_(F,tm,8010,500,530,True,45 if i in(1,3) else 0); b2=boog_(F,tm,11456,450,370,True,'ruit',fase=i%2)
    p1=sbox(tm-500,4945,tm+500,5285); p2=sbox(tm-440,9240,tm+440,9505); mozaiek(F,p1,0 if i in(1,3) else 45,tm,5110,35); mozaiek(F,p2,45,tm,9370,35)
    gevelsteen(F,sbox(0,-300,Lt,13080),G1,o,[b0[0],b1[0],b2[0],p1,p2],[b0[1],b1[1],b2[1]]); oren(F,tm,520)
    # begane grond: winkelraam tot vlak boven de plint, grijs paneel, bovenlicht
    raam(F,tm-500,tm+500,620,2775,nm='winkelramen',kz=58); F('winkelramen - dorpel','hardsteen',box(tm-505,tm+505,-15,120,560,622)); F('grijze panelen','paneelgrijs',box(tm-500,tm+500,-22,120,2775,3062)); raam(F,tm-500,tm+500,3240,4012,nm='bovenlichten',scherm=1.)
    raam(F,tm-490,tm+490,5490,7835,6995,nm='ramen verdieping',scherm=(.42,.34,.55,.30)[i]); dorpel(F,tm-505,tm+505,5280,5492); raam(F,tm-430,tm+430,9700,11290,nm='ramen torenkamer',scherm=.97); dorpel(F,tm-450,tm+450,9500,9705)
    for x in(tm-700,tm+700): console(F,x,11430,12560,440); ANKERS.append(F.plek(x+(26 if x>tm else -26),-10,8300))
# de vier vlakken die pas boven het dak vrijkomen
for k in(135,180,225,270):
    i=int(k/45); F=Vlak(T1,O8[i-1],O8[i]); gevelsteen(F,sbox(0,8900,Lt,13080),G1); [console(F,x,11430,12560,440) for x in(tm-700,tm+700)]
rondom=[AX(180,AP)]+[O8[(4+i)%8] for i in range(8)]+[AX(180,AP)]; T1('kroonlijst onder de torenkamer',WIT,omloop([(-.05,8.893),(.02,8.893),(.03,8.94),(.055,8.98),(.085,9.03),(.095,9.05),(.095,9.12),(0,9.225),(-.05,9.225)],rondom))
def tband(nm,z0,z1,d,g): 
    q=[]
    for i in range(8):
        a,b=O8[i-1],O8[i]; e=d*t8*1000; F=Vlak(T1,a,b); x=[-e]+([tm-g,tm+g] if g and i in(7,0,1,2) else [])+[Lt+e]
        for c,f in zip(x[::2],x[1::2]): F(nm,WIT,box(c,f,-d*1000,60,z0,z1))
tband('banden',9500,9710,.034,440); tband('banden',11280,11456,.034,0); tband('banden - fries',12350,12500,.03,0)
# ---- overstek van de spits
T1('dakrand - boeiboord',WIT,omloop([(.38,12.50),(.465,12.50),(.465,12.585),(.48,12.60),(.48,12.655),(.505,12.68),(.505,12.735),(.38,12.735)],rondom)); T1('dakrand - beschot','soffit',omloop([(-.1,13.16),(.43,12.60),(.43,12.70),(-.1,13.26)],rondom))
for i in range(8): F=Vlak(T1,O8[i-1],O8[i]); F('dakrand - spanten','soffit',*[profiel([(20,13040),(-440,12555),(-440,12640),(20,13120)],x-32,x+32) for x in(tm-420,tm,tm+420)])
T1('donkere ruimte achter de ramen','nacht',prisma([mm(p) for p in oct_(1.72)],150,12700))
# ================================================================ banden rondom [F]
gB=[(f,tm-500,tm+500) for f in(SE,OO,NO,NN)]; PLAT_=lambda z0,z1,d=.034:[(-.1,z0),(d,z0),(d,z1),(-.1,z1)]; sN=sg(HG,XG)
vlkken=((W1,0.,S_[SE]),(T1,S_[SE],S_[ST]),(S1,S_[ST],None))
R1,R2,N1,N2,DW=860,2860,5470,7675,535                                                                              # hartlijnen van de vensters langs de Stationsstraat, halve breedte
eerste=[(f,tm-490,tm+490) for f in(SE,OO,NO,NN)]+[(DB,330,1550)]+[(HG,c-DW+10,c+DW-10) for c in(R1,R2,N1,N2)]
for S,a,b in vlkken:
    e=min(b or 99,sN); gordel(S,'plint','plintzwart',[(-.05,-.3),(.045,-.3),(.045,.50),(.03,.53),(-.05,.53)],[(DB,-200,1900),(HG,450,3630)],s0=a,s1=e)
    gordel(S,'waterslag',WIT,[(-.06,1.14),(0,1.14),(.05,1.155),(.062,1.18),(.062,1.27),(.03,1.33),(.022,1.42),(0,1.46),(-.06,1.46)],gB+[(DB,30,1650),(HG,450,3630)],s0=a,s1=e)
    gordel(S,'banden',WIT,PLAT_(3.06,3.24),s0=a,s1=e); gordel(S,'banden',WIT,PLAT_(4.01,4.172),s0=a,s1=e)
    gordel(S,'kroonlijst onder de verdieping',WIT,[(-.05,4.645),(.02,4.645),(.03,4.69),(.05,4.72),(.085,4.77),(.098,4.79),(.098,4.86),(0,4.95),(-.05,4.95)],s0=a,s1=e)
    gordel(S,'banden',WIT,PLAT_(5.28,5.496),eerste,s0=a,s1=b); gordel(S,'banden',WIT,PLAT_(6.90,7.10),eerste,s0=a,s1=b); gordel(S,'banden',WIT,PLAT_(7.83,8.012,.04),s0=a,s1=b)
# ================================================================ 2. gevel Stationsstraat [F]
F8,F8b,F9=Vlak(S1,PT[ST],PT[ST+1]),Vlak(S1,PT[RE],PT[RE+1]),Vlak(S1,PT[TR],PT[TR+1]); FH=Vlak(S1,PT[HG],PT[HG+1]); LH=FH.L
for F in(F8,F8b,F9): gevelsteen(F,sbox(0,-300,F.L,9800),G2,dik=250)
xg=lambda u:(UM-u)*1000; GH,GT,GS=xg(-2.),12000.,1.05; onder=lambda x:GT-GS*abs(x-GH)
o=[sbox(450,-20,3630,3060)]+[sbox(c-DW,3240,c+DW,4010) for c in(R1,R2)]+[sbox(c-DW+10,5490,c+DW-10,7830) for c in(R1,R2,N1,N2)]+[sbox(GH-550,9230,GH+550,10350),sbox(4430,60,9150,4060)]
v,w=[],[]
for c in(R1,R2): a,b=boog_(FH,c,4170,540,165,False,'ruit',215); v.append(a); w.append(b); oren(FH,c,540)
for i,c in enumerate((R1,R2,N1,N2)): a,b=boog_(FH,c,8010,520,530,True,'ruit',fase=i%2); v.append(a); w.append(b)
a,b=boog_(FH,GH,10520,600,190,False,'ruit',200); v.append(a); w.append(b)
for c in(R1,R2): p=sbox(c-520,4945,c+520,5285); mozaiek(FH,p,45,c,5110,35); v.append(p)
PH=Polygon([(0,-300),(LH,-300),(LH,onder(LH)-30),(GH,GT-30),(GH-(GT-9750)/GS,9720),(0,9720)]); gevelsteen(FH,PH,G2,o,v,w+[sbox(XG+50,-300,LH+1,5130)])
for c in(R1,R2,N1,N2): raam(FH,c-DW+10,c+DW-10,5490,7835,6995,True,nm='ramen verdieping',scherm=.33 if c in(R1,N2) else 0.); dorpel(FH,c-DW-5,c+DW+5,5280,5492)
for c in(R1,R2): raam(FH,c-DW,c+DW,3240,4012,nm='bovenlichten')
raam(FH,GH-550,GH+550,9230,10352,None,True,nm='zolderraam'); FH('zolderraam - middenstijl',WIT,box(GH-45,GH+45,45,170,9230,10350)); dorpel(FH,GH-600,GH+600,9080,9235,65)
for z0,z1,q in((8830,8995,((4080,GH-600),(GH+600,LH))),(10345,10520,((GH-1370,GH+1370),))):
    for a,b in q: FH('banden topgevel',WIT,pp(sbox(a,z0,b,z1).intersection(PH),-34,60))
# ---- winkelpui 12a (vernieuwd): grijze luifel, glasdeur en winkelraam
FH('pui 12a - luifel','paneelgrijs',box(400,4090,-260,130,2775,3045)); FH('pui 12a - luifelrand','zinkdonker',box(390,4100,-272,100,3045,3062))
def ruit_(nm,kl,a,b,z0,z1,d=95,s=62): R=sbox(a,z0,b,z1); FH(nm+' - puien',kl,pp(ring(R,s),d,d+70)); FH(nm+' - glas','glas',pp(R.buffer(-s,join_style=2),d+30,d+38))
ruit_('pui 12a','taupe',450,1520,-10,2090); ruit_('pui 12a','taupe',450,1520,2040,2780); ruit_('pui 12a','taupe',1470,3630,420,2090); ruit_('pui 12a','taupe',1470,3630,2040,2780); FH('pui 12a - borstwering','paneelgrijs',box(1470,3630,90,165,-20,430)); FH('pui 12a - deurgreep','staal',buis((1370,60,900),(1370,60,1500),14),*[buis((1370,60,z),(1370,100,z),8) for z in(930,1470)]); FH('pui 12a - drempel','hardsteen',box(450,3630,-40,300,-60,14))
# ---- winkelpui 12 (indeling naar foto uit 2010, zonder reclame): zwart natuursteen met witte puien
FH('pui 12 - zwarte natuursteen','zwartsteen',pp(sbox(XG+60,-300,LH,5110).difference(sbox(4430,60,9150,4060)),-46,0)); FH('pui 12 - voegen','ijzer',*[box(XG+60,LH,-47,-44,z-2,z+2) for z in(4430,4770)],*[box(x-2,x+2,-47,-44,4060,5110) for x in(5600,6800,8000)])
xs=[4430,5900,7180,9150]
for a,b in zip(xs,xs[1:]): dr=a==5900; ruit_('pui 12','kozijnwit',a,b,60 if dr else 420,2150,60,55); ruit_('pui 12','kozijnwit',a,b,2110,4060,60,55); (None if dr else FH('pui 12 - borstwering','kozijnwit',box(a,b,60,130,60,430)))
FH('pui 12 - deurgreep','staal',buis((6050,25,950),(6050,25,1500),14),*[buis((6050,25,z),(6050,70,z),8) for z in(980,1470)]); FH('pui 12 - drempel','hardsteen',box(4430,9150,-46,300,-300,62))
S1('donkere ruimte achter de ramen','nacht',prisma([mm(p) for p in[(UW+.35,VR+.4),(6.0,VR+.4),(6.75,1.1),(6.75,3.2),(4.6,5.2),(4.6,6.28),(UW+.35,6.28)]],80,9000)); D1('donkere ruimte achter het zolderraam','nacht',box(-2900,-1100,5300,6500,9000,10900))
# ---- gevelstenen, brievenbus, straatnaam
x5=lambda u:(PT[RE][0]-u)*1000; a,b=x5(5.34),x5(4.65); m_=(a+b)/2; R=sbox(a,7225,b,7680)
F8b('gevelsteen ANNO 1884','beeldsteen',pp(R,-26,40),pp(ring(R,34),-46,-20)); F8b('gevelsteen ANNO 1884 - letters','hardsteen',pp(letters('ANNO',m_,7550,95,br=1.05),-34,-24),pp(letters('1884',m_,7385,125,br=1.05),-34,-24))
rol=lambda x,z,k,kk:[x_ for x_ in[(vlk(krul(x,z,h_,330,52,s_),-40)) for h_,s_ in k]]
for x,z,h_,s_ in((a,7680,100,-1),(b,7680,80,1),(a,7225,260,1),(b,7225,280,-1)): F8b.m('gevelsteen ANNO 1884 - krullen','beeldsteen',veeg(np.array(vlk(krul(x,z,h_,300,48,s_),-28)),PLAT(26,34),vn=(0,1,0)))
a,b=x5(5.32),x5(4.60); m_=(a+b)/2; R=sbox(a+30,3410,b-30,3845); F8b('gevelsteen tekengerei','beeldsteen',pp(R,-26,40),pp(ring(R,30),-48,-20))
bz=lambda *q:np.array(q,float); F=F8b; k_='gevelsteen tekengerei - passer, haak en tekenrol'
F.m(k_,'beeldsteen',np.concatenate([rond([(m_-130,-52,3480),(m_+18,-52,3775)],9),rond([(m_+110,-52,3480),(m_+18,-52,3775)],9),rev((m_+18,-52,3770),[(0,-20),(20,-14),(24,8),(12,26),(0,34)],12),rond([(m_-60,-54,3620),(m_+20,-58,3600),(m_+75,-54,3630)],6)])); F.m(k_,'beeldsteen',np.concatenate([rond([(m_-215,-50,3560),(m_+190,-50,3700)],30,12),rond([(m_-222,-50,3558),(m_-210,-50,3562)],40,12),rond([(m_+185,-50,3698),(m_+198,-50,3703)],40,12)])); F(k_,'beeldsteen',pp(ring(Polygon([(m_-190,3470),(m_-40,3470),(m_-190,3700)]),20),-44,-24))
for x,z,h_,s_ in((a+30,3845,100,-1),(b-30,3845,80,1),(a+30,3410,260,1),(b-30,3410,280,-1)): F8b.m('gevelsteen tekengerei - krullen','beeldsteen',veeg(np.array(vlk(krul(x,z,h_,320,50,s_),-28)),PLAT(28,36),vn=(0,1,0)))
m_=x5(4.935); F8b('brievenbussteen',WIT,pp(Polygon([(m_-205,1475),(m_+205,1475),(m_+205,1680),(m_+225,1680),(m_+225,1715),(m_,1790),(m_-225,1715),(m_-225,1680),(m_-205,1680)]),-52,30)); F8b('brievenbussteen - klep','brons',box(m_-140,m_+140,-60,-48,1555,1635)); F8b('brievenbussteen - gleuf','zwart',box(m_-115,m_+115,-63,-58,1600,1614))
m_=x5(5.0); F8b('straatnaambord','bordblauw',box(m_-330,m_+330,-46,-32,3095,3205)); F8b('straatnaambord - letters','kozijnwit',pp(letters('Stationsstraat',m_,3150,58,'DejaVu Sans'),-48,-45)); FH('huisnummer 12a','kozijnwit',box(170,320,-16,-6,1690,1790)); FH('huisnummer 12a - cijfers','zwart',pp(letters('12a',245,1740,52,'DejaVu Sans'),-18,-15))
for F,x in((F8b,int(F8b.L-60)),(FH,1860),(FH,6572)): ANKERS.append(F.plek(x,-10,8300))
def pijp(F,x,z0,z1,nm='regenpijp'): F(nm,'zink',Part.makeCylinder(42,z1-z0,V(x,-85,z0))); F(nm+' - beugels','zinkdonker',*[Part.makeCylinder(50,34,V(x,-85,z)) for z in np.arange(z0+500,z1,1900)],*[box(x-14,x+14,-60,0,z+4,z+30) for z in np.arange(z0+500,z1,1900)])
pijp(FH,XG-30,0,8700); FH('regenpijp','zink',buis((XG-30,-85,8690),(XG-30,-640,8960),42))
for x in(105,): console(F8b,x,8080,9010,700,st=False)
console(F8b,F8b.L-190,8080,9010,700,st=False)
for u in(4.29,2.63,2.35,.70): console(FH,xg(u),8080,9010,730,st=False)
for u in(.25,-.24,-3.98,-4.50): x=xg(u); console(FH,x,8080,onder(x)-90,800,st=False)
for F,l in((F8b,(105,F8b.L-190)),(FH,[xg(u) for u in(4.29,2.63,2.35,.70,.25,-.24,-3.98,-4.50)])): F('consoles - voet',WIT,*[profiel([(0,7930),(-60,7965),(-108,8020),(-108,8130),(0,8240)],x-56,x+56) for x in l])
# ================================================================ 3. gevel Wassenaarstraat [F]
B0,B1_,B2=Vlak(W1,PT[0],PT[1]),Vlak(W1,PT[1],PT[2]),Vlak(W1,PT[2],PT[3]); L0,L2=B0.L,B2.L; rx=L0-2210; rr=Polygon([(rx+140*math.cos(t),2290+140*math.sin(t)) for t in np.linspace(0,2*math.pi,33)])
gevelsteen(B0,sbox(0,-300,L0,9520),G3,[rr],weg=[rr.buffer(70)]); gevelsteen(B1_,sbox(0,-300,B1_.L,9600),G3,dik=250); B0('rond raampje','kerk2',pp(rr.buffer(70).difference(rr),-14,60)); B0('rond raampje - rooster','ijzer',pp(uu([sbox(rx-8+i*70,2150,rx+8+i*70,2430) for i in(-1,0,1)]+[sbox(rx-150,2290-8+i*70,rx+150,2290+8+i*70) for i in(-1,0,1)]).intersection(rr),60,72)); B0('rond raampje - glas','glasdonker',pp(rr,90,96))
B0('grijze band','paneelgrijs',box(0,L0-60,-52,0,2775,3055)); x0,x1=38,1645; hm=(x0+x1)/2; o=[sbox(x0,790,x1,3060),sbox(x0,3240,x1,4010),sbox(330,5490,1550,7830)]; a0=boog_(B2,hm,4170,770,185,False,'ruit',215); a1=boog_(B2,940,8010,590,530,True,'ruit'); p=sbox(330,4945,1550,5285); mozaiek(B2,p,45,940,5110,35)
gevelsteen(B2,sbox(0,-300,L2,9700),G3,o,[a0[0],a1[0],p],[a0[1],a1[1]]); raam(B2,330,1550,5490,7835,6995,True,nm='raam verdieping'); dorpel(B2,315,1565,5280,5492)
B2('bovenlicht - kozijn',WIT,pp(ring(sbox(x0,3240,x1,4012),55),70,170)); R=sbox(x0+55,3295,x1-55,3957)
for i in range(3): q=sbox(x0+55+i*(x1-x0-110)/3,3295,x0+55+(i+1)*(x1-x0-110)/3,3957); B2('bovenlicht - ramen','taupe',pp(ring(q,34),92,140)); B2('bovenlicht - glas','glas',pp(q.buffer(-34),112,118))
B2('luifel boven de deur','paneelgrijs',box(-60,L2-20,-330,200,2775,3045)); B2('luifel boven de deur - rand','zinkdonker',box(-70,L2-12,-342,100,3045,3062))
# ---- dubbele deur met kussenpanelen en smeedijzeren gehengen
B2('deur - kozijn',WIT,box(x0,x0+72,70,190,800,2775),box(x1-72,x1,70,190,800,2775)); y=130
for s in(-1,1):
    a,b=(hm-752+0,hm-3) if s<0 else (hm+3,hm+752); a=max(a,x0+70); b=min(b,x1-70); B2('deur','deurzwart',box(a,b,y,y+55,812,2772)); w_=b-a
    for z0,z1 in((900,1420),(1530,2010),(2120,2680)):
        for i in(0,1): c0=a+55+i*(w_-60)/2; c1=c0+(w_-60)/2-50; q=sbox(c0,z0,c1,z1); B2('deur - paneellijsten','deurzwart',pp(ring(q,24),y-20,y+4)); B2('deur - kussens','deurzwart',veelvlak([[(c0+34,y,z0+34),(c1-34,y,z0+34),(c1-34,y,z1-34),(c0+34,y,z1-34)][::-1],[(c0+80,y-26,z0+80),(c1-80,y-26,z0+80),(c1-80,y-26,z1-80),(c0+80,y-26,z1-80)]]+[[[(c0+34,y,z0+34),(c1-34,y,z0+34),(c1-34,y,z1-34),(c0+34,y,z1-34)][k] for k in(i_,(i_+1)%4)]+[[(c0+80,y-26,z0+80),(c1-80,y-26,z0+80),(c1-80,y-26,z1-80),(c0+80,y-26,z1-80)][k] for k in((i_+1)%4,i_)] for i_ in range(4)]))
    h0=a if s<0 else b; e=-s                                                                                        # gehengen vanaf de scharnierkant
    for z in(1475,2065): 
        B2('deur - gehengen','ijzer',box(min(h0,h0+e*430),max(h0,h0+e*430),y-40,y,z-19,z+19)); x=h0+e*430
        for h_,k in((0,1),(0,-1),(52,1),(-52,-1)): p_=np.array(krul(0,0,h_,230,36,k,30 if h_ else 60)); B2.m('deur - gehengen','ijzer',veeg(np.array(vlk([(x+e*q[0],z+q[1]) for q in p_],y-34)),PLAT(18,12),vn=(0,1,0)))
        for t in(120,290):
            for k in(1,-1): p_=np.array(krul(0,0,k*60,190,32,k,20)); B2.m('deur - gehengen','ijzer',veeg(np.array(vlk([(h0+e*(t+q[0]),z+q[1]) for q in p_],y-34)),PLAT(15,12),vn=(0,1,0)))
    B2('deur - slotplaat','ijzer',box(hm+s*60-38,hm+s*60+38,y-34,y,1590,1930)); B2.m('deur - knoppen','ijzer',zetm(rev((0,0,0),[(0,0),(16,2),(14,34),(34,48),(38,66),(24,82),(0,86)],16),naar((hm+s*60,y-32,1790),(0,-1,0))))
B2('deur - naald','deurzwart',box(hm-24,hm+24,y-26,y,812,2772))
# ---- hardstenen stoep met smeedijzeren hek
TRE=[(.81,.16),(.65,.46),(.49,.74),(.33,1.02),(.17,1.30)]
for i,(z,d) in enumerate(TRE): B2('stoep - treden','hardsteen',box(-10,L2-15,-d*1000,140 if i==0 else -TRE[i-1][1]*1000+40,-200,z*1000-52)); B2('stoep - treden','hardsteen',box(-22,L2-6,-d*1000-28,140 if i==0 else -TRE[i-1][1]*1000+40,z*1000-52,z*1000))
B2('stoep - wangen','hardsteen',profiel([(0,-200),(0,900),(-180,900),(-1330,240),(-1330,-200)],-175,-10),box(L2+10,L2+900,-1030,-900,-200,330)); hy=lambda y,z:z+ (900 if y>-180 else 900-(-180-y)*.574)
leun=lambda x:[(x,-30,1700),(x,-190,1700),(x,-1240,1100),(x,-1330,1075),(x,-1395,1020),(x,-1392,955),(x,-1340,940),(x,-1315,975)]
for x in(-92,L2+20):
    q=np.array(leun(x)); t=np.linspace(0,len(q)-1,60); q=np.stack([np.interp(t,np.arange(len(q)),q[:,k]) for k in range(3)],1); q=np.concatenate([q[:3],ndimage.uniform_filter1d(q,5,axis=0)[3:]]); B2.m('stoep - hek','ijzer',veeg(q,PLAT(16,38),vn=(1,0,0)))
    for y in np.arange(-240,-1300,-118):
        zt=1700-(-190-y)*.571 if y<-190 else 1700; zb=(900-(-180-y)*.574 if x<0 else max([z*1000 for z,d in TRE if -y<d*1000+28]+[0])); B2.m('stoep - hek','ijzer',rond([(x,y,zb),(x,y,zt)],8,6)); zm=(zb+zt)/2+60
        for k in(1,-1): B2.m('stoep - hek','ijzer',veeg(np.array([(x,y+q[0],zm+q[1]) for q in krul(0,0,90-k*28,215,30,-k)]),PLAT(10,7),vn=(1,0,0)))
    B2.m('stoep - hek','ijzer',np.concatenate([rond([(x,-1300,130 if x>0 else 250),(x,-1300,1130)],16),rev((x,-1300,1130),[(20,0),(30,12),(16,24),(34,48),(38,66),(26,90),(8,108),(0,130)],14)]))
hx0,hx1=L2+20,L2+880; yy=-965; B2.m('hek naast de stoep','ijzer',np.concatenate([rond([(hx0,yy,z),(hx1,yy,z)],9 if z<1100 else 14,8) for z in(420,960,1120)]+[rond([(x,yy,330),(x,yy,1120)],8,6) for x in np.linspace(hx0+60,hx1-40,8)]))
for x in np.linspace(hx0+60,hx1-40,8)[:-1]+52:
    for k in(1,-1): B2.m('hek naast de stoep','ijzer',veeg(np.array(vlk([(x+q[0],1040+q[1]) for q in krul(0,-60,90-k*30,150,24,-k)],yy)),PLAT(9,7),vn=(0,1,0)),veeg(np.array(vlk([(x+q[0],560+q[1]) for q in krul(0,0,90-k*34,230,34,-k)],yy)),PLAT(10,7),vn=(0,1,0))) if False else [B2.m('hek naast de stoep','ijzer',veeg(np.array(vlk([(x+q[0],zz+q[1]) for q in krul(0,0,90-k*32,LL_,rr_,-k)],yy)),PLAT(10,7),vn=(0,1,0))) for zz,LL_,rr_ in((985,130,20),(620,230,32),(440,150,24))]
for d in(.21,1.47,2.74,4.08): console(B0,L0-d*1000,8080,8990,500,st=False); B0('consoles - voet',WIT,profiel([(0,7930),(-60,7965),(-108,8020),(-108,8130),(0,8240)],L0-d*1000-56,L0-d*1000+56))
for x in(130,1600): console(B2,x,8080,9010,740,st=False); B2('consoles - voet',WIT,profiel([(0,7930),(-60,7965),(-108,8020),(-108,8130),(0,8240)],x-56,x+56))
pijp(B0,55,0,8750); B0('straatnaambord','bordblauw',box(L0-1650,L0-930,-68,-52,2860,2970)); B0('straatnaambord - letters','kozijnwit',pp(letters('Wassenaarstraat',L0-1290,2915,58,'DejaVu Sans'),-70,-67))
# ================================================================ 6. achtergevel en gemene muur [A, op ligging na]
AG=Vlak(A1,(UW,VR),PT[0]); LA=AG.L; ra=[(1150,1000),(3300,1000),(6400,1050),(8900,1050)]; o=[sbox(c-w_/2,6050,c+w_/2,7800) for c,w_ in ra]; v,w=[],[]
for c,w_ in ra: a,b=boog_(AG,c,7800,w_/2,170,False,'ruit',215,sl=False,diep=40); v.append(a); w.append(b); raam(AG,c-w_/2,c+w_/2,6050,7800,7050,True,nm='ramen'); dorpel(AG,c-w_/2-50,c+w_/2+50,5930,6055)
gevelsteen(AG,sbox(0,-300,LA,9430),G6,o,v,w)
GM=Vlak(A1,(UW,VM),(UW,VR)); LG=GM.L; gevelsteen(GM,Polygon([(0,-300),(LG,-300),(LG,9400),(LG-2350,12600),(2700,12600),(0,9750)]),G6,dik=280)
UB=[(-4.95,-2.85),(-5.03,-4.17),(-5.88,-6.57),(-7.35,-10.19),(-5.856,-10.75),(-6.46,-12.06),(-3.83,-13.02),(-1.118,-3.39),(-.1,-2.85)]; A1('lage uitbouw nr. 12','grijspleister',prisma([mm(p) for p in UB],-300,4150)); A1('lage uitbouw nr. 12 - dakbedekking','dakleer',prisma([mm(p) for p in Polygon(UB).buffer(-.12).exterior.coords[:-1]],4150,4185)); q=Polygon(UB); A1('lage uitbouw nr. 12 - daktrim','zink',*[Part.Face([Part.makePolygon([V(x*1000,y*1000,4150) for x,y in r]) for r in(q.exterior.coords,q.buffer(-.09).exterior.coords)]).extrude(V(0,0,80))]); A1('lage uitbouw nr. 12 - lichtkoepels','glaslicht',*[box(x*1000-450,x*1000+450,y*1000-450,y*1000+450,4180,4420) for x,y in((-3.6,-6.),(-4.3,-9.))])
# ================================================================ 4. dak [L, F]
NW_=np.array([.9663,-.2575]); EB=(8.054,1.181); GV,GR=7.79,-3.35; SV=1.06; OCT=Polygon(oct_(AP-.02))
eB=lambda v:(EB[0]+(v-EB[1])*.26649,v); UE_=8.1; hk=eB(1.354)
VOET=Polygon([(UW,GR),eB(GR),hk,(UE_,3.98),CT,(5.60,7.15),(5.60,GV),(UW,GV)]).buffer(0); vl_=lambda x,y,z,gx,gy:(gx,gy,z-gx*x-gy*y)
HV=[vl_(0,GV,9.12,0,-SV),vl_(0,GR,9.05,0,1.30),vl_(EB[0],EB[1],9.12,-1.04*NW_[0],-1.04*NW_[1]),vl_(UE_,0,9.12,-1.04,0),vl_(0,0,12.80,0,0)]; KV=[vl_(-2.,0,12.22,GS,0),vl_(-2.,0,12.22,-GS,0)]; KF=sbox(UW,3.5,.86,7.95); nmn=['voor','achter','oost','portaal','plat']
def delen(P,vl,ander,avl):
    r=[]
    for p in vl:
        g=P
        for q in vl:
            if q is not p: g=g.intersection(hv(p,q))
        b=ander
        for q in avl: b=b.intersection(hv(p,(q[0],q[1],q[2]-1e-4)))
        r.append(g.difference(b).difference(OCT).buffer(0))
    return r
RH=delen(VOET,HV,KF,KV); RK=delen(KF,KV,VOET,HV); zp=lambda p,x,y:p[0]*x+p[1]*y+p[2]; ALLE=[(n,p,r) for n,p,r in zip(nmn+['steekkap oost','steekkap west'],HV+KV,RH+RK)]
def lei(p,g,groep,d=8.):
    n=V(-p[0],-p[1],1); n.normalize(); u=V(0,0,1).cross(n); u.normalize(); w=n.cross(u); c=lambda x,y:V(x*1000,y*1000,zp(p,x,y)*1000)+n*d; q=[c(*a) for a in g.exterior.coords]; o=min(q,key=lambda a:a.z); T=lambda a:MW.multVec(a); o2=T(o); r=lambda a:T(o+a)-o2
    bekleed((o2,r(u),r(w),r(n)),Polygon([((a-o).dot(u),(a-o).dot(w)) for a in q]).buffer(0),LRIJ,groep)
for nm,p,r in ALLE:
    for g in getattr(r,'geoms',[r]):
        if g.geom_type!='Polygon' or g.area<.03: continue
        plat=nm=='plat'; dk=.16; w_=[Part.makePolygon([V(x*1000,y*1000,zp(p,x,y)*1000) for x,y in c.coords]) for c in[g.exterior]+list(g.interiors)]; D1('plat dak' if plat else 'dakbeschot en overstek','dakleer' if plat else WIT,Part.Face(w_).extrude(V(0,0,-dk*1000)))
        if not plat: D1('dakpapier onder de leien','leidonker',Part.Face(w_).extrude(V(0,0,9))); lei(p,g,G4)
# loden naden op hoekkepers, kilgoten en rond het platte dak
nd=[]
for i in range(len(ALLE)):
    for j in range(i):
        l=ALLE[i][2].boundary.intersection(ALLE[j][2].buffer(.004)); l=shapely.line_merge(l) if l.geom_type=='MultiLineString' else l
        for k in getattr(l,'geoms',[l]):
            if k.geom_type=='LineString' and k.length>.35: a,b=k.coords[0],k.coords[-1]; p=ALLE[i][1]; q=ALLE[j][1]; nd.append(([V(*mm((*e,max(zp(p,*e),zp(q,*e))+.012))) for e in(a,b)],k.length))
D1('loden naden','lood',*[Part.makeCylinder(34,(b-a).Length,a,b-a) for (a,b),_ in nd],*[Part.makeSphere(34,a) for (a,b),_ in nd])
za=lambda v:9.12+SV*(GV-v); vt=GV-3.68/SV
sch=lambda v0,v1,u,b,h:veelvlak([[(u-b,v0*1000,za(v0)*1000-90),(u+b,v0*1000,za(v0)*1000-90),(u+b,v0*1000,za(v0)*1000+h),(u-b,v0*1000,za(v0)*1000+h)],[(u-b,v1*1000,za(v1)*1000-90),(u+b,v1*1000,za(v1)*1000-90),(u+b,v1*1000,za(v1)*1000+h),(u-b,v1*1000,za(v1)*1000+h)][::-1]]+[[(u+s*b,v0*1000,za(v0)*1000+e),(u+t*b,v0*1000,za(v0)*1000+f),(u+t*b,v1*1000,za(v1)*1000+f),(u+s*b,v1*1000,za(v1)*1000+e)] for s,e,t,f in((-1,-90,1,-90),(1,-90,1,h),(1,h,-1,h),(-1,h,-1,-90))])
D1('loodstrook op de woningscheiding','lood',sch(GV-.75,vt,480,75,70)); D1('zinken rand op de woningscheiding','lood',box(430,530,-500,vt*1000,12800,12850))
# ---- boeiboorden en goten [F]
BO=[(-.07,8.86),(0,8.86),(0,8.965),(.022,8.98),(.022,9.055),(.05,9.085),(.07,9.10),(.07,9.155),(-.07,9.155)]; GO=[(-.06,9.157),(.055,9.157),(.055,9.168),(-.06,9.168)]
for pad_ in([(UW,GR),eB(GR),hk,(UE_,3.93)],[(5.60,GV),(.84,GV)]): D1('boeiboorden',WIT,omloop(BO,pad_)); D1('goten - zink','zink',omloop(GO,pad_))
D1('boeiboorden',WIT,box(5575,5630,7130,7860,8860,9160))
# ---- topgevel nr. 12 [F]: windveren, beschot met zaagtand, bolpiron
FK=Vlak(D1,(UM,7.97),(UW,7.97)); H_=lambda x,d:12260-GS*abs(x-GH)-d; BR=2840; ch=lambda a,b:Polygon([(GH-BR,H_(GH-BR,a)),(GH,H_(GH,a)),(GH+BR,H_(GH+BR,a)),(GH+BR,H_(GH+BR,b)),(GH,H_(GH,b)),(GH-BR,H_(GH-BR,b))])
FK('windveren',WIT,pp(ch(0,330),0,60),pp(ch(-30,45),-28,60),pp(ch(262,300),-14,0)); q=[]
b_=112; n_=int(1500/b_)
for i in range(-n_,n_+1):
    x=GH+i*b_; P=Polygon([(x-b_/2+3,1e5),(x-b_/2+3,10930),(x,10860),(x+b_/2-3,10930),(x+b_/2-3,1e5)]).intersection(Polygon([(GH-BR,H_(GH-BR,200)),(GH,H_(GH,200)),(GH+BR,H_(GH+BR,200)),(GH,0)]))
    if P.area>1500: q.append(P)
FK('beschot in de top',WIT,pp(uu(q),70,95)); FK('beschot in de top - regel',WIT,pp(sbox(GH-1250,11010,GH+1250,11080).intersection(Polygon([(GH-BR,H_(GH-BR,200)),(GH,H_(GH,200)),(GH+BR,H_(GH+BR,200))])),55,72))
D1.m('bolpiron',WIT,rev((-2000,7700,12150),[(95,0),(95,70),(70,90),(62,300),(90,330),(90,370),(58,395),(52,560),(80,590),(92,620),(60,640),(110,700),(132,780),(118,850),(70,905),(30,925),(0,935)],28))
D1('gordingen in de topgevel',WIT,*[box(-2000+s*x-55,-2000+s*x+55,6700,7900,12050-GS*x-215,12050-GS*x-60) for s in(-1,1) for x in(950,1900)],box(-2060,-1940,6700,7900,11800,11990))
# ---- dakramen [F, O]
def dakraam(p,u,v,b=.90,l=1.17,nm='dakramen'):
    n=V(-p[0],-p[1],1); n.normalize(); x=V(0,0,1).cross(n); x.normalize(); w=n.cross(x); c=V(u*1000,v*1000,zp(p,u,v)*1000); M=App.Matrix(x.x,w.x,n.x,c.x, x.y,w.y,n.y,c.y, x.z,w.z,n.z,c.z, 0,0,0,1); b,l=b*500,l*500; f=lambda *q:_tr(comp(list(q)),M); k=box(-b,b,-l,l,-60,105).cut(box(-b+58,b-58,-l+58,l-58,-80,200))
    D1(nm+' - kozijn','zinkdonker',f(k)); D1(nm+' - gootstuk','lood',f(box(-b-110,b+110,-l-170,l+110,8,24))); D1(nm+' - glas','glaslicht',f(box(-b+50,b-50,-l+50,l-50,70,80)))
for u in(3.86,1.63): dakraam(HV[0],u,6.95)
for u in(1.6,3.3,-1.9): dakraam(HV[1],u,-2.15,.78,1.0)
D1('lichtkoepel','glaslicht',box(-2900,-2000,1100,2000,12800,12990))
# ---- schoorstenen [F, L]
SK=Vak(G4,'Schoorstenen - '); mets=lambda A_,B_,z0,z1:[bekleed(assen(MW*vlak(a,b)[0]),sbox(0,z0,math.dist(a,b)*1000,z1),RB('bak'),G4) for a,b in((A_,(B_[0],A_[1])),((B_[0],A_[1]),B_),(B_,(A_[0],B_[1])),((A_[0],B_[1]),A_))]
for i,(a,b,c,d,zt,kr) in enumerate(((.03,.73,3.42,4.10,14.02,True),(-.02,.50,.15,.85,14.2,False),(-4.95,-4.40,3.65,4.50,13.97,False),(-4.95,-4.40,.10,1.45,13.8,False))):
    z0=9.8 if c>3 else 12.7; SK('kern','voeg',box(a*1000,b*1000,c*1000,d*1000,z0*1000,zt*1000-60)); mets((a,c),(b,d),z0*1000,zt*1000-190); e=.028; SK('kop','kerk1',box((a-e)*1000,(b+e)*1000,(c-e)*1000,(d+e)*1000,zt*1000-190,zt*1000-65)); SK('afdekking','cement',box((a-.01)*1000,(b+.01)*1000,(c-.01)*1000,(d+.01)*1000,zt*1000-65,zt*1000)); SK('kanalen','zwart',*[Part.makeCylinder(95,30,V((a+b)*500,(c+(d-c)*k)*1000,zt*1000-20)) for k in(.3,.7)])
    if kr: l=[(a,c),(b,c),(b,d),(a,d)]; lp=[((a+b)/2,c),(b,c),(b,d),(a,d),(a,c),((a+b)/2,c)]; SK('witte kraag',WIT,omloop([(-.02,12.93),(.10,12.93),(.10,13.02),(.0,13.20),(-.02,13.20)],lp))
    lp=[((a+b)/2,c),(b,c),(b,d),(a,d),(a,c),((a+b)/2,c)]; SK('loodslabben','lood',omloop([(-.01,12.72),(.02,12.72),(.02,12.98 if not kr else 12.92),(-.01,12.99 if not kr else 12.92)],lp))
SK('ontluchtingen','zinkdonker',*[Part.makeCylinder(70,620,V(x,y,12780)) for x,y in((1050,1900),(1050,2350))],*[Part.makeCone(120,60,70,V(x,y,13400)) for x,y in((1050,1900),(1050,2350))])
# ================================================================ 5. torenspits [F]
A0,Z0,AK,ZK,A2,Z2=2.48,12.73,1.746,13.50,.125,19.62
def oc3(a,z,b,y): return Part.makeLoft([Part.makePolygon([V(*mm((*p,h))) for p in oct_(r)+oct_(r)[:1]]) for r,h in((a,z),(b,y))],True,True)
P1('onderlaag','leidonker',oc3(A0,Z0,AK,ZK),oc3(AK,ZK,A2,Z2))
def schacht(k,a,z,b,y,rij):
    n=V(math.cos(math.radians(k)),math.sin(math.radians(k)),(a-b)/(y-z)); n.normalize(); u=V(0,0,1).cross(n); u.normalize(); w=n.cross(u); o=V(*mm((*AX(k,a),z)))+n*3; H=math.hypot(a-b,y-z)*1000; T=MW.multVec; o2=T(o); r=lambda q:T(o+q)-o2; bekleed((o2,r(u),r(w),r(n)),Polygon([(-a*t8*1000,0),(a*t8*1000,0),(b*t8*1000,H),(-b*t8*1000,H)]),rij,G5)
R3=[(i*105.,(i+1)*105.,'lei') for i in range(80)]
for k in range(0,360,45): schacht(k,A0,Z0,AK,ZK,R3); schacht(k,AK,ZK,A2,Z2,R3)
for i in range(8):
    a,b,c=[V(*mm((*oct_(r)[i],z))) for r,z in((A0+.01,Z0+.01),(AK+.015,ZK+.005),(A2+.015,Z2))]; P1('loden hoekkepers','lood',Part.makeCylinder(30,(b-a).Length,a,b-a),Part.makeCylinder(30,(c-b).Length,b,c-b),Part.makeSphere(31,b))
    d=V(*mm((*oct_(AK+.015)[(i+1)%8],ZK+.005))); P1('loden hoekkepers','lood',Part.makeCylinder(16,(d-b).Length,b,d-b)) if False else None
P1.m('loden peer en piron','lood',rev((CT[0]*1000,CT[1]*1000,0),[(150,19540),(128,19600),(104,19900),(92,20180),(88,20330),(104,20350),(104,20385),(88,20400),(120,20440),(178,20470),(188,20500),(172,20530),(110,20575),(72,20660),(58,21000),(44,21330),(40,21360),(62,21385),(66,21420),(44,21450),(26,21490),(20,21600),(0,21720)],32))
KLV=lambda w,h,z:uu([shapely.Point(-w*.42,z+h*.30).buffer(w*.52),shapely.Point(w*.42,z+h*.30).buffer(w*.52),shapely.Point(0,z+h*.62).buffer(w*.56),sbox(-w*.94,z,w*.94,z+h*.30)])
def kapel(F,s,rondb,lang,sg_):
    """dakkapelletje: voorbord met raampje en (klaver)boog, uitkragend kapje op schoren, zinken piron. s = schaal, lang = diepte naar achteren"""
    q=lambda x:x*s; b,ze,zt=q(335),q(890),q(1255); P=Polygon([(-b,0),(b,0),(b,ze),(0,zt),(-b,ze)]); R=sbox(-q(225),q(70),q(225),q(640)) if not rondb else sbox(-q(190),q(60),q(190),q(560)).union(shapely.Point(0,q(560)).buffer(q(190))); K=KLV(q(215),q(330),q(730)) if not rondb else Polygon()
    F('dakkapellen - voorborden',WIT,pp(P.difference(R).difference(K),0,q(70))); F('dakkapellen - raampjes','taupe',pp(R,q(48),q(66)),pp(ring(R,q(34)),q(30),q(50))); 
    if not rondb: F('dakkapellen - klaverblad','nacht',pp(K,q(56),q(66)))
    F('dakkapellen - dorpels',WIT,box(-b-q(40),b+q(40),-q(55),q(60),-q(45),q(12))); F('dakkapellen - wangen','lood',box(-b+q(8),b-q(8),q(68),lang,-q(300),ze),pp(Polygon([(-b,ze),(b,ze),(0,zt)]),q(68),lang))
    hb,uit=q(500),q(330); d=(zt-ze)/b; ht=lambda x:zt+q(70)-abs(x)*d; kap=Polygon([(-hb,ht(hb)),(0,ht(0)),(hb,ht(hb)),(hb,ht(hb)-q(52)),(0,ht(0)-q(56)),(-hb,ht(hb)-q(52))]); F('dakkapellen - kapjes','zink',pp(kap,-uit-q(20),lang)); F('dakkapellen - kapjes, onderkant',WIT,pp(tl(kap,0,-q(26)).difference(kap),-uit,q(60)))
    M_=Polygon([(-hb+q(20),ht(hb)-q(30)),(0,ht(0)-q(30)),(hb-q(20),ht(hb)-q(30)),(hb-q(20),ht(hb)-q(170)),(q(270),ht(q(270))-q(330)),(-q(270),ht(q(270))-q(330)),(-hb+q(20),ht(hb)-q(170))]); gat=(KLV(q(235),q(380),q(690)) if not rondb else shapely.Point(0,q(740)).buffer(q(255))).union(sbox(-q(222) if not rondb else -q(250),0,q(222) if not rondb else q(250),q(735))); F('dakkapellen - klaverboog' if not rondb else 'dakkapellen - rondboog',WIT,pp(M_.difference(gat),-uit,-uit+q(48)))
    for e in(-1,1):
        c=bez((0,q(330)),(-uit*.25,q(420)),(-uit*.95,q(560)),(-uit+q(10),q(800)),n=9); n_=np.gradient(c,axis=0); n_/=np.linalg.norm(n_,axis=1)[:,None]; n_=np.stack([-n_[:,1],n_[:,0]],1)*q(24); F('dakkapellen - schoren',WIT,profiel([tuple(a) for a in c+n_]+[tuple(a) for a in(c-n_)[::-1]],*sorted((e*(b-q(5)),e*(b-q(68)))))); F('dakkapellen - zijlijsten',WIT,box(*sorted((e*(b-q(5)),e*(b-q(68)))),-uit,0,ze-q(100),ze-q(20)))
    F.m('dakkapellen - pironnen','zinkdonker',rev((0,-uit+q(50),ht(0)),[(q(34),-q(40)),(q(38),q(30)),(q(20),q(60)),(q(18),q(150)),(q(46),q(175)),(q(56),q(205)),(q(30),q(240)),(q(15),q(290)),(q(12),q(420)),(q(26),q(440)),(q(20),q(470)),(0,q(560))],14))
plk=lambda k,r,z:frame((math.cos(math.radians(k)),math.sin(math.radians(k)),0),V(*mm((*AX(k,r),z))))
for k in(0,90,180,270): kapel(Vlak(P1,M=plk(k,1.79,13.47)),1.,False,900.,k)
for k in(45,135,225,315): kapel(Vlak(P1,M=plk(k,1.20,15.74)),.66,True,560.,k)
kapel(Vlak(D1,M=frame((1,0,0),V(7300,2430,9730))),1.05,False,1300.,0)
# ================================================================ sluitstenen met koppen en sierankers (1x getekend)
def kopvorm(i):
    p=[('b',(0,-34,0),(62,46,84)),('k',(0,-74,22),(0,-92,-12),9,14),('k',(-34,-66,30),(-6,-78,26),9,8),('k',(34,-66,30),(6,-78,26),9,8),('b',(-30,-62,-14),(20,16,18)),('b',(30,-62,-14),(20,16,18)),('k',(-20,-72,-36),(20,-72,-36),6,6),('b',(0,-60,-58),(26,20,22)),('b',(-24,-74,9),(11,8,7)),('b',(24,-74,9),(11,8,7))]
    if i==0: p+=[('k',(-30*math.cos(t),-62,-52-14*math.sin(t)),(-22*math.cos(t),-60,-118-20*math.sin(t)),13,7) for t in np.linspace(0,math.pi,6)]+[('k',(-20,-80,-28),(-46,-62,-46),8,5),('k',(20,-80,-28),(46,-62,-46),8,5)]        # baard en snor
    if i==1: p+=[('k',(x,-46-12*math.cos(x/40),74-abs(x)*.35),(x*1.35,-34,20-abs(x)*.9),15,12) for x in(-58,-38,-16,16,38,58)]            # krullend haar
    if i==2: p+=[('b',(66*math.cos(t),-28,66*math.sin(t)*1.15),(24,22,24)) for t in np.linspace(0,2*math.pi,13)[:-1]]+[('b',(-14,-84,-30),(17,14,13)),('b',(14,-84,-30),(17,14,13))]       # leeuw met manen
    return klei(p,5.,12.)
KS=van(pp(Polygon([(-70,-128),(70,-128),(98,132),(-98,132)]),-30,40)); KS2=van(pp(Polygon([(-108,132),(108,132),(114,165),(-114,165)]),-46,40))
for i,n in enumerate(('gebaarde man','vrouw','leeuw')): 
    if KOPPEN[i]: reeksm('Sluitstenen - '+n,[KS,KS2,kopvorm(i)],KOPPEN[i],G2,'beeldsteen')
q=[rond([(0,-22,-470),(0,-22,480)],15,8),rond([(0,-22,470),(0,-22,560)],10,6),lat((0,0),(15,8),(24,30),(8,60),(0,84),n=10,o=(0,-22,545)),van(box(-16,16,-34,10,-470,-440))]
for z,h_,L_,r_,al in((300,62,420,52,20),(240,-62,330,42,20),(-40,58,300,38,10),(-90,-58,260,34,10)):
    for k in(1,-1): c=krul(0,0,h_,L_,r_,(-1 if h_>0 else 1),al); q.append(veeg(np.array(vlk([(k*a,z+b) for a,b in c],-24)),PLAT(17,11),vn=(0,1,0)))
for z in(270,-65): q.append(van(box(-30,30,-42,-6,z-20,z+20)))
reeksm('Sierankers',q,ANKERS,G2,'ijzer')
for S in(T1,S1,W1,A1,D1,SK,P1): S.klaar()
# ================================================================ 9. straat [L, O]: gebakken stoep langs de gevels, rijweg, rood fietspad
g=np.arange(-46,46.01,.5); X,Y=np.meshgrid(g,g); HM_=ndimage.gaussian_filter(ndimage.median_filter(lok.vol(np.where(shapely.contains_xy(Polygon(PT+[(UW,VR)]).buffer(1.),X,Y),np.nan,lok.HT(X,Y)))-lok.N,9),2.); GZ=lambda x,y:ndimage.map_coordinates(HM_,[(np.asarray(y)+46)*2,(np.asarray(x)+46)*2],order=1,mode='nearest')
c_,s_=math.cos(RO),math.sin(RO); st=.25; xs=np.arange(-40,40.01,st); u,v=np.meshgrid(xs,xs); X,Y=u*c_-v*s_,u*s_+v*c_; dH=shapely.distance(Polygon(PT+[(UW,VR)]),shapely.points(u,v)); w=np.clip(dH/1.5,0,1); Z=GZ(X,Y)*w; e=np.clip((40-np.maximum(abs(u),abs(v)))/5,0,1); Z=Z*e-.6*(1-e)
def lijn_(d): return [(9.9-.2665*(13-1.3)*0+(v_-1.3)*.2665+d,v_) for v_ in(-42.,-20.,0.,5.)]+[(11.15+d*1.02+(1-math.cos(t))*3.4,5.+3.4*1.9*math.sin(t)) for t in np.linspace(.12,1.15,14)]+[(17.2+d*1.1,16.),(23.+d*1.1,26.),(31.+d*1.1,42.)]      # stoeprand, d m naar de rijweg
VL_=sbox(-40,-40,40,40); LI=[Polygon([(-60,-42)]+lijn_(d)+[(-60,42)]).buffer(0) for d in(0,.22,1.8)]; ZON=[LI[0],LI[1].difference(LI[0]),LI[2].difference(LI[1]),VL_.difference(LI[2])]; gc=np.arange(-40,40,1.); cx,cy=[a.ravel() for a in np.meshgrid(gc,gc)]; CEL=shapely.box(cx,cy,cx+1,cy+1); uZ=lambda p:ndimage.map_coordinates(Z,[(p[:,1]+40)/st,(p[:,0]+40)/st],order=1,mode='nearest')
def zone(P,dz,kl,nm):
    P=P.intersection(VL_); shapely.prepare(P); t=[]
    for g in shapely.get_parts(shapely.intersection(CEL[shapely.intersects(P,CEL)],P)):
        if g.geom_type!='Polygon' or g.area<1e-4: continue
        for d in shapely.constrained_delaunay_triangles(g).geoms: t.append(list(shapely.geometry.polygon.orient(d).exterior.coords)[:3])
    t=np.array(t).reshape(-1,2)[:,:2] if len(np.array(t).shape)==3 and np.array(t).shape[2]==2 else np.array(t)[...,:2].reshape(-1,2); z_=uZ(t)*1000+dz; mesh(nm,np.stack([(t[:,0]*c_-t[:,1]*s_)*1000,(t[:,0]*s_+t[:,1]*c_)*1000,z_],-1).reshape(-1,3,3),G9,kl)
zone(ZON[0],-8,'klinker','Straat - stoep'); zone(ZON[1],-10,'hardsteen','Straat - trottoirband'); zone(ZON[2],-75,'fietspad','Straat - fietspad'); zone(ZON[3],-85,'asfalt','Straat - rijweg')
q=np.array([(*p,0) for p in LS(lijn_(.22)).segmentize(1.).coords])[:,:2]; z_=uZ(q); a=np.stack([(q[:,0]*c_-q[:,1]*s_)*1000,(q[:,0]*s_+q[:,1]*c_)*1000,z_*1000-10],-1); b=a-[0,0,120]; mesh('Straat - trottoirband (zijkant)',np.concatenate([np.stack([b[:-1],b[1:],a[1:]],1),np.stack([b[:-1],a[1:],a[:-1]],1)]),G9,'hardsteen')
# ================================================================ bekleding wegschrijven
for (g,kl),l in sorted(BUF.items()): t=np.concatenate([x for x in l if len(x)] or [np.zeros((0,3,3))]); mesh('%s - %s'%(g.split(' ',1)[1],{'k':'baksteen ','l':'leien '}[kl[0]]+str(int(kl[-1])+1)),t,g,kl)
print('driehoeken',sum(len(t) for t in MES.values())); opslaan()
