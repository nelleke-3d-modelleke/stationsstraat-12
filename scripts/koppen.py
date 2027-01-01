"""Koppen op de sluitstenen, elk apart geboetseerd naar eigen foto's (januari 2027). Wordt met exec ingelezen na vrij.py. Maten in mm, voorkant = -y, z omhoog, oorsprong = midden van de kop."""
def _spg(l): return [q for p in l for q in(p,(p[0],(-p[1][0],*p[1][1:]),*(((-p[2][0],*p[2][1:]),) if p[0]=='k' else (p[2],)),*p[3:]))]      # ook gespiegeld
def _gat(l): return [(*p,0,0,'gat') if p[0]=='b' else (*p,'gat') for p in l]
def _lok(pts,r0,r1): return [('k',a,b,r0+(r1-r0)*i/(len(pts)-1),r0+(r1-r0)*(i+1)/(len(pts)-1)) for i,(a,b) in enumerate(zip(pts,pts[1:]))]
def _golf(x,z0,z1,y0=-30,y1=-44,a=6,n=7,f=1.,uit=0.): return [(x+uit*t+a*math.sin(f*2*math.pi*t),y0+(y1-y0)*t,z0+(z1-z0)*t) for t in np.linspace(0,1,n)]
def gezicht(mond='dicht',breed=1.,wenk=False,frons=0.,lach=0.,neus=1.):
    """schedel, kaak, neus, ogen en mond; mond = dicht, open, gil of tong"""
    b=breed; p=[('b',(0,-28,14),(57*b,58,68)),('b',(0,-42,-30),(43*b,42,46)),('k',(0,-16,-50),(0,2,-100),30,32)]+_spg([('b',(28*b,-59,-12+3*lach),(20,19,22)),('k',(36*b,-70,26+frons*5),(9,-86,23-frons*6),6,5.5)])
    p+=[('b',(0,-76,-66),(17,13,12)),('k',(0,-83,22),(0,-101*neus,-8),5,8.5)]+_spg([('b',(8.5,-91,-12),(6.5,8,5.5))])
    p+=_gat(_spg([('b',(21*b,-92,9.5),(14.5,20,11))])); p+=[('b',(s*21*b,-71,9.5),(11.5,13 if not(wenk and s>0) else 15,9.5)) for s in(-1,1)]
    p+=[('k',(s*10*b,-82,17-(8 if wenk and s>0 else 0)),(s*33*b,-74,15-(7 if wenk and s>0 else 0)),3.4,3.) for s in(-1,1)]+[('k',(s*12*b,-80,2),(s*31*b,-74,3),3.,2.6) for s in(-1,1)]+_gat([('b',(s*21*b,-86,10),(3.4,5,3.6)) for s in(-1,1) if not(wenk and s>0)])
    if mond=='dicht':
        z=-38; h=5*lach; p+=[('k',(-16,-82,z+h),(0,-88,z-1),4,5),('k',(16,-82,z+h),(0,-88,z-1),4,5),('k',(-11,-84,z-8+h*.5),(11,-84,z-8+h*.5),5.5,5.5)]+_gat([('k',(-19,-88,z-4+h),(0,-94,z-5),2.2,2.4),('k',(19,-88,z-4+h),(0,-94,z-5),2.2,2.4)])
    else:
        a,h={'open':(15,9),'gil':(19,19),'tong':(19,12)}[mond]; z=-42-(5 if mond=='gil' else 0); t=np.linspace(0,2*math.pi,13); q=[((a+2)*math.cos(u),-83-4*math.cos(u*2+math.pi)*.5,z+(h+2)*math.sin(u)) for u in t]
        p+=[('k',u,v,5,5) for u,v in zip(q,q[1:])]+_gat([('b',(0,-90,z),(a,30,h))])
        if mond=='gil': p+=[('k',(-11,-78,z+h-3),(11,-78,z+h-3),3.5,3.5)]
        if mond=='tong': p+=[('b',(1,-82,z-5),(12,14,7)),('k',(1,-90,z-7),(2,-97,z-20),11,9)]
    return p
