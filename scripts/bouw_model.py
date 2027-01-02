"""Hoekpand Stationsstraat 12-12a / Wassenaarstraat 2, Bergen op Zoom (1884, C.P. van Genk, eigen woonhuis; rijksmonument 517145) - FreeCAD-model van de buitenkant.
Draaien: scripts/bouw.sh. Document in mm, x = oost, y = noord, z = 0 = straat (NAP +6,16 m). Getekend in gevelassen: u langs de Stationsstraat naar het oosten, v naar het noorden, z omhoog (m).
Twee toestanden in een bestand: 'B Nu' (begin 2027) en 'C Rond 1910' (twee woonhuizen zonder winkelpuien, met houten balkon); wat gelijk is staat er een keer in. Het script tekent zichzelf daarvoor twee keer (--toen) en vergelijkt.
Herkomst van de maten: [F] vier foto's samen teruggerekend (enkele cm), details naar eigen foto's van januari 2027, [L] laserhoogte, [B] BAG-omtrek, [O] luchtfoto, [A] aangenomen."""
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NAAM='Stationsstraat_12'
for f_ in('gereedschap','bekleding','vrij','koppen','hulp'): exec(compile(open(ROOT+'/scripts/%s.py'%f_).read(),f_+'.py','exec'))
sys.path.insert(0,ROOT+'/scripts/lokaal'); import lok, subprocess, tempfile
TOEN='--toen' in sys.argv; KLAD=sys.argv[sys.argv.index('--toen')+1] if TOEN else tempfile.mktemp(suffix='.pkl')
if not TOEN: KIND=subprocess.Popen([sys.executable,os.path.abspath(__file__),'--toen',KLAD],stdout=subprocess.DEVNULL)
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
        if TOEN:                                 # al het houtwerk in een tint: op de zwart-witfoto's middelgrijs, duidelijk donkerder dan de witte banden
            hout=('consoles','boeiboord','windveren','beschot','dakkapellen','kozijn','kalf','bolpiron','middenstijl','overstek'); K_=lambda n,k:'houtoker' if k==WIT and any(h in n for h in hout) else 'houtoud' if k=='taupe' else k
            for d in(s.d,s.t):
                for n,k in list(d): d.setdefault((n,K_(n,k)),[]).extend(d.pop((n,k))) if K_(n,k)!=k else None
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
KOPPEN={}; ANKERS=[]; ANKERT={1:[],-1:[]}; SK_=50
def kop(F,x,z,i): KOPPEN.setdefault(i,[]).append(F.plek(x,-14,z))
def weef(cx,cz,u,dubbel,n=14):
    """gevlochten banden: dubbel = banden van een gele en een rode strek met een zwart blokje in elk gat, enkel = gele en rode strekken om en om"""
    p=3 if dubbel else 2; q=[]
    for i in range(-n,n):
        for j in range(-n,n):
            a,b=p*i,p*j; o=(i+j)%2==0
            if dubbel: q+=[('g',a-1,b+1,4,1),('r',a-1,b,4,1)] if o else [('g',a,b-1,1,4),('r',a+1,b-1,1,4)]
            else: q.append(('r',a-1,b,3,1) if o else ('g',a,b-1,1,3))
            q.append(('z' if dubbel else 'd',a+p-1,b+p-1,1,1))
    return [(k,sbox(cx+x*u,cz+z*u,cx+(x+w)*u,cz+(z+h)*u)) for k,x,z,w,h in q]