def _oor(punt=False): return _spg([('k',(54,-26,-10),(74 if punt else 66,-24,30 if punt else 14),11,5 if punt else 10)])+_gat(_spg([('k',(59,-42,-4),(69 if punt else 64,-38,16 if punt else 10),6,3.5)]))
def _haar(z=62,n=9,w=54,d=12,r=10): return [('b',(w*math.sin(t),-28-46*math.cos(t),z-12*abs(math.sin(t))+(6 if i%2 else -2)),(r+2,d,r)) for i,t in enumerate(np.linspace(-1.35,1.35,n))]
def kop_diadeem():                                # vrouw met gekartelde haarband en lang haar
    p=gezicht('dicht')+_haar(52,11,57,11,10)+[('k',(-46,-60,52),(0,-84,66),8,8),('k',(46,-60,52),(0,-84,66),8,8),('b',(0,-90,58),(5,5,5))]
    p+=[('k',(60*math.cos(t),-26,20+60*math.sin(t)),(76*math.cos(t),-26,20+76*math.sin(t)),8,3) for t in np.linspace(-.1,math.pi+.1,15)]
    for s in(-1,1):
        for x,a in((56,5),(64,-5)): p+=_lok(_golf(s*x,20,-120,-34,-22,a,8,1.3),10,6)
    return p
def kop_hoofddoek():                              # glimlachende vrouw met hoofddoek en knot
    p=gezicht('dicht',lach=1.)+[('k',(-52,-46,44),(0,-78,62),11,11),('k',(52,-46,44),(0,-78,62),11,11),('b',(0,-28,50),(63,50,42))]+_spg([('b',(66,-14,30),(18,18,18)),('k',(58,-36,30),(60,-38,-20),11,12),('k',(60,-34,-20),(64,-20,-112),12,8)])
    return p
def kop_muts():                                   # knipogende jongen met puntmuts
    p=gezicht('dicht',1.05,wenk=True,lach=.5)+[('k',(-60,-44,46),(0,-86,58),8,9),('k',(60,-44,46),(0,-86,58),8,9),('k',(0,-30,56),(0,-34,104),48,10)]+[('b',(x,-88,46),(8,7,7)) for x in(-14,0,14)]
    for s in(-1,1):
        for k,z in enumerate((28,8,-14,-34)): p+=[('b',(s*(60+4*(k%2)),-40,z),(14,17,14))]
    return p
def _baard(l=46,n=9,w=34): return [q for i,x in enumerate(np.linspace(-w,w,n)) for q in _lok([(x,-70+abs(x)*.5,-46-abs(abs(x)-w*.5)*.1),(x*1.05+3*(-1)**i,-76+abs(x)*.5,-62),(x*.72,-72+abs(x)*.4,-62-l*(1-abs(x)/w*.55))],9,4)]
def _snor(w=40,z=-27,l=-52): return _spg([q for q in _lok([(4,-94,z),(w*.5,-90,z-5),(w*.8,-78,z-16),(w*.85,-72,l)],7,4)])
def kop_sater():                                  # sater: spitse oren, korte horens, open mond, krullende baard
    return gezicht('open',frons=.6,neus=1.03)+_oor(True)+_haar(58,7,48,10,10)+_baard(44)+_snor(34,-28,-48)+_spg([('k',(20,-62,66),(30,-58,88),9,4)])
def kop_duivel():                                 # duivel met uitgestoken tong
    return gezicht('tong',frons=1.,neus=1.05)+_oor(True)+_spg([('k',(36,-58,56),(56,-68,82),11,4)])+_haar(64,7,44,9,8)+_spg(_lok([(56,-28,-24),(64,-34,-52),(54,-40,-72),(66,-44,-90)],12,5))
def kop_faun():                                   # faun: horentjes, puntoren, gesloten mond
    return gezicht('dicht',.96,frons=.4,neus=1.04)+_oor(True)+_haar(58,9,48,11,10)+_spg([('k',(34,-56,58),(62,-64,70),10,4),('k',(54,-26,-30),(58,-16,-110),9,11)])
def kop_dame():                                   # treurige dame met parelband en sluier
    return gezicht('open',1.06,frons=-.9)+_haar(50,9,52,9,9)+[('k',(-54,-42,54),(0,-72,70),9,9),('k',(54,-42,54),(0,-72,70),9,9)]+[('b',(x,-52-.0*x,-96-abs(x)*-.12),(6,6,6)) for x in(-44,-22,0,22,44)]+_spg([('b',(70,-22,18),(13,13,12)),('k',(60,-30,40),(64,-22,-96),13,11)])