def steentjes(R,soort,cx,cz,fase=0):
    """losse stenen (kleur, vlak) voor een mozaiekveld, naar de foto's"""
    x0,z0,x1,z1=R.bounds; q=[]
    if soort=='ruit':                       # koppen in halfsteensverband: gele ruiten op rood, zwart hart
        b,h=56.,56.
        for j in range(-1,int((z1-z0)/h)+2):
            for i in range(int((x0-cx)/b)-2,int((x1-cx)/b)+3):
                if (i+j)%2: continue
                e,f=(i-j)%8,(i+j)%8; q.append(('g' if e==0 or f==0 else 'z' if (e,f) in((4,4),(2,4),(4,2)) and fase else 'z' if e==4 and f==4 and (i+j)%16==0 else 'r',sbox(cx+(i-1)*b,z0+j*h,cx+(i+1)*b,z0+(j+1)*h)))
    elif soort[:5]=='ring:':                # ringen rond een hart, kleur per ring
        b=56.; j0=2 if z1-z0<400 else 3; kl=soort[5:]
        for j in range(-1,int((z1-z0)/b)+2):
            for i in range(int((x0-cx)/b)-2,int((x1-cx)/b)+3):
                if (i+j-j0)%2==0: q.append((kl[min((abs(i)+abs(j-j0))//2,len(kl)-1)],sbox(cx+(i-1)*b,z0+j*b,cx+(i+1)*b,z0+(j+1)*b)))
    elif soort=='lagen':                    # strekken in halfsteensverband
        for j in range(0,int((z1-z0)/56)+1):
            for i in range(-6,7): q.append(('grgz'[(i+2*(j%2)+(j//2))%4],sbox(cx+(i-.5+.5*(j%2))*168,z0+j*56,cx+(i+.5+.5*(j%2))*168,z0+(j+1)*56)))
    elif soort=='deur':                     # staande stenen om en om met een liggende steen eronder
        u=61.
        for i in range(-5,5):
            a=cx+(4*i-.5)*u; q+=[('g',sbox(a,z0,a+u,z0+5*u)),('zr'[i%2],sbox(a+u,z0,a+4*u,z0+u))]+[('rz'[i%2] if k==2 else 'g',sbox(a+k*u,z0+u,a+(k+1)*u,z0+5*u)) for k in(1,2,3)]
    else:
        h,u,d=soort; q=weef(0,0,u,d); q=[(k,tl(shapely.affinity.rotate(P,h,origin=(0,0)),cx,cz)) for k,P in q]
    return q
def mozaiek(F,R,soort,cx,cz,d,fase=0,bleek=False):
    """gekleurd metselwerk in vlak R op diepte d"""
    R_.seed(int(cx*7+cz*13+d))
    F('mozaiek - voeg','mosvoeg',pp(R,d,d+60)); k={}
    for c,P in steentjes(R,soort,cx,cz,fase):
        P=P.buffer(-4.5,join_style=2)
        if not P.intersects(R): continue
        P=P.intersection(R)
        if P.area>250: k.setdefault({'g':'moszand%d' if bleek else 'mosgeel%d','r':'mosrood%d','z':'moszwart%d','d':'mosrood%d'}[c]%(R_.random()<.4),[]).append(P)
    for c,l in sorted(k.items()): F.m('mozaiek - '+{'mosgeel':'gele','moszand':'zandgele','mosrood':'rode','moszwar':'zwarte'}[c[:7]]+' steen %d'%(int(c[-1])+1),c,pm(l,d-7,d+2))
def boogvorm(a,h,vol):
    """binnenlijn van een boog, van rechts naar links; vol = halve ellips, anders cirkelsegment"""
    if vol: return np.array([(a*math.cos(t),h*math.sin(t)) for t in np.linspace(0,math.pi,97)])
    R=(a*a+h*h)/(2*h); t=math.asin(a/R); return np.array([(R*math.sin(q),h-R+R*math.cos(q)) for q in np.linspace(t,-t,49)])
def boog_(F,xm,z0,a,h,vol,soort,t=235.,sl=True,diep=70.,fase=0,kopi=None):
    """boogveld met mozaiek, rollaag van oranjerode strekken met afgeschuinde onderkant en sluitsteen met kop; geeft (veld + schuine kant, veld + rollaag)"""
    R_.seed(int(xm*7+z0*13+a))
    p=boogvorm(a,h,vol); T=tl(Polygon(list(p)),xm,z0).buffer(0); d=np.gradient(p,axis=0); n=np.stack([d[:,1],-d[:,0]],1); n/=np.linalg.norm(n,axis=1)[:,None]; n=n if n[len(n)//2][1]>0 else -n
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; m=max(7,int(s[-1]/66)); m+=1-m%2; q=[]; g=4.; f=48. if sl else 0.; B=[[],[],[]]; k=[[],[],[]]; w3=lambda P,y:(P[0]+xm,y,P[1]+z0)
    for i in range(m):
        e=[s[-1]*i/m+g,s[-1]*(i+1)/m-g]; P=[np.array([np.interp(x,s,p[:,c]) for c in(0,1)]) for x in e]; N=[np.array([np.interp(x,s,n[:,c]) for c in(0,1)]) for x in e]; v=R_.randrange(3)
        for r0,r1 in(((f,t*.55),(t*.55+8,t)) if i%2 else ((f,t),)): k[v].append(tl(Polygon([P[0]+N[0]*r0,P[1]+N[1]*r0,P[1]+N[1]*r1,P[0]+N[0]*r1]),xm,z0))
        if f:
            l=[[w3(P[c]+N[c]*r_,y) for c in(0,1)] for r_,y in((f,-15),(0,33),(0,diep+4),(f,diep+4))]
            for c in range(3): (a0,a1),(b0_,b1_)=l[c],l[c+1]; B[v]+=[(a0,a1,b1_),(a0,b1_,b0_)]
            for c in(0,1): B[v]+=[(l[0][c],l[1][c],l[2][c]),(l[0][c],l[2][c],l[3][c])]
    rg=lambda r0,r1:tl(Polygon([tuple(x) for x in p+n*r0]+[tuple(x) for x in(p+n*r1)[::-1]]),xm,z0).buffer(0); G=rg(0,t)
    for i in range(3): F.m('rollagen %d'%(i+1),'borst%d'%i,pm(k[i],-15,4)); (F.m('rollagen %d'%(i+1),'borst%d'%i,np.array(B[i])) if B[i] else None)
    F('rollagen - voeg','mosvoeg',pp(rg(f,t),-5,60)); (F('rollagen - voeg','mosvoeg',pp(rg(4,f+2),44,130)) if f else None); mozaiek(F,T,soort,xm,z0+(h*.42 if vol else 92),diep,fase)
    if sl: kop(F,xm,z0+h+t*.5,kopi)
    return T.union(rg(0,f)).buffer(.5) if f else T,T.union(G).buffer(3).buffer(-3)
def kant(F,xl,xr,z0,z1,zij=(1,1)):
    """afgeschuinde baksteenkanten langs een opening; de muur moet daar SK_ breder open zijn"""
    R_.seed(int(xl*7+z0*13+z1))
    for s_,x,ja in((-1,xl,zij[0]),(1,xr,zij[1])):
        if not ja: continue
        F('muur (voegkleur)','voeg',prisma([(x+s_*SK_,0),(x,SK_),(x,250),(x+s_*SK_,250)],z0,z1)); q=[[],[],[]]
        for i in range(int((z0+1200)//60),int((z1+1200)//60)+1):
            a,b=max(z0,-1200+i*60+4.5),min(z1,-1140+i*60-4.5)
            if b-a<12: continue
            c,d=(x+s_*(SK_+3),-9),(x-s_*2,SK_-7); w=[(c[0],c[1],a),(d[0],d[1],a),(d[0],d[1],b),(c[0],c[1],b)]; w=w if s_<0 else w[::-1]; q[R_.randrange(3)]+=[(w[0],w[1],w[2]),(w[0],w[2],w[3])]
        for i in range(3): (F.m('schuine kanten %d'%(i+1),'kerk%d'%i,np.array(q[i])) if q[i] else None)
def bandkant(F,xl,xr,z0,z1,d=34.,nm='banden'):
    for s_,x in((-1,xl),(1,xr)): F(nm,WIT,prisma([(x+s_*SK_,-d),(x,SK_-d),(x,110),(x+s_*SK_,110)],z0,z1))
br=lambda R,e=SK_:sbox(R.bounds[0]-e,R.bounds[1],R.bounds[2]+e,R.bounds[3])
def glaslood(F,R,y):
    """glas in lood van de twee bovenlichten in de topgevel: drie bogen met een olijfgroene rand"""
    x0,z0,x1,z1=R.bounds; X=lambda a:x0+(x1-x0)*a; Z=lambda b:z0+(z1-z0)*b; L=lambda *q:LS([(X(a),Z(b)) for a,b in q]); bg=lambda a,b,z,h:L(*[((a+b)/2+(b-a)/2*math.cos(t),z+h*math.sin(t)) for t in np.linspace(0,math.pi,17)])
    l=[bg(.36,.64,.90,.07),L((.36,.05),(.36,.90)),L((.64,.05),(.64,.90)),bg(.20,.52,.62,.28).intersection(sbox(x0,z0,X(.36),z1)),bg(.48,.80,.62,.28).intersection(sbox(X(.64),z0,x1,z1)),L((.20,.05),(.20,.62)),L((.80,.05),(.80,.62)),L((0,.36),(1,.36)),L((0,.62),(.17,.62)),L((.83,.62),(1,.62)),L((.36,.66),(.64,.66)),L((.20,.52),(.36,.52)),L((.64,.52),(.80,.52)),L((0,.05),(1,.05)),L((.20,.20),(.36,.20)),L((.64,.20),(.80,.20)),bg(.10,.20,.56,.16),bg(.80,.90,.56,.16),L((.10,.05),(.10,.56)),L((.90,.05),(.90,.56))]
    F('glas in lood - loden','ijzer',pp(uu([q.buffer(4.5) for q in l]),y-5,y+2)); m=uu([sbox(X(.36),z0,X(.64),Z(.90)),Polygon(l[0].coords),sbox(X(.20),z0,X(.80),Z(.62)),sbox(x0,z0,x1,Z(.60)),Polygon(list(bg(.20,.52,.62,.28).coords)),Polygon(list(bg(.48,.80,.62,.28).coords))]).intersection(R); F('glas in lood - mat glas','glasmat',pp(m,y,y+6)); F('glas in lood - olijfgroen glas','glasolijf',pp(R.difference(m),y,y+6))
def raam(F,x0,x1,z0,z1,zk=None,stijl=False,scherm=0.,d=75,kz=62,nm='ramen',kl='taupe',mat='',lood=False):
    """crème kozijn, taupe ramen, glas en eventueel een half neergelaten wit rolgordijn"""
    K=sbox(x0,z0,x1,z1); F(nm+' - kozijn',WIT,pp(ring(K,kz),d,d+100)); vk=[(z0,z1)] if zk is None else [(z0,zk-45),(zk+45,z1)]; xs=[(x0,x1)] if not stijl else [(x0,(x0+x1)/2+18),((x0+x1)/2-18,x1)]
    if zk is not None: F(nm+' - kalf',WIT,box(x0+kz-5,x1-kz+5,d-18,d+95,zk-50,zk+50))
    for a,b in vk:
        bov=zk is not None and b==z1; gk='glasmat' if mat=='alles' or (mat=='boven' and bov) else 'glas'; xs_=[(x0,x1)] if lood and bov else xs
        for i,(c,e) in enumerate(xs_):
            R=sbox(c+(kz if i==0 else 0),a+(kz if a==z0 else 0),e-(kz if i==len(xs_)-1 else 0),b-(kz if b==z1 else 0)); F(nm+' - ramen',kl,pp(ring(R,52),d+22,d+70)); G=R.buffer(-52,join_style=2); F(nm+' - glaslat',kl,pp(ring(G.buffer(9,join_style=2),9),d+14,d+24)); (glaslood(F,G,d+42) if lood and bov else F(nm+' - glas'+(' (mat)' if gk=='glasmat' else ''),gk,pp(G,d+44,d+50)))
            if scherm: g=G.bounds; zt=max(g[1],z1-(z1-z0)*scherm); (F(nm+' - rolgordijnen','rolgordijn',box(g[0]-4,g[2]+4,d+38,d+44,zt,g[3]+4),box(g[0]-4,g[2]+4,d+34,d+44,zt-20,zt)) if zt<g[3]-10 else None)
def dorpel(F,x0,x1,z0,z1,uit=78): F('raamdorpels','dorpelsteen',profiel([(-uit,z0+25),(-uit,z1-62),(110,z1),(110,z0),(-uit+20,z0)],x0,x1))
def oren(F,xm,a,z=4170.,h=165.,t=235.,zij=(-1,1)):
    """witte aanzetstenen: schuin langs het einde van de rollaag, buitenkant recht"""
    R=(a*a+h*h)/(2*h); c,e=a/R,(R-h)/R; F('banden - aanzetstenen naast de bogen',WIT,*[pp(Polygon([(xm+s*a,z-20),(xm+s*a,z),(xm+s*(a+t*c),z+t*e),(xm+s*(a+t*c+14),z+t*e+22),(xm+s*(a+t*c+72),z+t*e+22),(xm+s*(a+t*c+72),z-20)]),-34,60) for s in zij])
def gevelsteen(F,P,g,open_=(),veld=(),weg=(),dik=300):
    """muur: massief met openingen; veld = verdiepte boogvelden, weg = waar geen baksteen komt"""
    F('muur (voegkleur)','voeg',pp(P.difference(uu(list(open_)+list(veld))) if open_ or veld else P,0,dik)); F.steen(P.difference(uu(list(open_)+list(veld)+list(weg))) if open_ or veld or weg else P,g)
def console(F,x,z0,z1,d,kl=WIT,b=88,st=True):
    """geschoorde houten console: muurstijl, ligger en licht gebogen schoor"""
    q=bez((-20,z0+90),(-d*.30,z0+(z1-z0)*.42),(-d+60,z1-60),n=9); n=np.gradient(q,axis=0); n/=np.linalg.norm(n,axis=1)[:,None]; n=np.stack([-n[:,1],n[:,0]],1)*46; F('consoles',kl,profiel([tuple(a) for a in q+n]+[tuple(a) for a in(q-n)[::-1]],x-b/2,x+b/2))
    if st: F('consoles',kl,box(x-b/2,x+b/2,-72,0,z0,z1),box(x-b/2,x+b/2,-d,0,z1-85,z1)); F('consoles - voet',kl,profiel([(0,z0-70),(-50,z0-45),(-92,z0-8),(-92,z0+14),(0,z0+14)],x-b/2-12,x+b/2+12))
exec(compile(open(ROOT+'/scripts/toen.py').read(),'toen.py','exec'))
# ================================================================ 1. toren [F]
TV=[Vlak(T1,PT[i],PT[i+1]) for i in(SE,OO,NO,NN)]; tm=TV[0].L/2; Lt=TV[0].L
def nis(F,x,z0=9230): F('muur (voegkleur)','voeg',pp(sbox(x-430,z0,x+430,11285),60,300)); F.steen(sbox(x-430,z0,x+430,11285),G1,60.); F('dorpels onder de blinde bogen',WIT,profiel([(-70,11300),(-70,11360),(-20,11440),(100,11440),(100,11280),(-50,11280)],x-470,x+470))
for i,F in enumerate(TV):
    blind=i==3; o=[sbox(tm-500,1450 if TOEN else 620,tm+500,3250 if TOEN else 3060),sbox(tm-500,3240,tm+500,4010),sbox(tm-490,5490,tm+490,7830),sbox(tm-430,9700,tm+430,11285)]; b0=boog_(F,tm,4170,520,165,False,'lagen' if i==1 else (0,61,True),kopi=('sater','hoofddoek','diadeem','dame')[i]); b1=boog_(F,tm,8010,500,530,True,(45 if i in(1,3) else 0,61,True),kopi=('leeuwin','spotter','grijsaard','grimas')[i]); b2=boog_(F,tm,11456,450,370,True,('ring:zgrgrr','ring:zzgrgg','ring:zggrzg','ring:gzgzgz')[i],kopi=('kater','hond','kat','kalekop')[i])
    p1=sbox(tm-500,4945,tm+500,5285); p2=sbox(tm-440,9240,tm+440,9505); mozaiek(F,p1,(0 if i in(1,3) else 45,61,True),tm-30,5080,35); (None if blind else mozaiek(F,p2,(45,50,True),tm,9370,35))
    gevelsteen(F,sbox(0,-300,Lt,13080),G1,[br(q) for q in o[:3]]+([sbox(tm-430,9230,tm+430,11285)] if blind else [br(o[3])]),[b0[0],b1[0],b2[0],p1]+([] if blind else [p2])+([kelder(F,tm,260,.73)] if TOEN and i else []),[b0[1],b1[1],b2[1]]); oren(F,tm,520); [kant(F,tm-a,tm+a,z0,z1) for a,z0,z1 in((500,1450 if TOEN else 530,3060),(500,3240,4010),(490,5490,7830),(430,9700,11285))[:3 if blind else 4]]; [bandkant(F,tm-490,tm+490,z0,z1) for z0,z1 in((5280,5496),(6900,7100))]; (None if blind else bandkant(F,tm-430,tm+430,9500,9710))
    if TOEN: woonraam(F,tm-500,tm+500,False)
    else: bandkant(F,tm-500,tm+500,1140,1330,52,'waterslag'); bandkant(F,tm-500,tm+500,1330,1450,16,'waterslag')
    # begane grond: winkelraam tot vlak boven de plint, grijs paneel, bovenlicht
    if not TOEN: raam(F,tm-500,tm+500,620,2775,nm='winkelramen',kz=58); NU(F,'winkelramen - dorpel','hardsteen',box(tm-505,tm+505,-15,120,560,622)); NU(F,'grijze panelen','paneelgrijs',box(tm-500,tm+500,-22,120,2775,3062)); raam(F,tm-500,tm+500,3240,4012,nm='bovenlichten',scherm=1.) if not TOEN else None
    raam(F,tm-490,tm+490,5490,7835,6995,nm='ramen verdieping',mat='' if TOEN else 'boven',scherm=.62 if TOEN else 0.); dorpel(F,tm-505,tm+505,5280,5492); nis(F,tm) if blind else (raam(F,tm-430,tm+430,9700,11290,nm='ramen torenkamer',scherm=.94 if TOEN else 0.),dorpel(F,tm-450,tm+450,9500,9705))
    for x in(tm-700,tm+700): console(F,x,11430,12560,440); ANKERT[1 if x<tm else -1].append(F.plek(x+(26 if x>tm else -26),-10,8300))
# de vier vlakken die pas boven het dak vrijkomen
for k in(135,180,225,270):
    i=int(k/45); F=Vlak(T1,O8[i-1],O8[i]); bz_=boog_(F,tm,11456,450,370,True,'ring:zgrgrr',kopi='kaal') if k==270 else None; (gevelsteen(F,sbox(0,8900,Lt,13080),G1,[sbox(tm-430,9230,tm+430,11285)],[bz_[0]],[bz_[1]]),nis(F,tm)) if bz_ else gevelsteen(F,sbox(0,8900,Lt,13080),G1); [console(F,x,11430,12560,440) for x in(tm-700,tm+700)]
rondom=[AX(180,AP)]+[O8[(4+i)%8] for i in range(8)]+[AX(180,AP)]; T1('kroonlijst onder de torenkamer',WIT,omloop([(-.05,8.893),(.02,8.893),(.03,8.94),(.055,8.98),(.085,9.03),(.095,9.05),(.095,9.12),(0,9.225),(-.05,9.225)],rondom))
def tband(nm,z0,z1,d,g): 
    q=[]
    for i in range(8):
        a,b=O8[i-1],O8[i]; e=d*t8*1000; F=Vlak(T1,a,b); x=[-e]+([tm-g-SK_+10,tm+g+SK_-10] if g and i in(7,0,1,2) else [])+[Lt+e]
        for c,f in zip(x[::2],x[1::2]): F(nm,WIT,box(c,f,-d*1000,60,z0,z1))
tband('banden',9500,9710,.034,440); tband('banden',11280,11456,.034,0); tband('banden - fries',12350,12500,.03,0)
RAND=lambda z:[(0,z-.006),(.022,z-.006),(.033,z+.045),(.053,z+.075),(.088,z+.123),(.101,z+.145),(.101,z+.207),(0,z+.207)]
T1('kroonlijst onder de torenkamer - verweerde rand','verweerd',omloop(RAND(8.913),rondom))
# ---- overstek van de spits
T1('dakrand - boeiboord',WIT,omloop([(.38,12.50),(.465,12.50),(.465,12.585),(.48,12.60),(.48,12.655),(.505,12.68),(.505,12.735),(.38,12.735)],rondom)); T1('dakrand - beschot','soffit',omloop([(-.1,13.16),(.43,12.60),(.43,12.70),(-.1,13.26)],rondom))
for i in range(8): F=Vlak(T1,O8[i-1],O8[i]); F('dakrand - spanten','soffit',*[profiel([(20,13040),(-440,12555),(-440,12640),(20,13120)],x-32,x+32) for x in(tm-420,tm,tm+420)])
T1('donkere ruimte achter de ramen','nacht',prisma([mm(p) for p in oct_(1.72)],150,12700))
# ================================================================ banden rondom [F]
gB=[(f,tm-500-SK_,tm+500+SK_) for f in(SE,OO,NO,NN)]; PLAT_=lambda z0,z1,d=.034:[(-.1,z0),(d,z0),(d,z1),(-.1,z1)]; sN=sg(HG,XG); sB=S_[-1] if TOEN else sN      # sB = einde van de banden op de begane grond
vlkken=((W1,0.,S_[SE]),(T1,S_[SE],S_[ST]),(S1,S_[ST],None))
R1,R2,N1,N2,DW=860,2860,5470,7675,535; M1,M2,DC,DB_=6530,8250,4850,540      # M1, M2, DC: begane grond van nr. 12 rond 1910 (ramen en deur)
if TOEN: gB=[(HG,DC-DB_,DC+DB_)]; gP=[(DB,-200,1900),(HG,DC-DB_-60,DC+DB_+60)]+[(f,tm-260,tm+260) for f in(OO,NO,NN)]+[(HG,c-420,c+420) for c in(R1,R2,M1,M2)]; gR=[(f,tm-500-SK_,tm+500+SK_) for f in(SE,OO,NO,NN)]+[(HG,c-DW-SK_,c+DW+SK_) for c in(R1,R2,M1,M2)]+[(HG,DC-DB_,DC+DB_)]
else: gB+=[(HG,450,3630)]; gP=[(DB,-200,1900),(HG,450,3630)]; gR=()
#                                                                             # hartlijnen van de vensters langs de Stationsstraat, halve breedte
eerste=[(f,tm-490-SK_,tm+490+SK_) for f in(SE,OO,NO,NN)]+[(DB,330-SK_,1550+SK_)]+[(HG,c-DW+10-SK_,c+DW-10+SK_) for c in(R1,R2,N1,N2)]
for S,a,b in vlkken:
    e=min(b or 99,sB); gordel(S,'plint','plintlicht' if TOEN else 'hardsteen' if S is W1 else 'plintzwart',[(-.05,-.3),(.045,-.3),(.045,.50),(.03,.53),(-.05,.53)],gP,s0=a,s1=e)
    gordel(S,'waterslag',WIT,[(-.06,1.14),(0,1.14),(.05,1.155),(.062,1.18),(.062,1.27),(.03,1.33),(.022,1.42),(0,1.46),(-.06,1.46)],gB+[(DB,30,1650)],s0=a,s1=e)
    gordel(S,'banden',WIT,PLAT_(3.06,3.24),gR,s0=a,s1=e); gordel(S,'banden',WIT,PLAT_(4.01,4.172),s0=a,s1=e)
    gordel(S,'kroonlijst onder de verdieping - verweerde rand','verweerd',RAND(4.645),s0=a,s1=e); gordel(S,'kroonlijst onder de verdieping',WIT,[(-.05,4.645),(.02,4.645),(.03,4.69),(.05,4.72),(.085,4.77),(.098,4.79),(.098,4.86),(0,4.95),(-.05,4.95)],s0=a,s1=e)
    gordel(S,'banden',WIT,PLAT_(5.28,5.496),eerste,s0=a,s1=b); gordel(S,'banden',WIT,PLAT_(6.90,7.10),eerste,s0=a,s1=b); gordel(S,'banden',WIT,PLAT_(7.83,8.012,.04),s0=a,s1=b)
gordel(W1,'fries onder de goot',WIT,PLAT_(8.79,8.93,.028),s0=S_[DB],s1=S_[SE]); gordel(S1,'fries onder de goot',WIT,PLAT_(8.79,8.93,.028),s0=S_[ST],s1=sN)
# ================================================================ 2. gevel Stationsstraat [F]
F8,F8b,F9=Vlak(S1,PT[ST],PT[ST+1]),Vlak(S1,PT[RE],PT[RE+1]),Vlak(S1,PT[TR],PT[TR+1]); FH=Vlak(S1,PT[HG],PT[HG+1]); LH=FH.L
for F in(F8,F8b,F9): gevelsteen(F,sbox(0,-300,F.L,9800),G2,dik=250)
xg=lambda u:(UM-u)*1000; GH,GT,GS=xg(-2.),12000.,1.05; onder=lambda x:GT-GS*abs(x-GH)
o=[sbox(450,-20,3630,3060)]+[sbox(c-DW,3240,c+DW,4010) for c in(R1,R2)]+[sbox(c-DW+10,5490,c+DW-10,7830) for c in(R1,R2,N1,N2)]+[sbox(GH-550,9230,GH+550,10350),sbox(4430,60,9150,4060)]
if TOEN: o[0]=sbox(DC-DB_,300,DC+DB_,4010); o[1:3]=[sbox(c-DW,3240,c+DW,4010) for c in(R1,R2)]; o[8]=sbox(0,-900,1,-800); o+=[q for c in(R1,R2,M1,M2) for q in(sbox(c-DW,1450,c+DW,3060),sbox(c-DW,3050,c+DW,3250))]+[sbox(c-DW,3240,c+DW,4010) for c in(M1,M2)]
v,w=[],[]
for c in(R1,R2): a,b=boog_(FH,c,4170,540,165,False,(0,61,True),kopi='duivel' if c==R1 else 'faun'); v.append(a); w.append(b); oren(FH,c,540)
if TOEN:
    for c in(DC,M1,M2): a,b=boog_(FH,c,4170,540,165,False,(0,61,True),kopi='kaal'); v.append(a); w.append(b); oren(FH,c,540)
    for c in(N1,N2): p=sbox(c-520,4945,c+520,5285); mozaiek(FH,p,(45,52,c==N2),c,5110,35,bleek=True); v.append(p)
    v+=[kelder(FH,c,420,.78) for c in(R1,R2,M1,M2)]
for i,c in enumerate((R1,R2,N1,N2)): a,b=boog_(FH,c,8010,520,530,True,'ruit',fase=c==R1,kopi=('kraag','hoofdband','lokken','lacher')[i]) if c!=R2 else boog_(FH,c,8010,520,530,True,'ring:gzgrrgrrg',kopi='lokken'); v.append(a); w.append(b)
a,b=boog_(FH,GH,10520,600,190,False,(0,61,True),200,kopi='hoofdband'); oren(FH,GH,600,10520,190,200); v.append(a); w.append(b)
for c in(R1,R2): p=sbox(c-520,4945,c+520,5285); mozaiek(FH,p,(45,52,c==R2),c,5110,35,bleek=True); v.append(p)
PH=Polygon([(0,-300),(LH,-300),(LH,onder(LH)-30),(GH,GT-30),(GH-(GT-9750)/GS,9720),(0,9720)]); gevelsteen(FH,PH,G2,[br(q) if k in range(1,8) or k>8 else q for k,q in enumerate(o)],v,w if TOEN else w+[sbox(XG+50,-300,LH+1,5130)])
for c in(R1,R2): kant(FH,c-DW,c+DW,3240,4010)
kant(FH,GH-550,GH+550,9230,10350)
for c in(R1,R2,N1,N2): kant(FH,c-DW+10,c+DW-10,5490,7830); [bandkant(FH,c-DW+10,c+DW-10,z0,z1) for z0,z1 in((5280,5496),(6900,7100))]; raam(FH,c-DW+10,c+DW-10,5490,7835,6995,True,nm='ramen verdieping',lood=c in(N1,N2) and not TOEN,mat='' if TOEN else 'boven'); ([gordijn(FH,c-DW+120,c+DW-120,z0,z1,104) for z0,z1 in((5555,6945),(7045,7770))] if TOEN else None); dorpel(FH,c-DW-5,c+DW+5,5280,5492)
if TOEN: [(kant(FH,c-DW,c+DW,3240,4010) if c>R2 else None,kant(FH,c-DW,c+DW,1450,3060),woonraam(FH,c-DW,c+DW,True)) for c in(R1,R2,M1,M2)]; voorhuis1910(FH)
else: [raam(FH,c-DW,c+DW,3240,4012,nm='bovenlichten',mat='alles') for c in(R1,R2)]
for x in() if TOEN else (R1-DW-255,R1+DW+255,R2-DW-255,R2+DW+255): FH('klossen boven de pui',WIT,profiel([(0,4000),(-58,4006),(-62,4040),(-86,4070),(-92,4100),(-118,4125),(-118,4170),(0,4185)],x-62,x+62))
raam(FH,GH-550,GH+550,9230,10352,None,True,nm='zolderraam'); FH('zolderraam - roeden','ijzer',*[box(a,b,112,118,z-4,z+4) for z in range(9440,10300,170) for a,b in((GH-490,GH-50),(GH+50,GH+490))],*[box(x-4,x+4,112,118,9290,10290) for x in(GH-385,GH-270,GH-155,GH+155,GH+270,GH+385)]); FH('zolderraam - middenstijl',WIT,box(GH-45,GH+45,45,170,9230,10350)); dorpel(FH,GH-600,GH+600,9080,9235,65)
for z0,z1,q in((8830,8995,((4080,GH-600),(GH+600,LH))),(10345,10520,((GH-1370,GH-SK_-550),(GH-SK_-560,GH+SK_+560),(GH+SK_+550,GH+1370)))):
    for a,b in q: FH('banden topgevel',WIT,pp(sbox(a,z0,b,z1).intersection(PH),-34,60))
if not TOEN:
    # ---- winkelpui 12a (vernieuwd): grijze luifel, glasdeur en winkelraam
    FH('pui 12a - luifel','paneelgrijs',box(400,4090,-260,130,2775,3045)); FH('pui 12a - luifelrand','zinkdonker',box(390,4100,-272,100,3045,3062))
    def ruit_(nm,kl,a,b,z0,z1,d=95,s=62): R=sbox(a,z0,b,z1); FH(nm+' - puien',kl,pp(ring(R,s),d,d+70)); FH(nm+' - glas','glas',pp(R.buffer(-s,join_style=2),d+30,d+38))
    ruit_('pui 12a','paneelgrijs',450,1520,-10,2090); ruit_('pui 12a','paneelgrijs',450,1520,2040,2780); ruit_('pui 12a','paneelgrijs',1470,3630,420,2090); ruit_('pui 12a','paneelgrijs',1470,3630,2040,2780); FH('pui 12a - borstwering','paneelgrijs',box(1470,3630,90,165,-20,430)); FH('pui 12a - deurgreep','staal',buis((1370,60,900),(1370,60,1500),14),*[buis((1370,60,z),(1370,100,z),8) for z in(930,1470)]); FH('pui 12a - drempel','hardsteen',box(450,3630,-40,300,-60,14))
    # ---- winkelpui 12 (zonder reclame): zwart natuursteen met zwarte puien, zoals in 2027
    FH('pui 12 - zwarte natuursteen','zwartsteen',pp(sbox(XG+60,-300,LH,5110).difference(sbox(4430,60,9150,4060)),-46,0)); FH('pui 12 - voegen','ijzer',*[box(XG+60,LH,-47,-44,z-2,z+2) for z in(4430,4770)],*[box(x-2,x+2,-47,-44,4060,5110) for x in(5600,6800,8000)])
    xs=[4430,5900,7180,9150]
    for a,b in zip(xs,xs[1:]): dr=a==5900; ruit_('pui 12','puizwart',a,b,60 if dr else 420,2150,60,55); ruit_('pui 12','puizwart',a,b,2110,4060,60,55); (None if dr else FH('pui 12 - borstwering','puizwart',box(a,b,60,130,60,430)))
    FH('pui 12 - deurgreep','staal',buis((6050,25,950),(6050,25,1500),14),*[buis((6050,25,z),(6050,70,z),8) for z in(980,1470)]); FH('pui 12 - drempel','hardsteen',box(4430,9150,-46,300,-300,62))
S1('donkere ruimte achter de ramen','nacht',prisma([mm(p) for p in[(UW+.35,VR+.4),(6.0,VR+.4),(6.75,1.1),(6.75,3.2),(4.6,5.2),(4.6,6.28),(UW+.35,6.28)]],80,9000)); D1('donkere ruimte achter het zolderraam','nacht',box(-2900,-1100,5300,6500,9000,10900))
# ---- gevelstenen, brievenbus, straatnaam
x5=lambda u:(PT[RE][0]-u)*1000; 
def cartouche(F,g_,zc):
    """witte steen met rolwerk; geeft de omrekening van fotopixels (1,17 mm) naar de gevel"""
    U=1.17; XY=lambda *q:[(m_+(x-1350)*U,zc-(y-1106)*U) for x,y in q]; pg=lambda *q:Polygon(XY(*q)).buffer(0); rd=lambda x,y,r:shapely.Point(*XY((x,y))[0]).buffer(r*U)
    F(g_,'beeldsteen',pp(pg((1052,938),(1648,938),(1648,1284),(1052,1284)),-26,40)); F(g_+' - druiplijst','beeldsteen',profiel([(40,zc+200),(-62,zc+200),(-84,zc+214),(-84,zc+228),(40,zc+248)],m_-395,m_+395))
    K=uu([pg((1168,985),(1532,985),(1532,1218),(1168,1218)),rd(1106,1100,56),rd(1594,1100,56),pg((1106,1044),(1170,1000),(1170,1200),(1106,1156)),pg((1594,1044),(1530,1000),(1530,1200),(1594,1156)),pg((1165,990),(1220,975),(1290,945),(1410,945),(1480,975),(1535,990)),pg((1155,1210),(1545,1210),(1500,1262),(1200,1262)),pg((1128,1240),(1160,1195),(1195,1215),(1165,1262)),pg((1572,1240),(1540,1195),(1505,1215),(1535,1262))]).buffer(9).buffer(-9); F(g_+' - lijstwerk','beeldsteen',pp(K,-42,-20),pp(ring(K,11),-54,-36))
    for x,y,s_ in((1145,965,1),(1555,965,-1)): F.m(g_+' - krullen','beeldsteen',veeg(np.array(vlk([(x_,z_) for x_,z_ in krul(*XY((x+s_*55,y+18))[0],90+s_*40,175,15,s_)],-46)),PLAT(13,26),vn=(0,1,0)))
    for x0_,x1_,y,rr_ in((1288,1412,956,21),(1208,1492,1250,23)):
        (c0,zk_),(c1,_)=XY((x0_,y),(x1_,y)); F.m(g_+' - krullen','beeldsteen',rond([(c0,-50,zk_),(c1,-50,zk_)],rr_*U,20)); [F.m(g_+' - krullen','beeldsteen',rev((c,-50-rr_*.2,zk_),[(0,-rr_*1.25),(rr_*.8,-rr_*.95),(rr_*1.25,0),(rr_*.8,rr_*.95),(0,rr_*1.25)],16)) for c in(c0,c1)]
    F.m(g_+' - bollen','tekengrijs',np.concatenate([rev((*[XY((x,1102))[0][0],-44,XY((x,1102))[0][1]],),[(0,-20),(13,-15),(19,0),(13,15),(0,20)],14) for x in(1100,1600)])); return XY,pg,rd
m_=x5(4.96); F=F8b; g_='gevelsteen ANNO 1884'; cartouche(F,g_,7430); el=lambda a_,b_:Polygon([(m_+a_*math.cos(t),7430+b_*math.sin(t)) for t in np.linspace(0,2*math.pi,49)[:-1]])
T_=rev((0,0,0),[(0,33),(60,31.5),(110,28),(150,22),(185,12),(205,0),(0,0)],48); F.m(g_+' - schild','beeldsteen',np.stack([m_+T_[...,0],-40-T_[...,2],7430+.6*T_[...,1]],-1)); F(g_+' - schildrand','beeldsteen',pp(el(215,130).difference(el(203,120)),-54,-38))
F(g_+' - letters','zwart',pp(letters('ANNO',m_,7473,58),-74,-60),pp(letters('1884',m_,7390,62),-74,-60))
g_='gevelsteen tekengerei'; XY,pg,rd=cartouche(F,g_,3622); F(g_+' - lijstwerk','beeldsteen',pp(ring(pg((1172,992),(1528,992),(1528,1212),(1172,1212)),7),-50,-36))
F(g_+' - papier','tekenbruin',pp(pg((1190,1105),(1495,1120),(1462,1206),(1425,1188),(1380,1192),(1330,1165),(1190,1135)),-50,-38)); hb_=rd(1355,1068,74).difference(rd(1355,1068,46)).intersection(pg((1250,960),(1450,960),(1450,1085),(1250,1085))); F(g_+' - gereedschap','tekengrijs',pp(hb_,-58,-38),pp(pg((1173,1036),(1355,1100),(1278,1156)).difference(pg((1226,1088),(1290,1102),(1290,1108),(1226,1096))).difference(rd(1293,1104,9)),-64,-40),pp(pg((1412,994),(1445,1002),(1505,1050),(1526,1078),(1520,1090),(1470,1058)),-74,-38),pp(pg((1468,1040),(1484,1050),(1330,1212),(1308,1212),(1300,1198)),-56,-38))
p3=lambda x,y,d:(*[XY((x,y))[0][0],-d,XY((x,y))[0][1]],); F.m(g_+' - gereedschap','tekengrijs',np.concatenate([veeg(A(p3(1412,1132,66),p3(1320,1165,66),p3(1226,1192,60)),ROND(8,8),schaal=[1.25,1,.35]),veeg(A(p3(1412,1132,66),p3(1365,1118,66),p3(1322,1108,64)),ROND(8,8),schaal=[1.25,1,.9]),rev((p3(1412,1132,66)),[(0,-17),(14,-11),(17,0),(14,11),(0,17)],14)])); F.m(g_+' - tekenrol','tekenbruin',np.concatenate([rond([p3(1228,1032,70),p3(1490,1112,70)],26,16),rond([p3(1222,1030,70),p3(1232,1033,70)],19,14)]))
m_=x5(4.935); NU(F8b,'brievenbussteen',WIT,pp(Polygon([(m_-205,1475),(m_+205,1475),(m_+205,1680),(m_+225,1680),(m_+225,1715),(m_,1790),(m_-225,1715),(m_-225,1680),(m_-205,1680)]),-52,30)); NU(F8b,'brievenbussteen - klep','brons',box(m_-140,m_+140,-60,-48,1555,1635)); NU(F8b,'brievenbussteen - gleuf','zwart',box(m_-115,m_+115,-63,-58,1600,1614))
m_=x5(5.0); NU(F8b,'brievenbus 12a','puizwart',box(m_-150,m_+150,-130,-9,735,1060),box(m_-158,m_+158,-142,-9,1060,1078)); NU(F8b,'brievenbus 12a - gleuf','staal',box(m_-115,m_+115,-133,-129,1000,1012)); NU(FH,'huisnummer 12a','kozijnwit',box(170,320,-16,-6,1690,1790)); NU(FH,'huisnummer 12a - cijfers','zwart',pp(letters('12a',245,1740,52,'DejaVu Sans'),-18,-15))
for F,x in((F8b,F8b.L/2-40),(FH,2010),(FH,4495),(FH,6572),(FH,8740)): ANKERS.append(F.plek(x,-10,8300))
def pijp(F,x,z0,z1,nm='regenpijp'): F(nm,'zink',Part.makeCylinder(42,z1-z0,V(x,-85,z0))); F(nm+' - beugels','zinkdonker',*[Part.makeCylinder(50,34,V(x,-85,z)) for z in np.arange(z0+500,z1,1900)],*[box(x-14,x+14,-60,0,z+4,z+30) for z in np.arange(z0+500,z1,1900)])
pijp(FH,XG-30,0,8700); FH('regenpijp','zink',buis((XG-30,-85,8690),(XG-30,-640,8960),42))
for x in(105,): console(F8b,x,8080,9010,700,st=False)
console(F8b,F8b.L-190,8080,9010,700,st=False)
for u in(4.29,2.63,2.35,.70): console(FH,xg(u),8080,9010,730,st=False)
for F,l in((F8b,(105,F8b.L-190)),(FH,[xg(u) for u in(4.29,2.63,2.35,.70,.25,-.24,-3.98,-4.50)])): F('consoles - voet',WIT,*[profiel([(0,7930),(-60,7965),(-108,8020),(-108,8130),(0,8240)],x-56,x+56) for x in l])
# ================================================================ 3. gevel Wassenaarstraat [F]
B0,B1_,B2=Vlak(W1,PT[0],PT[1]),Vlak(W1,PT[1],PT[2]),Vlak(W1,PT[2],PT[3]); L0,L2=B0.L,B2.L; rx=L0-2210; rr=Polygon([(rx+140*math.cos(t),2290+140*math.sin(t)) for t in np.linspace(0,2*math.pi,33)])
gevelsteen(B0,sbox(0,-300,L0,9520),G3,[rr],weg=[rr.buffer(70)]); gevelsteen(B1_,sbox(0,-300,B1_.L,9600),G3,dik=250); B0('rond raampje','kerk2',pp(rr.buffer(70).difference(rr),-14,60)); B0('rond raampje - rooster','ijzer',pp(uu([sbox(rx-8+i*70,2150,rx+8+i*70,2430) for i in(-1,0,1)]+[sbox(rx-150,2290-8+i*70,rx+150,2290+8+i*70) for i in(-1,0,1)]).intersection(rr),60,72)); B0('rond raampje - glas','glasdonker',pp(rr,90,96))
NU(B0,'grijze band','paneelgrijs',box(0,L0-60,-52,0,2775,3055)); x0,x1=38,1645; hm=(x0+x1)/2; o=[sbox(x0,790,x1,3060),sbox(x0,3240,x1,4010),sbox(330,5490,1550,7830)]; a0=boog_(B2,hm,4170,770,185,False,'deur',kopi='muts'); a1=boog_(B2,940,8010,590,530,True,'ring:gzgrrgrrg',kopi='boer'); p=sbox(330,4945,1550,5285); mozaiek(B2,p,(45,61,True),940,5110,35)
gevelsteen(B2,sbox(0,-300,L2,9700),G3,[o[0],o[1],br(o[2])],[a0[0],a1[0],p],[a0[1],a1[1]]); kant(B2,330,1550,5490,7830); [bandkant(B2,330,1550,z0,z1) for z0,z1 in((5280,5496),(6900,7100))]; raam(B2,330,1550,5490,7835,6995,True,nm='raam verdieping',mat='alles'); dorpel(B2,315,1565,5280,5492)
B2('bovenlicht - kozijn',WIT,pp(ring(sbox(x0,3240,x1,4012),55),70,170)); R=sbox(x0+55,3295,x1-55,3957)
for i in range(3): q=sbox(x0+55+i*(x1-x0-110)/3,3295,x0+55+(i+1)*(x1-x0-110)/3,3957); B2('bovenlicht - ramen','taupe',pp(ring(q,34),92,140)); B2('bovenlicht - glas (mat)','glasmat',pp(q.buffer(-34),112,118))
NU(B2,'luifel boven de deur','paneelgrijs',box(-60,L2-20,-330,200,2775,3045)); NU(B2,'luifel boven de deur - rand','zinkdonker',box(-70,L2-12,-342,100,3045,3062))
# ---- dubbele deur met kussenpanelen en smeedijzeren gehengen
B2('deur - kozijn',WIT,box(x0,x0+72,70,190,800,2775),box(x1-72,x1,70,190,800,2775)); y=130
for s in(-1,1):
    a,b=(hm-752+0,hm-3) if s<0 else (hm+3,hm+752); a=max(a,x0+70); b=min(b,x1-70); B2('deur','deurgrijs',box(a,b,y,y+55,812,2772)); w_=b-a; X=lambda t:a+t if s<0 else b-t      # t = afstand vanaf de scharnierkant
    def paneel(t0,t1,z0,z1,e=26,f=70):
        c0,c1=sorted((X(t0),X(t1))); q=sbox(c0,z0,c1,z1); B2('deur - paneellijsten','deurgrijs',pp(ring(q,22),y-20,y+4)); o_=[[(c0+k,yy,z0+k),(c1-k,yy,z0+k),(c1-k,yy,z1-k),(c0+k,yy,z1-k)] for k,yy in((e,y),(f,y-18))]; B2('deur - kussens','deurgrijs',veelvlak([o_[0][::-1],o_[1]]+[[o_[0][i_],o_[0][(i_+1)%4],o_[1][(i_+1)%4],o_[1][i_]] for i_ in range(4)]))
    paneel(w_*.19,w_*.84,1910,2650,28,90); [paneel(w_*p_,w_*q_,1000,1430,26,58) for p_,q_ in((.19,.49),(.54,.84))]; [B2('deur - paneellijsten','deurgrijs',box(*sorted((X(w_*p_),X(w_*q_))),y-14,y+2,z_,z_+26)) for p_,q_ in((.19,.37),(.66,.84)) for z_ in(1590,1632,1674)]
    st_=lambda l,d=13:LS(l).buffer(d); cr=lambda *q,d=12:LS(krul(*q)).buffer(d); lel=lambda t,z,d_:uu([st_([(t,z),(t+70*d_,z)],11),shapely.Point(t+78*d_,z).buffer(17),shapely.Point(t+52*d_,z+17).buffer(11),shapely.Point(t+52*d_,z-17).buffer(11)])
    I=[uu([sbox(0,812,44,1330),sbox(0,812,w_*.80,866),cr(40,862,50,330,42,-1,30,d=14),cr(w_*.78,838,20,170,42,1,d=13),cr(w_*.52,858,60,90,20,-1,d=8),cr(36,1120,80,150,22,-1,d=9),cr(30,1310,80,120,20,-1,d=10)]),
       uu([sbox(0,1420,38,1830),lel(30,1480,1),lel(30,1625,1),lel(30,1770,1),cr(22,1420,-80,90,18,1,d=9),cr(22,1830,80,90,18,-1,d=9)]),
       uu([sbox(0,2090,36,2772),sbox(0,2728,w_*.72,2772),cr(20,2100,-80,120,20,1,d=10),cr(w_*.70,2748,-10,110,22,-1,d=10),cr(30,2735,-45,110,24,1,d=9)]),
       uu([sbox(w_-92,1560,w_-22,1800),shapely.Point(w_-57,1822).buffer(30),shapely.Point(w_-57,1866).buffer(16),shapely.Point(w_-57,1538).buffer(30),shapely.Point(w_-57,1494).buffer(16),lel(w_-88,1680,-.7)])]
    for P in I: P=P.intersection(sbox(0,812,w_-4,2772)); P=shapely.affinity.affine_transform(P,[1 if s<0 else -1,0,0,1,a if s<0 else b,0]).buffer(0).simplify(.6); B2('deur - beslag','zwart',pp(P,y-27,y+2))
    k_=X(w_*.515); B2('deur - kloppers','ijzer',pp(Polygon([(k_+(64 if i%2==0 else 44)*math.cos(i*math.pi/8),1645+(64 if i%2==0 else 44)*math.sin(i*math.pi/8)) for i in range(16)]),y-10,y+2)); B2.m('deur - kloppers','ijzer',zetm(rev((0,0,0),[(0,0),(32,2),(30,18),(18,30),(24,48),(12,58),(0,60)],16),naar((k_,y-8,1650),(0,-1,0)))); B2.m('deur - kloppers','ijzer',veeg(np.array([(k_+46*math.sin(t),y-44,1612+46*math.cos(t)) for t in np.linspace(0,2*math.pi,25)[:-1]]),ROND(7,8),vn=(0,1,0),dicht=True))
    if s<0: B2('deur - brievenbus','ijzer',box(*sorted((X(w_*.19),X(w_*.72))),y-16,y+2,1765,1835))
    else: B2.m('deur - kloppers','ijzer',zetm(rev((0,0,0),[(0,0),(14,2),(12,26),(26,36),(28,50),(16,62),(0,64)],16),naar((X(w_-57),y-26,1620),(0,-1,0))))
B2('deur - naald','deurgrijs',box(hm-24,hm+24,y-26,y,812,2772))
if not TOEN:
    # ---- lage aanbouw aan de Wassenaarstraat (eigen pand): baksteen, vijf winkelramen, steil pannendak met vier zinken dakkapellen, dakterras
    wl=lambda x,y:(x*math.cos(RO)+y*math.sin(RO),y*math.cos(RO)-x*math.sin(RO)); ZU=[wl(*q) for q in((-3.10,-13.15),(3.10,-15.10),(6.40,-2.62),(.30,-2.80),(-.90,-3.35))]; ZA=Vlak(W1,ZU[1],ZU[2]); LZ=ZA.L-12; gz=G3
    zr=[sbox(LZ-380-i*2490-1990,640,LZ-380-i*2490,2540) for i in range(5)]; gevelsteen(ZA,sbox(0,-300,LZ,2790),G3,zr,dik=250)
    W1('aanbouw - massa','grijspleister',prisma([mm(p) for p in Polygon(ZU).buffer(-.25,join_style=2).exterior.coords[:-1]],-300,3000)); tr_=Polygon(ZU).buffer(-.02,join_style=2).intersection(Polygon([(ZU[1][0]-.0,ZU[1][1]),ZU[2],ZU[3],ZU[4],ZU[0]]))
    nx_=np.array([ZU[2][1]-ZU[1][1],ZU[1][0]-ZU[2][0]])/math.dist(ZU[1],ZU[2]); bi=lambda p,d:(p[0]-nx_[0]*d,p[1]-nx_[1]*d); W1('aanbouw - plat dak','dakleer',prisma([mm(p) for p in(ZU[0],bi(ZU[1],.62),bi(ZU[2],.62),ZU[3],ZU[4])],3000,5760))
    for q in zr:
        x0,z0,x1,z1=q.bounds; raam(ZA,x0,x1,z0,z1,stijl=True,nm='aanbouw - ramen',kl=WIT,d=55); ZA('aanbouw - dorpels','hardsteen',profiel([(-45,z0-70),(-45,z0-12),(90,z0+4),(90,z0-70)],x0-30,x1+30)); ZA.steen(sbox(x0-60,z1,x1+60,z1+200),gz,9.) if False else None
    ZA('aanbouw - boeiboord','paneelgrijs',box(0,LZ,-150,60,2790,3010)); ZA('aanbouw - goot','zinkdonker',box(0,LZ,-170,40,3010,3050))
    hl=math.atan2(2720,660); O_z=ZA.M.multVec(V(0,-60,3040)); ux=ZA.M.multVec(V(1,0,0))-ZA.M.multVec(V(0,0,0)); ny=ZA.M.multVec(V(0,1,0))-ZA.M.multVec(V(0,0,0)); rt=lambda v:V(*[float(t) for t in nm4(MW)[:3,:3]@np.array(tuple(v))]); up=ny*math.cos(hl)+V(0,0,math.sin(hl)); nn=ny*-math.sin(hl)+V(0,0,math.cos(hl)); LH=math.hypot(2720,660)
    kx=[LZ-1400-i*2640 for i in range(4)]; KZ=[sbox(x-610,800/math.sin(hl),x+610,1930/math.sin(hl)) for x in kx]; golf((rt(O_z),rt(ux),rt(up),rt(nn)),sbox(0,0,LZ,LH).difference(uu(KZ)),gz)
    ZA('aanbouw - dakbeschot','voeg',profiel([(-60,3030),(600,5760),(640,5760),(640,3030)],0,LZ)); ZA('aanbouw - nok','pan1',box(0,LZ,560,760,5745,5830)); ZA('aanbouw - windveer','zinkdonker',profiel([(-90,3040),(575,5800),(640,5800),(640,3040)],-25,0))
    for x in kx:                                  # dakkapel: zinken kast met licht hellend dakje en een draairaam
        ZA('aanbouw - dakkapellen','zink',pp(ring(sbox(x-610,3800,x+610,4960),105),60,640),box(x-650,x+650,20,640,4960,5000),box(x-620,x+620,-20,300,3770,3800)); raam(ZA,x-505,x+505,3905,4855,nm='aanbouw - dakramen',kl=WIT,d=95,kz=45); ZA('aanbouw - dakramen - achter','nacht',box(x-500,x+500,260,275,3905,4855))
    rl=[(x,3300) for x in np.arange(LZ-4600,LZ-100,125)]; ZA.m('aanbouw - hek dakterras','ijzer',np.concatenate([rond([(LZ-4600,3300,z),(LZ-100,3300,z)],14,8) for z in(5860,6760)]+[rond([(x,y,5760),(x,y,6760)],8,6) for x,y in rl]+[rond([(LZ-4600,3300,z),(LZ-4600,5200,z)],14,8) for z in(5860,6760)]+[rond([(LZ-4600,y,5760),(LZ-4600,y,6760)],8,6) for y in np.arange(3300,5200,125)]))
else: tuinmuur()
# ---- hardstenen stoep met smeedijzeren hek
TRE=[(.81,.16),(.65,.46),(.49,.74),(.33,1.02),(.17,1.30)]
for i,(z,d) in enumerate(TRE): B2('stoep - treden','hardsteen',box(-10,L2-15,-d*1000,140 if i==0 else -TRE[i-1][1]*1000+40,-200,z*1000-52)); B2('stoep - treden','hardsteen',box(-22,L2-6,-d*1000-28,140 if i==0 else -TRE[i-1][1]*1000+40,z*1000-52,z*1000))
B2('stoep - wangen','hardsteen',profiel([(0,-200),(0,900),(-180,900),(-1330,240),(-1330,-200)],-175,-10),box(L2+10,L2+900,-1030,-900,-200,330)); hy=lambda y,z:z+ (900 if y>-180 else 900-(-180-y)*.574)
leun=lambda x:[(x,-30,1700),(x,-190,1700),(x,-1240,1100),(x,-1330,1075),(x,-1395,1020),(x,-1392,955),(x,-1340,940),(x,-1315,975)]
for x in(-92,L2+20):
    q=np.array(leun(x)); t=np.linspace(0,len(q)-1,60); q=np.stack([np.interp(t,np.arange(len(q)),q[:,k]) for k in range(3)],1); q=np.concatenate([q[:3],ndimage.uniform_filter1d(q,5,axis=0)[3:]]); B2.m('stoep - hek','ijzer',veeg(q,PLAT(16,38),vn=(1,0,0)))
    for y in np.arange(-240,-1300,-118):
        zt=1700-(-190-y)*.571 if y<-190 else 1700; zb=(900-(-180-y)*.574 if x<0 else max([z*1000 for z,d in TRE if -y<d*1000+28]+[0])); B2.m('stoep - hek','ijzer',rond([(x,y,zb),(x,y,zt)],8,6)); ks=[(zt-165,62,-1),(zb+150,-62,1)]
        for zz,h_,k in ks: B2.m('stoep - hek','ijzer',veeg(np.array([(x,y+q[0],zz+q[1]) for q in krul(0,0,h_,190,27,k)]),PLAT(10,7),vn=(1,0,0)))
    B2.m('stoep - hek','ijzer',np.concatenate([rond([(x,-1300,130 if x>0 else 250),(x,-1300,1130)],16),rev((x,-1300,1130),[(20,0),(30,12),(16,24),(34,48),(38,66),(26,90),(8,108),(0,130)],14)]))
hx0,hx1=L2+20,L2+880; yy=-965; B2.m('hek naast de stoep','ijzer',np.concatenate([rond([(hx0,yy,z),(hx1,yy,z)],9 if z<1100 else 14,8) for z in(420,960,1120)]+[rond([(x,yy,330),(x,yy,1120)],8,6) for x in np.linspace(hx0+60,hx1-40,8)]))
for x in np.linspace(hx0+60,hx1-40,8)[:-1]+52:
    for k in(1,-1): B2.m('hek naast de stoep','ijzer',veeg(np.array(vlk([(x+q[0],1040+q[1]) for q in krul(0,-60,90-k*30,150,24,-k)],yy)),PLAT(9,7),vn=(0,1,0)),veeg(np.array(vlk([(x+q[0],560+q[1]) for q in krul(0,0,90-k*34,230,34,-k)],yy)),PLAT(10,7),vn=(0,1,0))) if False else [B2.m('hek naast de stoep','ijzer',veeg(np.array(vlk([(x+q[0],zz+q[1]) for q in krul(0,0,90-k*32,LL_,rr_,-k)],yy)),PLAT(10,7),vn=(0,1,0))) for zz,LL_,rr_ in((985,130,20),(620,230,32),(440,150,24))]
for d in(.21,1.47,2.74,4.08): console(B0,L0-d*1000,8080,8990,500,st=False); B0('consoles - voet',WIT,profiel([(0,7930),(-60,7965),(-108,8020),(-108,8130),(0,8240)],L0-d*1000-56,L0-d*1000+56))
for x in(130,1600): console(B2,x,8080,9010,740,st=False); B2('consoles - voet',WIT,profiel([(0,7930),(-60,7965),(-108,8020),(-108,8130),(0,8240)],x-56,x+56))
pijp(B0,55,0,8750); NU(B0,'straatnaam op tegels','kozijnwit',*[box(x,x+146,-20,-5,z,z+146) for x in(L0-2750,L0-2600) for z in(2420,2570)]); NU(TV[0],'huisnummer 2','kozijnwit',box(tm-790,tm-660,-20,-8,2180,2310)); NU(TV[0],'huisnummer 2 - cijfer','zwart',pp(letters('2',tm-725,2245,78),-23,-19))
# ================================================================ 6. achtergevel en gemene muur [A, op ligging na]
AG=Vlak(A1,(UW,VR),PT[0]); LA=AG.L; ra=[(1150,1000),(3300,1000),(6400,1050),(8900,1050)]; o=[sbox(c-w_/2,6050,c+w_/2,7800) for c,w_ in ra]; v,w=[],[]
for c,w_ in ra: a,b=boog_(AG,c,7800,w_/2,170,False,'ruit',215,sl=False,diep=40); v.append(a); w.append(b); raam(AG,c-w_/2,c+w_/2,6050,7800,7050,True,nm='ramen'); dorpel(AG,c-w_/2-50,c+w_/2+50,5930,6055)
gevelsteen(AG,sbox(0,-300,LA,9430),G6,o,v,w)
for x in(260,2220,4850,7650,9980,LA-130): console(AG,x,8080,8930,470,st=False); AG('consoles - voet',WIT,profiel([(0,7930),(-60,7965),(-108,8020),(-108,8130),(0,8240)],x-56,x+56))
GM=Vlak(A1,(UW,VM),(UW,VR)); LG=GM.L; gevelsteen(GM,Polygon([(0,-300),(LG,-300),(LG,9400),(LG-2350,12600),(2700,12600),(0,9750)]),G6,dik=280)
UB=[(-4.95,-2.85),(-5.03,-4.17),(-5.88,-6.57),(-7.35,-10.19),(-5.856,-10.75),(-6.46,-12.06),(-3.83,-13.02),(-1.118,-3.39),(-.1,-2.85)]; A1('lage uitbouw nr. 12','grijspleister',prisma([mm(p) for p in UB],-300,4150)); A1('lage uitbouw nr. 12 - dakbedekking','dakleer',prisma([mm(p) for p in Polygon(UB).buffer(-.12).exterior.coords[:-1]],4150,4185)); q=Polygon(UB); A1('lage uitbouw nr. 12 - daktrim','zink',*[Part.Face([Part.makePolygon([V(x*1000,y*1000,4150) for x,y in r]) for r in(q.exterior.coords,q.buffer(-.09).exterior.coords)]).extrude(V(0,0,80))]); A1('lage uitbouw nr. 12 - lichtkoepels','glaslicht',*[box(x*1000-450,x*1000+450,y*1000-450,y*1000+450,4180,4420) for x,y in((-3.6,-6.),(-4.3,-9.))])
# ================================================================ 4. dak [L, F]
NW_=np.array([.9663,-.2575]); EB=(8.054,1.181); GV,GR=7.79,-3.35; SV=1.06; NOK=12.25 if TOEN else 12.80; OCT=Polygon(oct_(AP-.02))
eB=lambda v:(EB[0]+(v-EB[1])*.26649,v); UE_=8.1; hk=eB(1.354)
VOET=Polygon([(UW,GR),eB(GR),hk,(UE_,3.98),CT,(5.60,7.15),(5.60,GV),(UW,GV)]).buffer(0); vl_=lambda x,y,z,gx,gy:(gx,gy,z-gx*x-gy*y)
HV=[vl_(0,GV,9.12,0,-SV),vl_(0,GR,9.05,0,1.30),vl_(EB[0],EB[1],9.12,-1.04*NW_[0],-1.04*NW_[1]),vl_(UE_,0,9.12,-1.04,0),vl_(0,0,NOK,0,0)]; KV=[vl_(-2.,0,12.22,GS,0),vl_(-2.,0,12.22,-GS,0)]; KF=sbox(UW,3.5,.86,7.95); nmn=['voor','achter','oost','portaal','plat']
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
    (schubben if TOEN else bekleed)((o2,r(u),r(w),r(n)),Polygon([((a-o).dot(u),(a-o).dot(w)) for a in q]).buffer(0),LRIJ,groep)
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
lo=LS(list(OCT.exterior.coords))
for nm,p,r in ALLE[:4]:                       # loodslab waar het dak tegen de toren komt
    l=lo.intersection(r.buffer(.03)); l=shapely.line_merge(l) if l.geom_type=='MultiLineString' else l
    for k in getattr(l,'geoms',[l]):
        if k.geom_type!='LineString': continue
        for a,b in zip(k.coords,k.coords[1:]):
            if math.dist(a,b)<.05: continue
            n=np.array([b[1]-a[1],a[0]-b[0]])/math.dist(a,b); n=n if n@(np.array(a)-np.array(CT))>0 else -n; q=[V(*mm((c[0]+n[0]*.022,c[1]+n[1]*.022,zp(p,*c)+h))) for c,h in((a,-.03),(b,-.03),(b,.17),(a,.17))]; D1('loodslabben langs de toren','lood',Part.Face(Part.makePolygon(q+[q[0]])).extrude(V(n[0]*20,n[1]*20,0)))
za=lambda v:9.12+SV*(GV-v); vt=GV-(NOK-9.12)/SV
sch=lambda v0,v1,u,b,h:veelvlak([[(u-b,v0*1000,za(v0)*1000-90),(u+b,v0*1000,za(v0)*1000-90),(u+b,v0*1000,za(v0)*1000+h),(u-b,v0*1000,za(v0)*1000+h)],[(u-b,v1*1000,za(v1)*1000-90),(u+b,v1*1000,za(v1)*1000-90),(u+b,v1*1000,za(v1)*1000+h),(u-b,v1*1000,za(v1)*1000+h)][::-1]]+[[(u+s*b,v0*1000,za(v0)*1000+e),(u+t*b,v0*1000,za(v0)*1000+f),(u+t*b,v1*1000,za(v1)*1000+f),(u+s*b,v1*1000,za(v1)*1000+e)] for s,e,t,f in((-1,-90,1,-90),(1,-90,1,h),(1,h,-1,h),(-1,h,-1,-90))])
D1('loodstrook op de woningscheiding','lood',sch(GV-.75,vt,480,75,70)); D1('zinken rand op de woningscheiding','lood',box(430,530,-500,vt*1000,NOK*1000,NOK*1000+50))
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
D1('gordingen in de topgevel','gevelgrijs',*[box(-2000+s*x-55,-2000+s*x+55,6700,7900,12050-GS*x-215,12050-GS*x-60) for s in(-1,1) for x in(950,1900)],box(-2060,-1940,6700,7900,11800,11990))
for s in(-1,1):                                  # grijs houtwerk: schuine stijlen op klossen, regel, spantbeen en schoor
    l=[GH+(1760 if s<0 else 1980)*s,GH+(2250 if s<0 else 2500)*s]; ry=-700; B=lambda p,q,d=84,e=84:FH('houtwerk van de topgevel','gevelgrijs',staaf(p,q,d,e)); hz=lambda x:H_(x,430)
    for x in l: B((x,-58,8225),(x,ry,9430)); FH('houtwerk van de topgevel','gevelgrijs',box(x-58,x+58,ry-58,ry+58,9385,9425),box(x-52,x+52,-112,-6,8225,8262))
    x0_,x1_=sorted((l[0]-s*130,l[1]+s*110)); FH('houtwerk van de topgevel','gevelgrijs',box(x0_,x1_,ry-46,ry+46,9425,9515)); B((l[0],ry,9500),(l[0],ry,hz(l[0]))); B((GH+s*2330,ry,hz(GH+s*2330)),(GH+s*870,ry,hz(GH+s*870))); B((l[0]-s*90,ry,9500),(GH+s*960,ry,hz(GH+s*960)-40),70,70)
FH('houtwerk van de topgevel','gevelgrijs',box(GH-900,GH+900,-746,-654,10868,10952))
# ---- dakramen [F, O]
def dakraam(p,u,v,b=.90,l=1.17,nm='dakramen'):
    n=V(-p[0],-p[1],1); n.normalize(); x=V(0,0,1).cross(n); x.normalize(); w=n.cross(x); c=V(u*1000,v*1000,zp(p,u,v)*1000); M=App.Matrix(x.x,w.x,n.x,c.x, x.y,w.y,n.y,c.y, x.z,w.z,n.z,c.z, 0,0,0,1); b,l=b*500,l*500; f=lambda *q:_tr(comp(list(q)),M); k=box(-b,b,-l,l,-60,105).cut(box(-b+58,b-58,-l+58,l-58,-80,200))
    D1(nm+' - kozijn','zinkdonker',f(k)); D1(nm+' - gootstuk','lood',f(box(-b-110,b+110,-l-170,l+110,8,24))); D1(nm+' - glas','glaslicht',f(box(-b+50,b-50,-l+50,l-50,70,80)))
for u in(3.80,1.60) if TOEN else (): kapel_later.append(u)
for u in() if TOEN else (3.86,1.63): dakraam(HV[0],u,6.95)
for u in() if TOEN else (1.6,3.3,-1.9): dakraam(HV[1],u,-2.15,.78,1.0)
if not TOEN: D1('lichtkoepel','glaslicht',box(-2900,-2000,1100,2000,12800,12990))
# ---- schoorstenen [F, L]
SK=Vak(G4,'Schoorstenen - '); mets=lambda A_,B_,z0,z1:[bekleed(assen(MW*vlak(a,b)[0]),sbox(0,z0,math.dist(a,b)*1000,z1),RB('bak'),G4) for a,b in((A_,(B_[0],A_[1])),((B_[0],A_[1]),B_),(B_,(A_[0],B_[1])),((A_[0],B_[1]),A_))]
for i,(a,b,c,d,zt,kr) in enumerate(((.03,.73,3.42,4.10,14.02,True),(-.02,.50,.15,.85,14.2,False),(-4.95,-4.40,3.65,4.50,13.97,False),(-4.95,-4.40,.10,.74 if TOEN else 1.45,14.0 if TOEN else 13.8,False))+(((-4.95,-4.40,2.55,3.35,13.15,False),) if TOEN else ())):
    z0=9.8 if c>3 else NOK-.1; SK('kern','voeg',box(a*1000,b*1000,c*1000,d*1000,z0*1000,zt*1000-60)); mets((a,c),(b,d),z0*1000,zt*1000-190); e=.028; SK('kop','kerk1',box((a-e)*1000,(b+e)*1000,(c-e)*1000,(d+e)*1000,zt*1000-190,zt*1000-65)); SK('afdekking','cement',box((a-.01)*1000,(b+.01)*1000,(c-.01)*1000,(d+.01)*1000,zt*1000-65,zt*1000)); SK('kanalen','zwart',*[Part.makeCylinder(95,30,V((a+b)*500,(c+(d-c)*k)*1000,zt*1000-20)) for k in(.3,.7)])
    if kr: l=[(a,c),(b,c),(b,d),(a,d)]; lp=[((a+b)/2,c),(b,c),(b,d),(a,d),(a,c),((a+b)/2,c)]; SK('witte kraag',WIT,omloop([(-.02,12.93),(.10,12.93),(.10,13.02),(.0,13.20),(-.02,13.20)],lp))
    lp=[((a+b)/2,c),(b,c),(b,d),(a,d),(a,c),((a+b)/2,c)]; SK('loodslabben','lood',omloop([(q_,z_+NOK-12.8) for q_,z_ in((-.01,12.72),(.02,12.72),(.02,12.98 if not kr else 12.92),(-.01,12.99 if not kr else 12.92))],lp)); [SK.m('schoorsteenpotten','kerk1',rev(((a+b)*500,(c+(d-c)*k)*1000,zt*1000-20),[(88,0),(95,40),(78,80),(72,360),(92,390),(92,440),(60,440),(60,300)],14)) for k in((.2,.5,.8) if zt==13.15 else ())]
if not TOEN: SK('ontluchtingen','zinkdonker',*[Part.makeCylinder(70,620,V(x,y,12780)) for x,y in((1050,1900),(1050,2350))],*[Part.makeCone(120,60,70,V(x,y,13400)) for x,y in((1050,1900),(1050,2350))])
# ================================================================ 5. torenspits [F]
A0,Z0,AK,ZK,A2,Z2=2.48,12.73,1.746,13.50,.125,19.62
def oc3(a,z,b,y): return Part.makeLoft([Part.makePolygon([V(*mm((*p,h))) for p in oct_(r)+oct_(r)[:1]]) for r,h in((a,z),(b,y))],True,True)
P1('onderlaag','leidonker',oc3(A0,Z0,AK,ZK),oc3(AK,ZK,A2,Z2))
def schacht(k,a,z,b,y,rij):
    n=V(math.cos(math.radians(k)),math.sin(math.radians(k)),(a-b)/(y-z)); n.normalize(); u=V(0,0,1).cross(n); u.normalize(); w=n.cross(u); o=V(*mm((*AX(k,a),z)))+n*3; H=math.hypot(a-b,y-z)*1000; T=MW.multVec; o2=T(o); r=lambda q:T(o+q)-o2; (schubben if TOEN else bekleed)((o2,r(u),r(w),r(n)),Polygon([(-a*t8*1000,0),(a*t8*1000,0),(b*t8*1000,H),(-b*t8*1000,H)]),rij,G5)
R3=[(i*105.,(i+1)*105.,'lei') for i in range(80)]
for k in range(0,360,45): schacht(k,A0,Z0,AK,ZK,R3); schacht(k,AK,ZK,A2,Z2,R3)
for i in range(8):
    a,b,c=[V(*mm((*oct_(r)[i],z))) for r,z in((A0+.01,Z0+.01),(AK+.015,ZK+.005),(A2+.015,Z2))]; P1('loden hoekkepers','lood',Part.makeCylinder(30,(b-a).Length,a,b-a),Part.makeCylinder(30,(c-b).Length,b,c-b),Part.makeSphere(31,b))
    d=V(*mm((*oct_(AK+.015)[(i+1)%8],ZK+.005))); P1('loden hoekkepers','lood',Part.makeCylinder(16,(d-b).Length,b,d-b)) if False else None
if TOEN: windvaan()
else: P1.m('loden peer en piron','lood',rev((CT[0]*1000,CT[1]*1000,0),[(150,19540),(128,19600),(104,19900),(92,20180),(88,20330),(104,20350),(104,20385),(88,20400),(120,20440),(178,20470),(188,20500),(172,20530),(110,20575),(72,20660),(58,21000),(44,21330),(40,21360),(62,21385),(66,21420),(44,21450),(26,21490),(20,21600),(0,21720)],32))
KLV=lambda w,h,z:uu([shapely.Point(-w*.42,z+h*.30).buffer(w*.52),shapely.Point(w*.42,z+h*.30).buffer(w*.52),shapely.Point(0,z+h*.62).buffer(w*.56),sbox(-w*.94,z,w*.94,z+h*.30)])
def kapel(F,s,rondb,lang,sg_,dicht=True):
    """dakkapelletje: voorbord met raampje en (klaver)boog, uitkragend kapje op schoren, zinken piron. s = schaal, lang = diepte naar achteren"""
    q=lambda x:x*s; b,ze,zt=q(335),q(890),q(1255); P=Polygon([(-b,0),(b,0),(b,ze),(0,zt),(-b,ze)]); R=sbox(-q(225),q(70),q(225),q(640)) if not rondb else sbox(-q(190),q(60),q(190),q(560)).union(shapely.Point(0,q(560)).buffer(q(190))); K=KLV(q(215),q(330),q(730)) if not rondb else Polygon()
    F('dakkapellen - voorborden',WIT,pp(P.difference(R).difference(K),0,q(70))); F('dakkapellen - raampjes','taupe',pp(R,q(48),q(66)),pp(ring(R,q(34)),q(30),q(50))); 
    if not rondb: F('dakkapellen - klaverblad'+(' (dicht)' if dicht else ''),'taupe' if dicht else 'nacht',pp(K,q(56),q(66)))
    F('dakkapellen - dorpels',WIT,box(-b-q(40),b+q(40),-q(55),q(60),-q(45),q(12))); F('dakkapellen - wangen','lood',box(-b+q(8),b-q(8),q(68),lang,-q(300),ze),pp(Polygon([(-b,ze),(b,ze),(0,zt)]),q(68),lang))
    hb,uit=q(500),q(330); d=(zt-ze)/b; ht=lambda x:zt+q(70)-abs(x)*d; kap=Polygon([(-hb,ht(hb)),(0,ht(0)),(hb,ht(hb)),(hb,ht(hb)-q(52)),(0,ht(0)-q(56)),(-hb,ht(hb)-q(52))]); F('dakkapellen - kapjes','zink',pp(kap,-uit-q(20),lang)); F('dakkapellen - kapjes, onderkant',WIT,pp(tl(kap,0,-q(26)).difference(kap),-uit,q(60)))
    M_=Polygon([(-hb+q(20),ht(hb)-q(30)),(0,ht(0)-q(30)),(hb-q(20),ht(hb)-q(30)),(hb-q(20),ht(hb)-q(170)),(q(270),ht(q(270))-q(330)),(-q(270),ht(q(270))-q(330)),(-hb+q(20),ht(hb)-q(170))]); gat=(KLV(q(235),q(380),q(690)) if not rondb else shapely.Point(0,q(740)).buffer(q(255))).union(sbox(-q(222) if not rondb else -q(250),0,q(222) if not rondb else q(250),q(735))); F('dakkapellen - klaverboog' if not rondb else 'dakkapellen - rondboog',WIT,pp(M_.difference(gat),-uit,-uit+q(48)))
    for e in(-1,1):
        c=bez((0,q(330)),(-uit*.25,q(420)),(-uit*.95,q(560)),(-uit+q(10),q(800)),n=9); n_=np.gradient(c,axis=0); n_/=np.linalg.norm(n_,axis=1)[:,None]; n_=np.stack([-n_[:,1],n_[:,0]],1)*q(24); F('dakkapellen - schoren',WIT,profiel([tuple(a) for a in c+n_]+[tuple(a) for a in(c-n_)[::-1]],*sorted((e*(b-q(5)),e*(b-q(68)))))); F('dakkapellen - zijlijsten',WIT,box(*sorted((e*(b-q(5)),e*(b-q(68)))),-uit,0,ze-q(100),ze-q(20)))
    F.m('dakkapellen - pironnen','zinkdonker',rev((0,-uit+q(50),ht(0)),[(q(34),-q(40)),(q(38),q(30)),(q(20),q(60)),(q(18),q(150)),(q(46),q(175)),(q(56),q(205)),(q(30),q(240)),(q(15),q(290)),(q(12),q(420)),(q(26),q(440)),(q(20),q(470)),(0,q(560))],14))
plk=lambda k,r,z:frame((math.cos(math.radians(k)),math.sin(math.radians(k)),0),V(*mm((*AX(k,r),z))))
for k in(0,90,180,270): kapel(Vlak(P1,M=plk(k,1.79,13.47)),1.,False,900.,k)
for k in(45,135,225,315): kapel(Vlak(P1,M=plk(k,1.20,15.74)),.66,True,560.,k)
kapel(Vlak(D1,M=frame((1,0,0),V(7300,2430,9730))),1.05,False,1300.,0,False)
for u in kapel_later: kapel(Vlak(D1,M=frame((0,1,0),V(u*1000,7250,9660))),1.08,False,1400.,90,False)
# ================================================================ sluitstenen met koppen en sierankers (1x getekend)
XK=64+34*50/264; KS=van(veelvlak([[(-XK,-30,-80),(XK,-30,-80),(98,-30,134),(-98,-30,134)],[(-64,40,-130),(64,40,-130),(98,40,134),(-98,40,134)][::-1],[(-64,12,-130),(64,12,-130),(XK,-30,-80),(-XK,-30,-80)],[(-64,40,-130),(64,40,-130),(64,12,-130),(-64,12,-130)],[(-98,-30,134),(98,-30,134),(98,40,134),(-98,40,134)]]+[q if s<0 else q[::-1] for s in(-1,1) for q in([(s*64,40,-130),(s*64,12,-130),(s*XK,-30,-80),(s*98,-30,134),(s*98,40,134)],)]))
for n,l in KOPPEN.items(): reeksm('Sluitstenen - '+n,[KS]+([kopvorm(n)*1.06+np.array([0,-4,38.])] if n!='kaal' else []),l,G2,'beeldsteen')
def smeed(c,k,b=11,d=34): return veeg(np.array(vlk([(k*x,z) for x,z in c],-28)),PLAT(b,d),vn=(0,1,0))
strip=lambda z0,z1,top:[van(box(-21,21,-34,-4,z0+60,z1)),van(pp(Polygon([(-21,z0+62),(21,z0+62),(15,z0),(-15,z0)]),-34,-4)),rev((0,-34,40),[(0,-22),(20,-18),(24,0),(20,18),(0,22)],12),van(box(-30,30,-40,-2,18,62))]+top
q=strip(-330,430,[van(pp(Polygon([(-21,415),(21,415),(46,432),(52,452),(30,448),(0,474),(-30,448),(-52,452),(-46,432)]),-34,-4))])
for k in(1,-1): q+=[smeed(krul(6,60,74,520,50,-1,40),k),smeed(krul(8,225,62,300,32,-1,20),k),smeed(krul(6,-185,80,330,40,-1,10),k)]
reeksm('Sierankers',q,ANKERS,G2,'ijzer')
for k in(1,-1):
    q=strip(-330,560,[van(box(min(0,k*92),max(0,k*92),-34,-26,-60,-14))])+[smeed(krul(10,70,58,640,52,-1,90),k),smeed(krul(14,250,40,240,28,-1,20),k),smeed(krul(10,90,30,230,28,-1,30),k)]; reeksm('Sierankers toren '+('links' if k>0 else 'rechts'),q,ANKERT[k],G1,'ijzer')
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
zone(ZON[0],-8,'klinker','Straat - stoep'); zone(ZON[1],-10,'hardsteen','Straat - trottoirband'); (None if TOEN else zone(ZON[2],-75,'fietspad','Straat - fietspad')); zone(uu(ZON[2:]) if TOEN else ZON[3],-85,'keien' if TOEN else 'asfalt','Straat - rijweg')
q=np.array([(*p,0) for p in LS(lijn_(.22)).segmentize(1.).coords])[:,:2]; z_=uZ(q); a=np.stack([(q[:,0]*c_-q[:,1]*s_)*1000,(q[:,0]*s_+q[:,1]*c_)*1000,z_*1000-10],-1); b=a-[0,0,120]; mesh('Straat - trottoirband (zijkant)',np.concatenate([np.stack([b[:-1],b[1:],a[1:]],1),np.stack([b[:-1],a[1:],a[:-1]],1)]),G9,'hardsteen')
# ================================================================ bekleding wegschrijven
for (g,kl),l in sorted(BUF.items()): t=np.concatenate([x for x in l if len(x)] or [np.zeros((0,3,3))]); mesh('%s - %s'%(g.split(' ',1)[1],{'k':'baksteen ','l':'leien ','p':'pannen '}[kl[0]]+str(int(kl[-1])+1)),t,g,kl)
print('driehoeken',sum(len(t) for t in MES.values()))
if TOEN: bewaar(KLAD)
else: KIND.wait(); assert KIND.returncode==0,'1910 mislukt'; voegsamen(KLAD); os.remove(KLAD); opslaan()