def kop_grijsaard():                              # kale man met lange hangsnor en golvende baard
    p=gezicht('open',frons=.5)+_baard(30,7,24)+_oor()
    for s in(-1,1):
        p+=_lok([(s*5,-94,-26),(s*24,-90,-32),(s*33,-78,-56),(s*30,-68,-88),(s*40,-60,-112)],9,5)
        for x in(52,62): p+=_lok(_golf(s*x,-4,-104,-36,-34,6,8,1.4),12,6)
    return p
def kop_leeuw():                                  # leeuwachtig masker met open bek en manen
    p=[('b',(0,-26,8),(58,56,64)),('b',(0,-70,-14),(30,30,24)),('k',(0,-76,26),(0,-98,0),13,13),('b',(0,-106,0),(13,8,8)),('b',(0,-62,-58),(25,28,13))]+_spg([('b',(15,-92,-16),(16,14,12)),('k',(36,-70,32),(10,-84,24),9,8),('k',(44,-26,48),(58,-26,70),14,7)])+_gat([('b',(0,-92,-40),(21,34,13))])+_gat(_spg([('b',(24,-88,14),(10,13,7))]))+_spg([('b',(24,-72,13),(9,10,7)),('k',(12,-92,-31),(12,-92,-41),3.5,2)])
    for i,t in enumerate(np.linspace(-.35*math.pi,1.35*math.pi,17)): c,s=math.cos(t),math.sin(t); p+=_lok([(52*c,-36,58*s),(70*c+5*s,-38,76*s-5*c),(84*c-4*s,-26,94*s+4*c-(8 if s<0 else 0))],14,6)
    return p
def kop_lokken():                                 # vrouw met haarsieraad en golvende lokken
    p=gezicht('dicht',lach=.3)+_haar(54,9,54,10,11)+[('b',(0,-84,62),(9,7,9)),('b',(-14,-82,58),(6,5,6)),('b',(14,-82,58),(6,5,6))]
    for s in(-1,1):
        for x,a,u in((54,7,2),(66,-7,8),(60,6,-6)): p+=_lok(_golf(s*x,26,-112,-36,-44,a,10,1.6,s*u),11,6)
    return p
def kop_lacher():                                 # lachende man met wijd open mond
    return gezicht('gil',frons=.2,lach=1.,neus=1.04)+_oor()+[('b',(0,-20,42),(60,46,46))]+_spg(_lok([(56,-28,-22),(60,-36,-54),(50,-44,-74),(62,-48,-92)],11,5))
def _snuit(y=-88,z=-22,open_=True,r=16):
    """dierensnuit: brede neus, bolle bovenlip en open bek"""
    return [('k',(0,-82,24),(0,y-12,-4),9,12),('b',(0,y-18,-6),(13,8,7))]+_spg([('b',(13,y-3,z),(r+2,15,12)),('b',(34,-62,-14),(16,18,18))])+[('b',(0,-66,-64),(26,24,13))]+(_gat([('b',(0,y-10,-43),(25,26,7.5))]) if open_ else _gat([('k',(-26,y-4,-36),(0,y-14,-34),2.6,2.6),('k',(26,y-4,-36),(0,y-14,-34),2.6,2.6)]))
def _dier(frons=.6): return [q for q in gezicht('dicht',frons=frons) if not(q[0]=='k' and q[1][2]<-36 and q[1][1]<-80)]
def _dieroor(x=70,z=30): return _spg([('b',(x,-26,z),(19,12,15)),('k',(x,-26,z+4),(x+18,-22,z+24),12,4)])+_gat(_spg([('b',(x+3,-42,z+2),(10,12,8))]))
def _kraag(r0,r1,n,zc=-4,a0=1.08,a1=1.92,y=-26): return [('k',(r0*math.cos(t),y,zc+r0*math.sin(t)),(r1*math.cos(t),y-6,zc+r1*math.sin(t)),5,7) for t in np.linspace(a0*math.pi,a1*math.pi,n)]
def kop_kater():                                  # katachtige met manenkrans, puntoren en sikje
    return _dier(.9)+_snuit(open_=False)+_oor(True)+[('k',(50*math.cos(t),-44,20+50*math.sin(t)),(66*math.cos(t),-34,20+66*math.sin(t)),8,7) for t in np.linspace(.08*math.pi,.92*math.pi,13)]+_baard(26,7,26)+_spg([('k',(58,-30,-36),(56,-28,-92),10,9)])
def kop_hond():                                   # hond met hangoren
    return _dier(.1)+_snuit(-90)+_spg([('k',(50,-30,46),(80,-28,30),14,20),('k',(80,-28,30),(72,-28,-34),20,11)])+[('b',(0,-74,60),(9,8,9))]
def kop_kat():                                    # grijnzende kat met uitstaande manen
    p=_dier(.8)+_snuit(-88)+_dieroor(68,34)
    for s in(-1,1):
        for z,l in((8,26),(-14,30),(-38,30),(-62,20)): p+=_lok([(s*50,-34,z+10),(s*(50+l*.7),-38,z),(s*(50+l),-30,z-14)],11,4)
    return p+[('k',(x,-50,66),(x*1.25,-44,84-abs(x)*.15),9,4) for x in(-40,-24,-8,8,24,40)]
def kop_leeuwin():                                # leeuwin met krullen en ronde oren
    return _dier(.5)+_snuit(open_=False)+_haar(58,11,50,11,11)+_spg([('b',(68,-22,48),(20,12,20))])+_gat(_spg([('b',(70,-36,48),(10,12,10))]))+_baard(28,5,16)+_spg([q for x in(54,66) for q in _lok(_golf(x,22,-74,-36,-40,6,7,1.5),11,6)])
def kop_kalekop():                                # kaal mannetje met dierenoren, snuit en golvende baard
    return _dier(-.3)+_snuit(-86)+_dieroor(66,8)+_baard(34,9,40)+_spg([q for x in(52,64) for q in _lok(_golf(x,-20,-88,-38,-36,6,6,1.3),11,6)])
def kop_spotter():                                # spottend lachende kop met puntoren en ringbaard
    return gezicht('gil',frons=1.1,lach=2.,neus=1.1)+_oor(True)+[('k',(0,-40,70),(0,-36,92),16,7)]+_baard(26,7,28)+_spg([q for x in(56,) for q in _lok(_golf(x,-22,-90,-36,-40,7,7,1.5),12,6)])
def kop_grimas():                                 # grimmig masker met zware wenkbrauwen
    return _dier(1.)+_snuit(-90)+_dieroor(66,-4)+_spg([('k',(50,-58,58),(6,-88,24),10,8)])+_haar(64,7,40,9,8)
def kop_kraag():                                  # kop met muts en plooikraag
    return gezicht('dicht',1.06)+[('b',(0,-26,40),(62,48,46)),('k',(-50,-52,42),(0,-82,54),6,6),('k',(50,-52,42),(0,-82,54),6,6)]+_kraag(60,90,17)+_spg([('b',(74,-20,44),(15,12,18))])
def kop_hoofdband():                              # lachende vrouw met geknoopte hoofdband en lange lokken
    p=gezicht('open',lach=1.,frons=-.3)+[('b',(0,-26,38),(62,48,46)),('k',(-54,-48,40),(0,-84,56),8,8),('k',(54,-48,40),(0,-84,56),8,8),('k',(-40,-34,66),(-70,-30,92),14,5)]
    for s in(-1,1):
        for x in(56,68): p+=_lok(_golf(s*x,24,-110,-36,-42,7,9,1.5),11,6)
    return p
def kop_boer():                                   # kop met grote oren, krullen en open mond
    return gezicht('open',frons=-.4,lach=.6)+_oor()+_haar(56,9,52,11,11)+_spg(_lok(_golf(60,-14,-74,-32,-38,6,6,1.4),12,8))
KOPNAMEN=['kater','hond','kat','leeuwin','kalekop','spotter','grimas','kraag','hoofdband','boer','lacher','lokken']
def kopvorm(n): return klei(globals()['kop_'+n](),4.,7.)
