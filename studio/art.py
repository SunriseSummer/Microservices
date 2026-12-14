"""A small multiplane paper theatre. The film's illustrations are all paths, gradients and type."""
import skia as sk, numpy as np, math,random,os,re
from functools import lru_cache
from pathlib import Path
from math import sin,cos,pi
W,H=1920,1080
I='1B3942';D='102D36';E='386264';J='16796F';K='489D8E';M='ACD7C3';P='E1EFE1'
R='BC4939';C='E77455';Y='EBA844';L='F4CC80';A='F5EBD6';B='F9F5E9';WHT='FFFDF5';S='627772'
F='C7D5C7';N='496D8B';V='9E777B';BL='BADEE2';PINK='F6C9B7';BG='F8F5EC'
cv=None
fonts={}
for key,name,idx in [('cn','NotoSansCJK-Regular.ttc',2),('b','NotoSansCJK-Bold.ttc',2),('s','NotoSerifCJK-Bold.ttc',2),('m','dm-mono/DMMono_400Regular.ttf',0),('r','cormorant-garamond/CormorantGaramond_700Bold.ttf',0),('n','barlow-condensed/BarlowCondensed_400Regular.ttf',0)]:
    root=('/usr/share/fonts/opentype/noto/' if idx else 'fonts/')
    fonts[key]=sk.Typeface.MakeFromFile(root+name,idx)
    assert fonts[key],name
@lru_cache(None)
def ft(face,size):
    f=sk.Font(fonts[face],size);f.setSubpixel(True);f.setEdging(sk.Font.Edging.kAntiAlias);return f
def cl(x):return max(0,min(1,x))
def ease(x):
    x=cl(x);return x*x*(3-2*x)
def lerp(x,y,p):return x+(y-x)*p
def rgba(c,a=1):return (int(cl(a)*255)<<24)+int(c,16)
def pn(c,a=1,l=0):
    p=sk.Paint(Color=rgba(c,a),AntiAlias=True)
    if l:p.setStyle(sk.Paint.kStroke_Style);p.setStrokeWidth(l);p.setStrokeCap(sk.Paint.kRound_Cap);p.setStrokeJoin(sk.Paint.kRound_Join)
    return p
def tx(x,y,t,z=36,c=I,f='cn',al='c',limit=0,op=1):
    t=str(t)
    if not t or op<=0:return
    font=ft(f,z);w=font.measureText(t)
    if limit and w>limit:
        z=max(10,int(z*limit/w));font=ft(f,z);w=font.measureText(t)
    if al=='c':x-=w/2
    if al=='r':x-=w
    cv.drawString(t,x,y,font,pn(c,op))
def r(x,y,w,h,c=I,rad=0,a=1,l=0):
    if w>0 and h>0:cv.drawRoundRect(sk.Rect.MakeXYWH(x,y,w,h),rad,rad,pn(c,a,l))
def grad(x,y,w,h,c1,c2,rad=0,side=False):
    paint=pn(c1);paint.setShader(sk.GradientShader.MakeLinear([(x,y),(x+w if side else x,y+h)],[rgba(c1),rgba(c2)]))
    cv.drawRoundRect(sk.Rect.MakeXYWH(x,y,w,h),rad,rad,paint)
def dot(x,y,rr,c=I,a=1,l=0):
    if rr>0:cv.drawCircle(x,y,rr,pn(c,a,l))
def ov(x,y,w,h,c=I,a=1,l=0):cv.drawOval(sk.Rect.MakeXYWH(x-w,y-h,w*2,h*2),pn(c,a,l))
def line(x,y,u,v,c=I,w=3,a=1):cv.drawLine(x,y,u,v,pn(c,a,w))
def path(nodes,c=I,w=0,a=1,close=True):
    p=sk.Path();p.moveTo(*nodes[0])
    for pt in nodes[1:]:
        if len(pt)==2:p.lineTo(*pt)
        elif len(pt)==4:p.quadTo(*pt)
        else:p.cubicTo(*pt)
    if close:p.close()
    cv.drawPath(p,pn(c,a,w))
def stroke(nodes,c=I,w=3,a=1):path(nodes,c,w,a,False)
def arc(x,y,w,h,start,sweep,c=I,l=4,a=1):cv.drawArc(sk.Rect.MakeXYWH(x-w,y-h,w*2,h*2),start,sweep,False,pn(c,a,l))
def at(x,y,scale=1,rot=0):cv.save();cv.translate(x,y);cv.scale(scale,scale);cv.rotate(rot)
def end():cv.restore()
def dash(x,y,u,v,c=S,w=3):
    steps=max(1,int(math.hypot(u-x,v-y)/22))
    for j in range(steps):line(lerp(x,u,j/steps),lerp(y,v,j/steps),lerp(x,u,(j+.41)/steps),lerp(y,v,(j+.41)/steps),c,w,.65)
def arrow(x,y,u,v,c=I,w=4):
    line(x,y,u,v,c,w);at(u,v,1,math.degrees(math.atan2(v-y,u-x)));stroke([(-16,-10),(0,0),(-16,10)],c,w);end()
def star(x,y,z=1,c=Y):
    at(x,y,z);path([(0,-23),(4,-4,18,0),(4,4,0,23),(-4,4,-18,0),(-4,-4,0,-23)],c);end()
def shadow(x,y,w,h):
    ov(x,y,w,h,I,.063);ov(x,y,w*.75,h*.72,I,.067)
def panel(x,y,w,h,c=WHT,rad=18):
    for dx,dy,b,a in [(5,16,6,.045),(3,10,3,.05),(1,5,0,.06)]:r(x+dx-b,y+dy-b,w+b*2,h+b*2,I,rad+b,a)
    r(x,y,w,h,c,rad)
def check(x,y,z=1,c=J,ok=True):
    at(x,y,z);dot(2,6,48,D,.12);dot(0,0,47,c);dot(0,0,40,WHT,.5,2)
    if ok:stroke([(-20,-1),(-5,14),(19,-17)],WHT,8)
    else:line(-14,-14,14,14,WHT,7);line(-14,14,14,-14,WHT,7)
    end()
def leaf(x,y,z=1,rot=0,c=K):
    at(x,y,z,rot);path([(0,0),(-20,-28,-11,-60,0,-72),(19,-49,24,-22,0,0)],c)
    stroke([(0,0),(2,-25,0,-55)],I,1.8,.3);end()
def pot(x,y,z=1,phase=0):
    at(x,y,z);shadow(0,0,67,10)
    for i in range(9):
        rot=(i-4)*17+3*sin(i+phase)
        at(0,-50,1,rot);line(0,0,0,-88,I,2)
        leaf(0,-35,1+(i%3)*.24,0,[K,J,M,E][i%4]);end()
    path([(-46,-74),(46,-74),(34,-2),(-34,-2)],C);r(-50,-78,100,16,R,4)
    for i in range(5):line(i*14-30,-49,i*14-25,-15,PINK,4,.48)
    end()
def cloud(x,y,z=1):
    at(x,y,z)
    path([(-135,15),(-135,-10,-95,-30,-64,-21),(-38,-100,51,-98,65,-31),(105,-49,152,-21,155,15)],WHT,a=.91);end()
def theatre(x,y,z=1,t=0,sign='月桂剧场',shade=J):
    at(x,y,z);shadow(0,11,370,36)
    r(-285,-298,570,291,'F2CF94',3);r(-303,-310,606,22,I,4)
    for side in [-1,1]:
        at(side*220,-35)
        r(-51,-239,102,231,'F9E4BF',4)
        for h in range(2):
            yy=-194+105*h
            r(-34,yy,68,83,I,33);r(-34,yy+32,68,53,I)
            line(0,yy,0,yy+80,L,4);line(-33,yy+34,33,yy+34,L,3)
            r(-41,yy+79,82,9,'C98D61',2)
        end()
    path([(-153,-6),(-153,-321),(-153,-523,153,-523,153,-321),(153,-6)],shade)
    for j in range(3):
        arc(0,-320,145-11*j,145-11*j,180,180,L,2.9)
    for i in range(-4,5):
        at(0,-320,1,17*i);line(0,-8,0,-112,L,3,.69);end()
    star(0,-361,1.55,L);r(-125,-147,250,147,D,3)
    for k in range(-2,3):
        r(k*46-21,-136,42,124,'306060' if k%2 else '49847B',1)
        line(k*46-17,-124,k*46-17,-26,M,2,.62)
    r(-156,-279,312,82,I,5);r(-151,-274,302,72,'FFEDCA',5)
    tx(0,-221,sign,42,I,'s',limit=268)
    path([(-177,-190),(177,-190),(208,-129),(-208,-129)],C)
    for j in range(0,11,2):
        a=j/11;b=(j+1)/11
        path([(-177+354*a,-190),(-177+354*b,-190),(-208+416*b,-129),(-208+416*a,-129)],B)
    for j in range(11):
        x=-189+j*37.8;r(x-19,-136,38,25,B if j%2==0 else R,9)
    for h in range(3):r(-165-15*h,-17+h*10,330+30*h,11,['B16E4D','D9A279','E8C8A5'][h],2)
    for j in [-1,1]:
        line(j*307,-4,j*307,-173,I,6);dot(j*307,-184,21,L);dot(j*307,-187,13,WHT);r(j*307-14,-5,28,12,I,2)
    end()
def seat(x,y,z=1,c=C,label='A7',hot=False):
    at(x,y,z);shadow(0,118,161,21)
    for sd in (-1,1):
        path([(sd*106,14),(sd*74,14),(sd*92,116),(sd*105,116)],I)
    r(-102,-122,204,178,I,37)
    grad(-98,-135,196,189,c,R if c==C else E,36)
    r(-87,-123,174,158,WHT,26,.47,2)
    for i in [-2,-1,1,2]:line(i*32,-94,i*32,-14,WHT,2,.15)
    if label:
        r(-42,-94,84,48,A,9);tx(0,-60,label,32,I,'m',limit=76)
    r(-120,9,240,64,I,20);r(-118,-3,236,58,c,19)
    line(-92,9,92,9,WHT,4,.25)
    for sd in [-1,1]:
        r(sd*122-17,-18,34,97,I,12);r(sd*122-22,-26,44,30,L,11)
        line(sd*122-9,-16,sd*122+10,-16,B,3,.74)
    if hot:check(95,-106,.89)
    end()
def ticket(x,y,z=1,rot=-5,number='A7',key='K7',title='月桂剧场',c=J):
    at(x,y,z,rot);panel(-266,-125,532,250,WHT,14)
    r(-266,-125,128,250,c,14);r(-156,-125,18,250,c)
    for j in range(9):dot(-138,-111+j*28,5,B)
    for side in (-1,1):dot(124,side*125,12,BG)
    dash(124,-105,124,106,F,2.5)
    for i in range(19):r(151+i*4.7,-83,1+(i*7%4),82,I)
    tx(196,58,key,41,c,'m',limit=105)
    tx(-111,-58,title,31,I,'s','l',213)
    tx(-112,45,number,99,c,'r','l',208)
    tx(-109,94,'20:00    /    FRI',20,S,'m','l')
    for j in range(4):arc(-202,0,29+j*7,46+j*7,200,140,L,3)
    star(-202,10,1.28,L);tx(-202,77,'L A U R E L',14,B,'m')
    end()
def person(x,y,z=1,n=0,t=0):
    at(x,y,z);hair=I if not n else '744537';coat=K if not n else C
    shadow(0,188,138,19)
    if n:ov(-21,-16,94,114,hair)
    path([(-112,169),(-104,67,-79,33,-26,26),(24,26),(103,36,108,104,114,169),(70,193,-69,193,-112,169)],coat)
    r(-24,-16,49,79,'EAAC82',19);ov(0,-39,83,88,hair);ov(5,-25,73,78,'F7C89D')
    dot(-69,-12,16,'F7C89D')
    path([(-71,-14),(-104,-122,-32,-152,32,-125),(86,-121,99,-74,70,-67),(21,-66,-3,-90),(-22,-43,-54,-45),(-53,-5)],hair)
    if n:dot(-65,-99,39,hair);line(-66,-68,-47,-87,L,8)
    for i in [-14,44]:
        ov(i,-20,5,7 if t%4.6>.13 else 1,I)
        ov(i-5,0,12,6,C,.32)
        if not n:dot(i,-22,23,I,.85,3)
    if not n:line(10,-21,19,-21,I,3)
    stroke([(16,-17),(22,-5,14,-4)],R,2)
    stroke([(4,11),(17,23,32,10)],I,3)
    path([(-43,36),(2,57),(43,36),(29,78),(3,60),(-28,77)],B)
    for j in range(3):dot(3,91+33*j,4.5,B)
    for j in [-1,1]:line(j*74,105,j*70,168,I,3,.21)
    end()
def phone(x,y,z=1,msg='确认预订',c=J,t=0):
    at(x,y,z);panel(-135,-218,270,444,I,38);r(-124,-208,248,421,B,30)
    r(-47,-204,94,16,I,8)
    tx(0,-137,'月桂剧场',26,I,'s')
    seat(0,-18,.61,C,'A7',msg=='预订成功')
    if msg=='等待回执':arc(0,136,29,29,t*220,247,J,7)
    else:r(-101,103,202,66,c,33);tx(0,147,msg,27,WHT,'b',limit=183)
    line(-36,192,36,192,F,5);end()
def db(x,y,z=1,c=K,num=''):
    at(x,y,z);shadow(0,120,151,20)
    for j in range(3):
        yy=37-j*67
        grad(-110,yy,220,60,c,E,0,True);ov(0,yy+59,110,29,E)
        ov(0,yy,110,29,M if c==K else L)
        ov(0,yy,90,18,c,.33)
        line(-81,yy+33,-81,yy+56,B,5,.56)
        dot(78,yy+44,6,L)
    if str(num):
        r(-61,-25,122,81,WHT,17);tx(0,35,num,61,I,'n')
    end()
def server(x,y,z=1,c=J,status=''):
    at(x,y,z);shadow(0,105,150,19)
    for j in range(3):
        yy=-105+j*68
        path([(-116,yy),(-81,yy-19),(139,yy-19),(111,yy)],M)
        path([(110,yy),(139,yy-19),(139,yy+35),(110,yy+57)],I)
        r(-116,yy,229,59,c,10)
        for k in range(5):r(-84+k*13,yy+17,6,24,B,3,.52)
        dot(79,yy+30,9,L)
    if status:check(89,-81,.8,R if status=='off' else J,status!='off')
    end()
def paper(x,y,z=1,tag='K7',c=J,rot=0,sub='A7'):
    at(x,y,z,rot);panel(-103,-127,206,254,WHT,10)
    r(-103,-127,206,52,c,9);r(-103,-96,206,22,c)
    tx(0,-90,tag,29,B,'b',limit=181)
    tx(0,0,sub,48,I,'b',limit=178)
    for j in range(3):line(-72,37+23*j,67-(j==2)*49,37+23*j,F,6)
    end()
def watch(x,y,z=1,q=.5,word='300 ms',c=C):
    at(x,y,z);dot(3,12,144,I,.08);dot(0,0,142,WHT);dot(0,0,136,I,1,4)
    for j in range(60):
        at(0,0,1,j*6);line(0,-122,0,-112 if j%5==0 else -118,S,2);end()
    arc(0,0,104,104,-90,cl(q)*359.99,c,9)
    at(0,0,1,360*q);line(0,0,0,-90,I,5);end();dot(0,0,9,I)
    r(-79,32,158,49,B,12);tx(0,67,word,32,I,'m',limit=145);end()
def lock(x,y,z=1,open_=False):
    at(x,y,z);r(-46,-88,92,119,I,46,1,17)
    if open_:r(30,-58,36,48,BG)
    r(-78,-25,156,111,L,20);dot(0,15,15,I);line(0,20,0,53,I,13);end()
def mail(x,y,z=1,c=Y,rot=0):
    at(x,y,z,rot);panel(-105,-69,210,138,c,8);path([(-103,66),(-8,-13),(103,66)],L)
    path([(-101,-66),(-12,11),(0,21,12,11),(101,-66)],B);dot(0,11,21,R);star(0,11,.55,B);end()
def node(x,y,kind,z=1,t=0,c=J,data='',sub=''):
    if kind=='phone':phone(x,y,z,data or '确认预订',c,t)
    elif kind=='seat':seat(x,y,z,c,data,sub=='ok')
    elif kind=='person':person(x,y,z,int(data or 0),t)
    elif kind=='tower':server(x,y,z,c,data)
    elif kind=='db':db(x,y,z,c,data)
    elif kind=='lock':lock(x,y,z,data=='open')
    elif kind=='doc':paper(x,y,z,data,c,0,sub)
    elif kind=='mail':mail(x,y,z,c,3*sin(t))
    elif kind=='ticket':ticket(x,y,z,-4+1.4*sin(t),data,sub,'月桂剧场',c)
    elif kind=='watch':watch(x,y,z,t%1,data,c)
    elif kind=='check':check(x,y,z,c,data!='no')
    elif kind=='theatre':theatre(x,y+196*z,z,t,data or '月桂剧场',c)
    elif kind=='num':tx(x,y+54*z,data,int(159*z),c,'n',limit=505)
@lru_cache(maxsize=10)
def base(ch):
    global cv
    prev=cv;ss=sk.Surface(1920,1080);cv=ss.getCanvas()
    grad(0,0,1920,1080,['F9F5EB','F3F4E9','F5F2E9','FBF5E7'][ch%4],'F8F3E9')
    # A paper fibre texture is baked once per chapter.
    rng=random.Random(86+ch)
    for j in range(12500):
        x=rng.randrange(1920);y=rng.randrange(1080);line(x,y,x+rng.random()*2,y+.4,E,1,rng.uniform(.012,.052))
    for x,y,z in [(1831,161,.51),(78,893,.45)]:
        for j in range(3):star(x+25*(j-1),y-j%2*20,z*(1+j%2),Y if j==1 else M)
    im=ss.makeImageSnapshot();cv=prev;return im
def header(s,t):
    cv.drawImage(base(s['ch']),0,0)
    if s['i']==1:return
    x=104
    tx(x,86,'%02d'%s['ch'],41,J,'n','l')
    line(156,57,156,88,K,2)
    tx(182,83,s['name'],28,J,'b','l')
    tx(1813,82,'仓颉微服务开发    /    1.0.6',26,S,'cn','r')
    tx(100,190,s['title'],64,I,'s','l',1580)
    r(104,222,66,6,C,3)
def caption(s,f):
    for a,b,sub in s['subs']:
        if a<=f<b:
            tx(960,1003,sub,45,I,'cn','c',1740);break
def label(x,y,title,sub='',c=I,w=510):
    tx(x,y,title,40,c,'b',limit=w)
    if sub:tx(x,y+52,sub,30,S,'cn',limit=w)
def tag(x,y,msg,c=J,w=560):
    sz=32;width=min(w,ft('b',sz).measureText(msg)+59)
    r(x-width/2,y-36,width,68,c,34)
    tx(x,y+10,msg,sz,WHT,'b',limit=width-39)
def message(s,b,x=960,y=871):
    m=s[b] if isinstance(s,list) else s
    if m:tx(x,y,m,36,J,'b',limit=1650)
def link(x,y,u,v,q,c=J,kind='sheet',name='',bend=0,stop=1):
    dash(x,y,u,v,c,3)
    def resolve(a):return lerp(x,u,a),lerp(y,v,a)+bend*4*a*(1-a)
    if not kind:return
    k=ease((q-.035)/.88)*stop
    a,h=resolve(k)
    for j in range(1,5):
        aa,hh=resolve(cl(k-.031*j))
        dot(aa,hh,6-j,c,.45)
    if kind=='sheet':paper(a,h,.36,name or 'K7',c,8*sin(k*6.28),'A7')
    elif kind=='mail':mail(a,h,.43,L,7*sin(k*6.28))
    elif kind=='tick':check(a,h,.59,c)
    elif kind=='dot':dot(a,h,16,c)
    elif kind=='cross':check(a,h,.62,R,False)
    if name and kind!='sheet':tx(a,h-56,name,27,c,'b')
def scene_open(b,t,p,k,final=False):
    if b<2 and not final or (final and b in (0,4,9)):
        # Street, proscenium and a layered landscape at dusk.
        dot(1420,456,371,'DDEADF')
        dot(1485,389,230,'F8DEAC')
        dot(1572,317,89,'FFF4CB')
        cloud(1158+28*sin(t*.26),252,.64);cloud(1640-25*sin(t*.33),408,.64)
        for j in range(5):
            x=995+j*192;h=[142,194,160,240,138][j]
            r(x,695-h,160,h,'BDD6C6',12)
            for l in range(3):
                for u in range(2):r(x+25+l*45,725-h+u*56,24,37,'E6EDDD',10)
        ov(1383,734,491,106,'D5E6D5')
        for d in (-1,1):
            x=1390+410*d;line(x,742,x,521,E,8)
            for j in range(6):
                leaf(x,713-j*28,1.34+sin(j)*.4,(-1)**j*44+5*sin(t+j),[J,K,E][j%3])
            pot(x-48*d,771,.85,t)
        theatre(1390,759,1.12+.045*ease(t*.27),t)
        for j in range(6):
            a=t*.6+j;star(1140+(j%3)*202+33*sin(a),196+(j%2)*195+16*cos(a),.58+.25*sin(a),Y)
        if not final and b==1:seat(1405,691,1.12*ease(.55+p*2),C)
        if final:ticket(1365,630,.97,-8+4*sin(t*.53),'A7','K7','已留座');check(1552,714,1)
        tx(117,216,'仓 颉  ·  微 服 务 开 发',36,J,'b','l')
        tx(103,415,'最后一个座位' if not final else '答案，在回执里',112,I,'s','l',872)
        tx(119,495,'T H E   L A S T   S E A T',30,S,'m','l')
        line(120,558,742,558,J,2,.38);star(775,558,.75,C)
        if not final:
            tx(118,673,'一张票，怎样只卖一次？' if b==0 else '第一排，七号座。',51,R,'s','l')
            tx(121,768,'CANGJIE    /    1.0.6',27,S,'m','l')
        else:
            tx(118,660,['再按一次，安全吗？','','','','同一份申请，同一张回执。','','','','','在最不巧的时刻，验证承诺。'][b],45,J,'s','l',842)
            tx(118,751,'github.com/SunriseSummer/Microservices',25,S,'m','l')
        return
    if not final:
        tx(112,134,'最后一个座位',62,I,'s','l')
        tx(1809,126,'月桂剧场   /   20:00',30,J,'b','r')
        if b<=4:
            dot(587,549,306,'F7DEBF')
            person(514,547,1.71,0,t)
            m=('确认预订' if b==2 and p<.55 else '等待回执' if b<3 or b==3 and p<.6 else '超时')
            phone(984,545,1.48,m,R if m=='超时' else J,t)
            if b==2:dot(1000,744,31+33*p,C,.62,5)
            if b>2:watch(1495,439,1.05,p if b==3 else 1,'TIME',C)
            if b==4:
                tag(1503,670,'再按一次？',J);tag(1503,787,'再等一等？',R)
            elif b==3:label(1486,714,'没有收到答复')
            else:pot(1456,798,1.73,t)
        elif b==5:
            theatre(949,800,1.14+.18*p,t)
            for side in (-1,1):
                for j in range(8):r(936+side*(120+62*j+602*ease(p)),242,72,590,R if j%2 else C,33)
        else:
            for j,(obj,txt,d,sub) in enumerate([('doc','申请单','K7','A7'),('db','座位簿','1',''),('ticket','回执','A7','K7')]):
                x=395+565*j;z=[1.16,1.15,.86][j]
                u=ease(p*3.3-j*.77) if b==6 else 1
                if u<=0:continue
                node(x,512-32*sin(pi*p+j)*u if b==7 else 514,obj,z*u,t,[N,K,J][j],d,sub)
                label(x,772,txt)
                if b>=8 and j<2:link(x+166,515,x+330,515,p,J,'dot' if j==0 else 'cross')
            if b==9:message('同样的超时，两种不同的事实',b)
    else:
        if b in (1,2,3,5):
            phone(336,552,1,'再确认' if b!=5 else '查单',J,t)
            paper(955,537,1.33,'K7',J,-6+2*sin(t),'A7')
            db(1537,546,1.36,K,'?' if b==5 else '1')
            link(487,515,788,515,p,J,'sheet')
            link(1124,515,1353,515,p,J,'tick' if b!=5 else 'cross')
            message(['','保留操作键','回执仍然有效','相同的座位，相同的键','','回执不可用时，先查单'][b],b)
        else:
            for j,(obj,txt,w) in enumerate([('lock','谁守住规则？',''),('ticket','如何认出重试？','A7'),('db','重启还剩什么？','1')]):
                x=380+j*580;z=1.27 if j!=1 else .75
                node(x,497,obj,z*(1+.13*sin(pi*p)*(j==min(2,b-6))),t,J if j<2 else K,w,'K7')
                label(x,776,txt,c=J if j<=b-6 else S)
def stories(i,b,t,p,k):
    if i==1:return scene_open(b,t,p,k)
    if i==32:return scene_open(b,t,p,k,True)
    if i==2:
        if b==4:
            for j in range(8):
                u=cl(1.36-p*1.7+j*.06)
                dot(392+160*j,553,13+12*u,J if u>.6 else C)
            tx(960,452,'把断点移到回程',67,I,'s')
            arrow(1542,638,1542-1160*ease(p),638,R,6);return
        if b>=8:
            for j in range(2):
                x=510+900*j;phone(x-182,523,.94,'超时',R,t)
                seat(x+165,537,1.15+.08*math.sin(p*pi)*(b==9),C if j else K,'A7',j)
                if b==8:focus(x-182,523,260,417,p,R)
                else:focus(x+165,535,337,320,p,J if j else N)
                label(x,824,['请求没到 · 仍然空着','回执没到 · 已被占用'][j])
            line(960,303,960,820,F,3);return
        phone(300,522,.98,'超时' if b in [3,7] and p>.47 else '等待回执',R,t)
        theatre(935,699,.7,t,'订票窗口')
        seat(1590,553,1.39,K if b<6 else C,'A7',b>=6)
        label(300,826,'小林');label(935,826,'订票入口');label(1590,826,'库存')
        link(452,548,700,548,p,J,'sheet' if b in [0,5] else None)
        link(1168,548,1380,548,p if b in [1,6] else 1,J,'sheet' if b in [1,6] else None,stop=.58 if b==1 else 1)
        if b in (1,2,3) and (b!=1 or p>.58):check(1284,546,.87,R,False)
        if b==7:link(1374,336,468,336,p,C,'mail',stop=.68);check(756,336,.7*ease((p-.45)*3),R,False)
        elif b in [2,3,6]:tag(1560,303,'已占用' if b==6 else '空座',J if b==6 else N)
        return
    if i==3:
        if b<4:
            person(370+155*ease(p) if b==0 else 525,519,1.21,0,t)
            seat(960,498,1.32,C,'A7',b>1)
            person(1525-133*ease(p) if b<=1 else 1392,519,1.21,1,t)
            label(512,799,'小林');label(1392,799,'小陈')
            if b<2:ticket(652,627,.48,-11+6*p);ticket(1260,627,.48,12-6*p,'A7','K8')
            else:
                tag(959,756,'有效预订 ≤ 1',J);check(1211,432,.66,R,False)
                if b==2:ticket(1395-139*ease(p),623,.49,10+15*p,'A7','K8','无效',R)
                else:focus(961,494,408,370,p,J);ticket(503+130*ease(p),630,.5,-11+12*p)
        elif b<7:
            for j in range(2):
                x=570+j*766
                seat(x,561,1.33,C if not j else K,'A7',not j)
                tag(x,318,['周五','周六'][j],J if b==6 or not j else S)
                label(x,812,'周五  ×  A7' if not j else '周六  ×  A7',c=J if b==6 else I)
            if b<6:
                check(961,512,1.13,R,False)
                focus(570 if b==4 else 1336,554,388,368,p,R)
                if b==4:ticket(550+240*ease(p),675,.58,2-7*p,'A7','K7','周五场')
                if b==5:paper(1138+195*ease(p),671,.69,'周六',N,-6+13*p,'A7')
            else:star(961,519,1.5+sin(p*pi),Y);link(788,447,1120,447,p,N,'dot')
        else:
            for j,(kind,txt,d,sub) in enumerate([('doc','排期','节目','加演'),('ticket','渠道','A7','折扣'),('db','库存','1','')]):
                x=380+j*580
                node(x,503,kind,[1.08,.72,1.18][j],t,[N,C,K][j],d,sub)
                label(x,758,txt)
            if b>=8:lock(1660,517,.87+.13*ease(p))
            message(['只有库存有权占座','只有库存有权占座','不变量 · 同场同座，至多一份有效预订'][b-7],b)
        return
    if i==4:
        if b<4:
            panel(267,312,1390,440,'E2EBDD',36)
            for j,(kind,txt) in enumerate([('doc','排期'),('ticket','预订'),('db','库存')]):
                x=526+j*435;z=[.84,.54,.89][j]
                node(x,506,kind,z*(ease(p*4-j) if b==1 else 1),t,[N,C,K][j],['节目','A7','1'][j],['周五','K7',''][j])
                label(x,695,txt)
                if j<2 and b>=2:link(x+142,517,x+282,517,p,J,'dot')
            if b==0:person(228,569,.9,0,t);person(1681,569,.9,1,t)
            message(['两人负责整座剧场','模块分工','同一进程内的函数调用','模块化单体 · 一次部署'][b],b)
        else:
            for j in range(3):
                y=361+j*192
                paper(318,y,.56,'渠道 '+str(j+1),[C,J,N][j],0,'折扣')
                link(404,y,790,536,p,[C,J,N][j],'sheet' if b!=5 else 'cross')
            theatre(961,654,.56,t,'预订');db(1544,526,1.28,K,'1')
            link(1152,538,1372,538,p,J,'cross' if b in [7,9] else 'sheet')
            if b>=6:dash(1260,301,1260,781,R);tx(1262,272,'网络边界',28,R,'b')
            label(954,782,'预订策略');label(1544,782,'座位归属')
            message(['渠道变多','共同改表，发布相互牵制','通过契约申请占座','独立发布，多一次远程调用','收益 · 减少同步协调','成本 · 处理超时、兼容与运维'][b-4],b)
def focus(x,y,w,h,p,c=J):
    # Animated corner marks follow the object referred to by the speaker.
    a=9+16*(1-ease(2*p)) + 4*cos(p*5)
    for i in [-1,1]:
        for j in [-1,1]:
            xx=x+(w/2+a)*i;yy=y+(h/2+a)*j
            stroke([(xx-i*26,yy),(xx,yy),(xx,yy-j*26)],c,4)
def flow(seq,b,p,t,sel=None,colors=(N,J,K),active=None):
    xs=[348,960,1572] if len(seq)==3 else [520,1400]
    for j,(kind,name,tag1,tag2,z) in enumerate(seq):
        x=xs[j];c=colors[j]
        emph=(j==sel)
        scale=1+.073*sin(pi*p) if emph else 1
        if emph:
            ov(x,500,220+20*ease(p),209+18*ease(p),c,.081)
            arc(x,500,233,226,-101,350*ease(p),c,2.5,.50)
        node(x,502-9*sin(pi*p) if emph else 502,kind,z*scale,t,c,tag1,tag2)
        label(x,778,name,c=c if emph else I)
    for j in range(len(xs)-1):
        link(xs[j]+218,505,xs[j+1]-218,505,p,colors[j],active[j] if active and j<len(active) else 'dot')
def contract(i,b,t,p,k):
    if i==5:
        panel(150,304,882,513,WHT,24)
        tx(204,367,'预订申请',33,I,'s','l')
        tx(979,362,'HTTP  /  REQUEST',24,S,'m','r')
        fields=['POST  /book','Idempotency-Key: '+('K8' if b==5 else 'K7'),'X-Seat: A7','Trace ID: '+('T2' if b>=7 else 'T1')]
        selected=[0,0,1,2,2,1,1,3,2,1][b]
        for j,l in enumerate(fields):
            y=437+104*j;line(194,y-38,985,y-38,F,1.9)
            if j==selected:r(193,y-30,786*ease(p*1.5),77,[P,'FBE8CF',P,'DFE9F0'][j],8)
            if b>=min(7,[0,2,3,7][j]):
                tx(221,y+22,l,41,[I,R,J,N][j],'m','l')
            else:dash(220,y+4,624,y+4,F)
        if b<=1:theatre(1431,713,.83,t,'预订窗口');link(1027,467,1212,467,p,J,'sheet')
        if b in [2,3]:ticket(1435,545,.99,-8+7*ease(p));focus(1435+(188 if b==2 else -47),545,108 if b==2 else 155,139,p)
        if b in (4,5,6):
            for j in range(2):
                x=1293+j*309;person(x,451,.75,j if b<6 else 0,t)
                tag(x,710,'K8  /  A7' if j and b==5 else 'K7  /  A7',C if j and b==5 else J)
            focus(1600,710,204,66,p,R if b==5 else J)
        if b>=7:
            for j,(txt,n) in enumerate(zip(['座位','购买意图','调用链'],['A7','K7','T1 → T2'])):
                y=401+j*143;tx(1188,y+23,txt,37,S,'cn','l');tx(1720,y+28,n,47,[J,R,N][j],'b','r')
                line(1195,y+66,1720,y+66,F,2)
            focus(1454,416+143*([2,0,1][b-7]),569,91,p)
        message(['能跨机器传递的约定','动作和路径','一次购买的标识','同一场，开放 A7 和 A8','同座位，两位观众','不同意图，不同键','同一意图，用原键','新请求可以有新的追踪号','资源、意图与通信','重试要重放原来的意图'][b],b)
    elif i==6:
        if b==0:
            ticket(490,552,.92,-6);arrow(793,550,1053,550,J)
            for j in range(2):
                y=393+j*278;check(1355,y,1.13,[J,R][j],j==0);tx(1451,y+18,['成功','失败'][j],46,I,'b','l')
            tx(1180+80*ease(p),576,'?',102,Y,'r');return
        if b<6:
            c=[J,J,R,R,R,N][b];state=['','201','409','409','409','504'][b]
            if b==5:watch(381,527,1.14,p,'300 ms')
            elif b==3 or b==4:ticket(392,544,.89,-7,'A8','K7','座号已更改',R)
            else:seat(372,538,1.46,C,'A7',True)
            link(627,519,875,519,p,c,'sheet' if b<5 else 'cross')
            tx(1110,583,state,174,c,'n')
            tx(1477,506,['','held:A7','taken','key_mismatch','key_mismatch','unknown'][b],39,I,'m',limit=427)
            line(1289,549,1660,549,c,3)
            tx(1477,622,['','占座成功','已被占用','同键不同座','不要重试','结果未知'][b],37,c,'b')
            focus(1110,525,271,187,p,c)
        else:
            for j,(txt,n,c) in enumerate([('成功','201',J),('冲突','409',R),('未知','504',N)]):
                x=[400,1128,1454][j] if b<8 else 390+563*j
                tx(x,535,n,137,c,'n');tx(x,651,txt,42,c,'b')
                if b>=8:tx(x,753,['展示座位','按原因处理','保留原键，查单'][j],33,I)
            if b<8:focus(1296,521,693,337,p,R);tx(1296,759,'都重新购买？',39,R,'b')
            else:focus(1516 if b==8 else 950,532,352,334,p,N if b==8 else R)
        message(['','返回座位信息','让用户换座','检查键与请求内容','修正申请再提交','暂时无法判断结果','真假值丢掉了未知状态','误把未知当失败，可能重复购买','让结果未知有自己的处理流程','每个结果都对应一个行动'][b],b)
    elif i==7:
        if b<4:
            for j,name in enumerate(['Main.cj','Kit.cj','Ledger.cj']):
                y=375+j*162;paper(310,y,.56,'仓颉',J,0,'CJ');tx(421,y+15,name,32,I,'m','l')
                link(644,y,848,541,p if b>=2 else 0,J,'dot')
            server(976,533,.84,J);label(976,730,'cjc 1.0.6')
            link(1115,548,1358,548,p if b>=2 else .1,C,'sheet')
            paper(1521,533,1.01,'theatre',N,4,'程序')
            if b in (1,3):tag(988,317,'stdx 1.0.6.1',N)
            message(['三个源文件','额外安装 stdx','编译、导入和链接','编译找声明，运行找动态库'][b],b)
        else:
            paper(350,536,1.08,'theatre',N,-4,'程序')
            for j in range(2):
                y=383+j*322
                if j==1 and b<6:continue
                cc=J if j else (S if b>=7 else K)
                link(508,536,940,y,p,cc,'sheet' if b<7 else ('cross' if j==0 else 'dot'))
                server(1097,y,.86,cc,'off' if b>=7 and j==0 else 'ok')
                tx(1319,y-14,['库存进程','订票进程'][j],39,I,'b','l')
                tx(1321,y+49,['127.0.0.1:8101','127.0.0.1:8100'][j],30,cc,'m','l')
                if (b in [4,5,7] and not j) or (b>=6 and b!=7 and j):focus(1097,y,264,211,p)
            message(['启动库存角色','库存  /  8101','再启动订票角色','进程隔离 · 停库存，入口仍在','入口存活不保证请求完成','存活与就绪是两个问题'][b-4],b)
    elif i==8:
        if b<2:
            flow([('doc','调用者','业务','输入',1.1),('tower','库函数','','',1.1),('doc','返回值','结果','输出',1.1)],b,p,t,b,(N,J,C),['sheet','tick']);message(['调用方决定何时执行','调用函数，取回结果'][b],b)
        elif b<6:
            if b==2:paper(366,515,1.15,'/book',J,-5,'闭包')
            else:phone(366,512,.98,'提交预订',J,t)
            panel(757,332,457,367)
            tx(986,415,'路由表',39,J,'s')
            for j,z in enumerate(['/book','/hold']):r(813,465+j*97,344,72,P if j==0 else BG,9);tx(983,516+j*97,z,39,I,'m')
            server(1580,522,1.04,N)
            link(525,514,740,514,p,J,'sheet' if b<5 else 'dot')
            link(1220,514,1427,514,p,N,'tick' if b>=4 else None)
            label(1580,746,'业务函数')
            message(['先注册处理函数','请求到达','框架查表，执行回调','控制反转 · 框架决定何时调用你'][b-2],b)
        else:
            flow([('tower','网络协议','','',1.08),('doc','框架适配层','Kit.cj','校验',1.14),('seat','领域规则','A7','ok',1.15)],b,p,t,[1,1,0,2][b-6],(N,J,C),['sheet','tick'])
            message(['统一校验与响应','对照 NaiveToolkit · 校验、日志和依赖注入','跟随一次真实请求选择组件','换掉协议，业务规则仍能独立检验'][b-6],b)
# The left-hand window always displays the actual program, including its line numbers.
CODE={
9:('Main',[(50,50),(51,51),(51,51),(52,53),(54,54),(55,55),(54,56),(57,57),(54,55),(51,51)],
['启动订票进程','创建一个共享客户端','同一目标，连接上限 40','本机 8100 端口','登记 /book','捕获外层 client','已注册，未被调用','第一份申请到达','换一份申请','第二次仍复用客户端']),
10:('Kit',[(20,21),(21,21),(25,27),(23,26),(25,25),(25,25),(31,33),(35,35),(37,37),(20,21)],
['把动作当参数','两段文本，一个开关','故障开关只用于实验','从请求头取值','没有提供操作键','缺失时补空串','校验不通过','传入业务参数','把答复写回网络','类型决定接口边界']),
11:('Kit',[(28,28),(29,30),(25,25),(31,33),(32,32),(32,32),(32,32),(31,32),(35,35),(37,37)],
['错误的请求方法','只允许 POST','漏填操作键','拒绝无效请求','两个座位请求头','两行，两个值','歧义可能导致错座','只接收一个合法值','进入业务函数','同时验证状态变化']),
12:('Main',[(5,6),(7,8),(9,10),(9,9),(9,10),(12,12),(12,12),(15,15),(24,25),(25,25)],
['入口也能成为客户端','下游路径 /hold','哪个字段不能变？','换键就像发起新申请','原键通过两跳网络','读取等待 300 毫秒','还有排队和建连','发送后独立执行','一边超时，一边写完','结果未知']),
14:('Ledger',[(19,20),(21,21),(27,33),(21,21),(21,21),(25,25),(25,25),(22,22),(22,23),(19,19)],
['沿着同一段函数走三遍','第一次，查无此键','新占用，保存回执','第二次，命中旧记录','拆出座位和结果','原样返回','幂等 · 一次效果','第三次，改了座位','拒绝复用原键','实际业务需要账户隔离']),
31:('exercise',[(33,36),(37,38),(39,39),(41,41),(12,14),(19,19),(43,44),(43,44),(19,20),(18,23)],
['小陈买票后退票','小林接手同一座位','旧取消再次到达','新预订还在吗？','分配新编号','核对持有人','同一个人买回原座位','身份相同，编号已变','拒绝旧取消','检查和释放一起完成'])}
@lru_cache(None)
def source(name):
    return Path('../lab/'+('' if name=='exercise' else 'src/')+name+'.cj').read_text().splitlines()
def codeview(i,b,p):
    name,spans,calls=CODE[i];rows=source(name);lo,hi=spans[b]
    if i==9:st,en=50,58
    elif i==10:st,en=(20,27) if b<6 or b==9 else (31,38)
    elif i==11:st,en=(25,33) if b<=7 else (31,38)
    elif i==12:st,en=(5,13) if b<7 else (14,22) if b==7 else (21,29)
    elif i==14:st,en=(27,35) if b==2 else (19,26)
    elif i==31:st,en=(33,41) if b<=3 else (9,16) if b==4 else (38,45) if b in (6,7) else (17,25)
    assert st<=lo<=hi<=en
    snippet=rows[st-1:en]
    indent=min(len(j)-len(j.lstrip()) for j in snippet if j.strip())
    panel(87,290,1184,580,WHT,25)
    tx(144,357,name+'.cj',33,J,'m','l')
    tx(1215,357,'cjc 1.0.6',25,S,'m','r')
    line(131,386,1226,386,F,2)
    prev=spans[max(0,b-1)];prev=prev if st<=prev[0]<=prev[1]<=en else (lo,hi)
    top=lerp(prev[0],lo,ease(p*3.3));bot=lerp(prev[1],hi,ease(p*3.3))
    step=49;y=444+(9-len(snippet))*step/2;yy=y+step*(top-st)-35
    r(110,yy,1136,(bot-top+1)*step,P,6);r(110,yy,7,(bot-top+1)*step,J,4)
    for j,row in enumerate(snippet):
        ss=row[indent:];sz=min(32,int(1028/(.61*max(1,len(ss)))))
        t=y+j*step
        tx(175,t,st+j,23,S,'m','r')
        xx=202
        for word in re.findall(r'"[^"]*"|[A-Za-z_]\w*|\d+|\s+|.',ss):
            c=R if word[0]=='"' or word.isdigit() else J if word in ('if','let','while','return','else','var','func','synchronized','true','false','catch') else N if word[0].isupper() else I
            tx(xx,t,word,sz,c,'m','l');xx+=ft('m',sz).measureText(word)
    yline=y+(lo-st)*step+9
    length=ft('m',min(32,int(1028/(.61*max(1,len(snippet[lo-st][indent:])))))).measureText(snippet[lo-st][indent:])
    line(201,yline,201+length*ease(p*1.54),yline,C,2.8,.67)
    return calls[b]
def editor(i,b,t,p,k):
    m=codeview(i,b,p);x=1559
    # Right-hand runtime illustrations use the arguments and results associated with the current line.
    ov(x,541,241,224,'DFEADD')
    tx(x,852,m,34,J,'b',limit=533)
    if i==9:
        if b in (0,1,2,3,9):
            server(x,521,1.08,J,'ok' if b in (1,9) else '')
            if b==2:
                for j in range(40):dot(x-159+35*(j%10),658+(j//10)*23,7,K if j<=40*p else WHT)
            elif b==3:tag(x,706,'127.0.0.1:8100',J)
            elif b==9:link(1361,375,1741,375,p,N,'dot');tag(x,708,'client × 1',N)
            else:paper(x+113-88*ease(p),431,.55,'启动' if b==0 else 'client',C,-8,'01')
        elif b in (4,5,6):
            paper(x,516,1.18,'/book',N,-5+5*k,'闭包')
            if b==5:server(x+118-78*p,605,.55+.1*p,J)
            elif b==6:tag(x,715,'调用次数  0',N)
            else:check(x+101,611,.78*ease(1.5*p))
        else:
            paper(x-80+151*ease(p),532,.96,'K7' if b==7 else 'K8',J if b==7 else C,-11+20*p,'A7' if b==7 else 'A8')
            tag(x,723,'调用次数  '+str(b-6),J)
    elif i in (10,11):
        if i==10 and b in (0,1,2,7,9):
            for j,lab in enumerate(['String','String','Bool']):
                xx=x+(j-1)*154;yy=425-26*sin(pi*p+j*.5)
                val=['K7','A7','false'][j] if b in (2,7) else lab
                r(xx-67,yy-38,134,75,[N,J,C][j],12)
                tx(xx,yy+10,val,29,WHT,'m')
                arrow(xx,yy+48,x+(j-1)*35,587,I,2)
            tag(x,653,'Reply',J)
        elif i==10:
            no=b in (4,5,6)
            paper(x,512,1.21,'操作键',R if no else J,-5+5*k,['K7','缺失','""','400','K7','201'][b-3])
            if b in [6,8]:check(x+141,626,.88*ease(p*1.8),R if no else J,not no)
            else:focus(x,494,195,87,p,R if no else J)
        else:
            if b in (4,5,6,7):
                for j in range(2):
                    if b==7 and j==1:continue
                    xx=x+(-99+j*198 if b<7 else 0)
                    paper(xx,511,.83,'X-Seat',J if j==0 else R,(j*2-1)*8,['A7','A8'][j])
                check(x,655,.77*ease(1.9*p),J if b==7 else R,b==7)
            elif b<4:
                paper(x,500,1.12,['GET','405','空键','400'][b],R,-7+7*k,['/book','POST','""','无效'][b]);check(x+96,594,.87*ease(2*p),R,False)
            else:seat(x,521,1.18,C,'A7',p>.43 or b==9)
            tag(x,737,'业务调用  '+('1' if b>=8 else '0'),J if b>=8 else N)
    elif i==12:
        if b<5:
            tx(x,368,'/book',31,I,'m')
            dash(x,399,x,642,J)
            paper(x,460+126*ease(p),.84,'K8' if b==3 else 'K7',R if b==3 else N,-9+17*p,'A7')
            tag(x,723,'/hold',J)
            if b in (3,4):check(x+129,556,.78,R if b==3 else J,b==4)
        elif b<8:
            watch(x,515,1.14,p,str(round(300*p))+' ms')
            if b==6:tag(x,728,'排队 ＋ 建连 ＋ 读取',N)
            if b==7:link(1354,704,1764,704,p,J,'sheet')
        else:
            seat(x,463,.96,C,'A7',True)
            tag(x,673,'504   unknown',R)
            check(x-177+70*ease(p),624,.7,R,False)
    elif i==14:
        if b in (0,1,3,4,7):
            paper(x,508,1.04,'K7',R if b==7 else J,-6+8*k,'A8' if b==7 else 'A7')
            tag(x,714,{0:'申请 01',1:'无记录',3:'命中 K7',4:'A7  /  201',7:'A8 ≠ A7'}[b],R if b==7 else J)
            if b==4:focus(x,492,191,86,p)
        elif b==9:person(x,503,1.12,0,t);lock(x+123,624,.8*ease(p*2))
        else:
            ticket(x,507,.78,-8+8*ease(p),'A7','K7','原始回执')
            check(x+115,577,.88*ease(p*2),R if b==8 else J,b!=8)
            tag(x,704,'409  /  A8 仍空着' if b==8 else '201  /  占用 1',R if b==8 else J)
    else:
        label1=['小陈  R01','小林  R02','旧请求  R01','小林  R02','R01 → R02','校验持有人','小林  R03','同人，不同编号','R02 ≠ R03','新票仍然有效'][b]
        if b in (0,1,2,3,6,7,8):
            ticket(x,467,.82,-9+8*ease(p),'A7',['R01','R02','R02','R02','','','R03','R03','R03'][b],'小陈' if not b else '小林')
            if b in (0,2,7,8):check(x+92,555,.85*ease(2*p),R,False)
        elif b==5:person(x,466,.94,0,t);check(x+107,546,.71*ease(2*p))
        elif b==9:seat(x,494,1.1,C,'A7',True);lock(x-127,569,.65)
        else:tx(x,553,'0'+('1' if p<.45 else '2'),160,J,'n')
        tag(x,708,label1,R if b in (2,8) else J)
def books(x,y,w,title,rows,c,sel,p):
    panel(x,y,w,396,WHT,19)
    r(x,y,w,79,c,17);r(x,y+59,w,20,c)
    tx(x+37,y+55,title,34,WHT,'b','l')
    for j in range(3):
        yy=y+131+93*j
        line(x+24,yy+46,x+w-24,yy+46,F,1.8)
        if j==sel:r(x+22,yy-37,(w-44)*ease(p*1.7),75,P,8)
        if j<len(rows):
            a,d=rows[j]
            tx(x+42,yy+13,a,33,I,'b','l',w*.40)
            tx(x+w-38,yy+13,d,32,c,'b','r',w*.46)
def strips(x,y,labels,idx,p):
    for j,l in enumerate(labels):
        xx=x+j*(1420/(len(labels)-1));c=J if j<=idx else S
        if j:
            line(xx-1420/(len(labels)-1),y,xx,y,F,4)
            if j<=idx:line(xx-1420/(len(labels)-1),y,xx-1420/(len(labels)-1)*(1-(ease(p*1.45) if j==idx else 1)),y,K,5)
        dot(xx,y,14,B);dot(xx,y,13,c,1,3)
        if j<=idx:dot(xx,y,7,c)
        tx(xx,y+62,l,31,c,'b')
def dots32(x,y,b,p,mode):
    for j in range(32):
        xx=x+(j%8)*85; yy=y+(j//8)*89
        q=ease((p*1.37-(j%8)*.06)*1.3)
        if mode=='queue':xx-=95*(1-q)
        if mode=='new':yy+=80*(1-q)
        color={'queue':N,'ask':Y,'same':J,'new':C,'win':J if j==13 else R,'err':J if j<23 else R}[mode]
        dot(xx,yy,32,color,.12)
        dot(xx,yy,26,color,.99,2)
        if mode in ['win','err','same']:
            ok=color==J
            check(xx,yy,.46*q,color,ok)
        else:
            dot(xx,yy,8+7*q,color)
def failure(i,b,t,p,k):
    if i==13:
        if b<=4:
            phone(310,530,1.1,'确认预订' if b<2 else '超时' if b==2 else '再问一次',R if b==2 else J,t)
            n='已占用' if b>1 or b==1 and p>.5 else '空闲'
            books(726,324,593,'座位表',[('A7',n),('A8','空闲')],J,0,p)
            if b!=2:link(474,517,685,517,p,J,'sheet')
            else:link(700,519,475,519,p,R,'cross')
            seat(1602,540,1.1,C if n=='已占用' else K,'A7',n=='已占用')
            if b==4:tx(1607,361,'?',106,R,'r')
        else:
            books(175,300,649,'座位表',[('A7','已占用'),('A8','空闲')],J,0 if b==8 else -1,p)
            rows=[('操作键','K7')]
            if b>=6:rows+=[('申请座位','A7'),('原始答复','201')]
            books(1095,300,648,'回执簿',rows,N,[0,1,0,2,2][b-5],p)
            link(846,495,1073,495,p,J,'sheet' if b<=6 else 'tick')
            if b==7:ticket(1350,694,.55,-5,'A7','K7')
        message(['现在的状态','A7 加入已占集合','成功回执未送达','占用仍然存在','刚才订到票的是谁？','按操作键建立索引','把请求内容和结果一起保存','凭原键找回原答复','当前可用性与历史结果','状态回答现在，回执回答上一次'][b],b)
    if i==15:
        if b==0:
            flow([('doc','线程甲','甲','K7',1.04),('lock','能否去掉锁？','open','',1.38),('doc','线程乙','乙','K7',1.04)],b,p,t,1,(K,J,N),['sheet','sheet']);return
        steps=[(0,'查询','未命中'),(1,'查询','未命中'),(0,'加入 A7','成功'),(1,'加入 A7','失败'),(0,'写回执','201'),(1,'写回执','409')]
        safe=b>=7
        if safe:steps=[(0,'查询','未命中'),(0,'加入 A7','成功'),(0,'写回执','201'),(1,'查询','已命中'),(1,'重放','201')]
        limit=[0,0,1,2,4,6,6,3,5,5][b]
        if b==4:limit=3 if p<.45 else 4
        if b==5:limit=5 if p<.45 else 6
        if b==8 and p<.45:limit=4
        for j,y in enumerate([423,644]):
            person(201,y-12,.53,j,t)
            tx(309,y+12,'甲乙'[j],38,J if not j else R,'b')
            arrow(392,y,1736,y,F,4)
        if safe:
            r(420,309,775,431,K,18,.08);r(420,309,775,431,J,18,.7,3)
            tag(822,303,'同一临界区',J)
        for n,(thread,action,out) in enumerate(steps[:limit]):
            xx=524+n*(258 if safe else 222);y=[423,644][thread]
            a=ease(2.3*p) if n==limit-1 and b in (2,3,7,9) else 1
            at(xx,y, .78+.22*a)
            panel(-97,-63,194,126,WHT,13)
            tx(0,-9,action,27,S,'b');tx(0,38,out,33,R if out in ('409','失败') else J,'b');end()
            if n==limit-1:focus(xx,y,195,127,p,J if safe else C)
        if b in (1,2,3,4):tag(965,292,'相同的申请   K7  /  A7',N)
        if b in (5,6):tag(960,309,'回执  201  →  409' if limit==6 else '回执  201',R)
        message(['','让两条相同的请求交错执行','甲查不到，切换到乙','乙也查不到，甲先占座','一次成功，一次冲突','失败回执覆盖了成功回执','单步安全不能推出整段安全','锁住整段决策','乙等甲完成，再读取回执','两次答复都是 201，占座只有一次'][b],b)
    if i==16:
        if b<5:
            locked=b in [1,2]
            r(566,328,810,390,P,29)
            focus(970,520,812,395,p,R if locked else J)
            lock(969,331,.77,not locked)
            for j in [0,1]:
                x=[269,1655][j]
                seat(x,531,.98,[C,K][j],'A7' if not j else 'A8',j==0 or b>=3)
                link(x+(152 if j==0 else -152),535,670 if j==0 else 1262,535,p,J if not j or not locked else R,'sheet' if not j or not locked else 'cross',name=['K7','K8'][j] if not locked else '')
            if locked:watch(963,550,.87,p,str(round(900*p))+' ms')
            elif b>=3:
                paper(813,546,.77,'K7',J,-4,'201');paper(1105,546,.77,'K8',N,5,'201')
                watch(1463,318,.44,p,'900')
            else:tx(965,552,'查回执 → 占座 → 记结果',45,J,'s')
            message(['让决策受同一把锁保护','锁内等待 · 900 ms','A8 被无关的 A7 拖住','释放锁后再延迟回包','把慢操作移出临界区'][b],b)
        else:
            for j in range(2):
                x=308+j*899
                server(x,523,.86,[J,N][j]);lock(x+68,410,.57)
                seat(x+392,531,1.03,C,'A7',b>=7)
                link(x+132,527,x+258,527,p,J,'sheet' if b<7 else 'tick')
                label(x+174,746,'库存副本 '+str(j+1),'本地内存')
                if b>=7:tag(x+291,326,'201',R)
            dash(952,292,952,805,S)
            message(['两个独立进程','两把锁，互相看不见','两个成功，一个座位','裁决必须覆盖所有写入者','跨进程共享唯一约束'][b-5],b)
    if i==17:
        x0=480;u=1.37
        for j,v in enumerate([0,300,600,900]):
            x=x0+v*u;dash(x,366,x,755,F);tx(x,333,str(v)+' ms',29,S,'m')
        for j,(lab,y) in enumerate([('订票入口',454),('库存进程',677)]):
            tx(188,y+12,lab,39,I,'s','l');line(x0,y,1721,y,F,4)
        times=[0,0,0,70,284,307,408,507,711,900,900]
        now=lerp(times[b],times[b+1],ease(p*1.95 if b==8 else p));x=x0+u*now
        if b<2:
            for j,y in enumerate((454,677)):
                c=[N,J][j]
                q=ease((p-j*.38)*1.64) if b==0 else ease(p)
                if b==0:
                    line(x0,y,x0+1233*q,y,c,6,.68)
                    dot(x0+1233*q,y,11,c)
                else:
                    endx=x0+[411,1233][j]*q
                    line(x0,y,endx,y,c,7,.65)
                    r(endx-48,y+26,96,43,c,10)
                    tx(endx,y+58,str(round([300,900][j]*q)),28,WHT,'m')
        if b>=1:
            arrow(x0,454,x0+48,677,N,4)
            line(x0,454,min(x0+411,x),454,N,8)
            if b>=2:line(x0+48,677,max(x0+49,x),677,J,8);dot(x,677,12,J)
        if 2<=b<=8:
            r(x-65,253,130,44,J,14)
            tx(x,285,str(round(now))+' ms',27,WHT,'m')
            line(x,347,x,684,J,2,.39)
        if b>=2:check(545,675,.58);tx(556,755,'已占座',29,J,'b')
        if now>=300:
            check(x0+411,454,.6,R,False);tx(919,437,'504',39,R,'m','l')
        if b in (5,6):
            watch(1532,554,.58,p,'?' if b==5 else '1',K)
        if b==9:
            focus(564,685,188,157,p,J)
            focus(945,451,190,99,p,R)
        if b>=5:
            tx(1061,594,'库存计数',30,S,'b')
            tx(1189,603,'?' if b==5 else '1',64,J,'n')
        if b>=7:
            v=ease((now-507)/95)
            arrow(1175,456,lerp(1175,1305,v),lerp(456,676,v),N,3)
            if now>=602:
                h=ease((now-602)/109)
                arrow(1305,676,lerp(1305,1454,h),lerp(676,456,h),J,4)
                if now>680:tag(1471,445,'201  /  A7')
        if b>=8:
            dash(1712,675,1622,454,R)
            if b==8 and p>.52:link(1712,675,1622,454,(p-.52)*2.15,R,'mail')
            if b==9 or p>.91:check(1622,457,.67,R,False)
        message(['实测顺序示意 · 等待与回包分离','时间向右推进','先记账，再释放锁','库存故意慢回包','入口先超时','现在已占用多少座位？','独立查询得到 1','重试命中回执','最初的回包已经迟到','答复丢失不等于事务回滚'][b],b)
    if i in (18,19):
        if i==18 or b<=3:
            mode=(['queue','ask','ask','same','same' if p<.66 else 'new','new','new','win','win','win'][b] if i==18 else 'err')
            dots32(207,417,b,p,mode)
            for j in range(4):link(844,417+j*89,1067,553,(p+.13*j)%1,J if i==18 else R,'dot')
            if i==18:
                seat(1215,548,1.02,C,'A7' if b<=4 else 'A8',b<=4 or b>=7)
                tx(1587,523,['32','32','?','32','32','32','1','1','1','1'][b],122,J,'n')
                tx(1587,596,['份原申请','个线程','份成功答复','份成功答复','次成功','个新键','份新占用','人成功','人成功','人成功'][b],34,I,'b')
                if b>=7:tx(1587,669,'31 人冲突',33,R,'b')
                tag(569,305,'相同的 K7' if b<=4 else '32 个不同的操作键',N)
                message(['复制同一份申请','在屏障处集合，再一起放行','先猜成功响应的数量','每一份都命中原回执','实测 · 32 份 201，库存计数 1','第二轮 · 换键争 A8','一次新增占座','实测 · 1 份 201，31 份 409','重放与竞争，需要两种实验','一起验证响应和最终状态'][b],b)
            else:
                tx(1198,564,'23',123,J,'n');tx(1563,564,'9',123,R,'n')
                tx(1198,650,'成功',34,J,'b');tx(1563,650,'网关错误',34,R,'b')
                if b>0:tag(1547,358,'502',R)
                if b==2:tag(1192,358,'409 ？',N)
                if b==3:tx(959,304,'HttpException',32,I,'m')
                message(['旧配置下的一轮实测','从 502 开始，缩小范围','业务冲突应返回 409','排查转发路径捕获的异常'][b],b)
        else:
            if b==4:tx(966,323,'Too many connections to the same server!',39,R,'m')
            server(321,569,.98,N);db(1568,574,1.18,K)
            link(472,556,689,556,p,N,'cross' if b==7 else 'sheet')
            link(1224,556,1401,556,p,J,'dot' if b!=7 else None)
            for j in range(40):
                x=744+j%10*48;y=445+(j//10)*78
                lit=j<10 if b<8 else j<10+30*ease(p*1.65) or b==9
                r(x-16,y-27,32,57,J if lit else F,12)
                if lit:dot(x,y-13+26*((p+j*.14)%1),6,L)
            if b>=5:tx(959,362,'10' if b<8 else '40',64,J,'n')
            message(['同一目标连接过多','默认上限 · 10','连接可以归还并复用','部分请求没能借到连接','本机设为 40，连续通过 20 轮','十个副本 × 每个 40 条 = 400 条'][b-4],b)
    if i==20:
        if b<6:
            entries=[('校验',80,N),('首次读取',300,J),('退让',60,C),('可用',260,E),('回包',100,R)]
            x=192
            for j in range(9):
                xx=x+j*192;line(xx,480,xx,675,F,2);tx(xx,724,str(100*j),29,S,'m')
            tx(201,400,'剩余时间',39,I,'s','l')
            tvals=[800,800,420,320,260,260,260];num=round(lerp(tvals[b],tvals[b+1],ease(p)))
            tx(1705,407,str(num)+' ms',81,J,'n','r')
            r(192,526,1536,105,P,12);r(192,526,1536-num*1.92,105,K,12,.36)
            for j,(lab,v,c) in enumerate(entries):
                l=v*1.92
                if (b>=1 and j<2) or (b>=2 and j==4) or (b>=3 and j==2) or (b>=4 and j==3):
                    r(x+2,495,l-4,157,c,8)
                    tx(x+l/2,560,lab,29,WHT,'b');tx(x+l/2,616,v,35,WHT,'m')
                x+=l
            if b==0:
                mark=192+1536*ease(p)
                line(192,579,mark,579,J,7);dot(mark,579,17,J)
            if b==4:
                mark=1037+576*ease(p)
                line(1037,462,mark,462,I,6);dot(mark,462,12,I if mark<=1536 else R)
                tx(1287,435,'再试至少 300 ms',31,I,'b')
                if mark>1536:line(1536,462,mark,462,R,9)
            if b==5:
                tx(540,401,'入口',29,N,'b');tx(1282,401,'下游',29,J,'b')
                link(637,387,1183,387,p,J,'sheet','260')
            message(['示例 · 入口到回包共 800 毫秒','先扣 80 和 300','再为回包留 100','随机退让 60','只剩 260，低于所需的 300','把剩余预算传给下一跳'][b],b)
        else:
            for j,(x,n,lab) in enumerate(zip([277,684,1090,1560],[1,3,9,27],['点击','手机','网关','库存'])):
                tx(x,295,str(n)+'  '+lab,32,J if j<3 else R,'b')
                for u in range(n):
                    y=563+(u-(n-1)/2)*min(130,430/max(1,n-1));c=[N,J,Y,R][j]
                    if j:
                        last=[277,684,1090][j-1];py=563+(u//3-(n/3-1)/2)*min(130,430/max(1,n/3-1))
                        line(last,py,x,y,c,2,.55)
                        if b<8 or u==0:dot(lerp(last,x,(p*1.6-j*.37)%1),lerp(py,y,(p*1.6-j*.37)%1),6,c)
                    dot(x,y,[19,14,10,6.7][j],c)
            message(['每一层最多尝试三次','3 × 3 × 3 = 27','一层重试，限制次数，退避并加抖动','短暂故障？允许重放？剩余时间够吗？'][b-6],b)
def clouds(i,b,t,p,k):
    if i==21:
        if b<2:
            server(330,534,1.32,S if b==0 and p>.55 else J,'off' if b==0 and p>.55 else 'ok')
            link(545,556,791,556,p,J,'cross' if not b else 'sheet')
            for j in range(2):
                seat(1090+431*j,510,1.11,K if b else C,['A7','A8'][j],not b)
            label(330,777,'停止进程' if not b else '重新启动')
            tag(1301,743,'进程内座位计数   '+('0' if b else '2'),J if b else R)
        elif b<6:
            for j in range(2):
                server(293,389+296*j,.81,[J,N][j])
                link(435,389+296*j,781,543,p,[J,N][j],'sheet' if b<4 else ('tick' if j==0 else 'cross'))
            db(959,531,1.12,K,'1' if b>3 else '')
            seat(1515,545,1.16,C,'A7',b>=4)
            if b>=3:tag(1281,309,'唯一约束   场次 × 座位',J)
            if b==5:tag(1011,730,'用户 × 操作类型 × 操作键',N)
        else:
            books(141,315,661,'有效占座',[('周五 · A7','小林' if b<9 else '可再售'),('周五 · A8','空闲')],J,0,p)
            books(1108,315,663,'操作记录',[('K7','已占座')]+([('K9','已退票')] if b>=8 else []),N,1 if b>=8 else 0,p)
            link(826,516,1086,516,p,J,'cross' if b==7 else 'tick')
            if b==7:check(1453,440,.93*ease(1.6*p),R,False)
            else:tag(957,757,'同一事务',J)
        message(['内存随进程消失','重启后计数归零','持久状态由数据库保存','两个实例同时争 A7','只有一份有效占用能提交','两个约束，分别守住资源和意图','取得资格 → 占座 → 写回执 → 提交','只写座位，重试就没法认领','历史记录与有效占用分开','释放有效占用，保留操作历史'][b],b)
    elif i==22:
        if b<4:
            flow([('seat','预订','A7','ok' if b!=3 else '',1.1),('db','数据库','0' if b==3 else '1','',1.05),('mail','邮件','','',1.28)],b,p,t,[0,1,2,1][b],(C,K,Y),['tick' if b!=3 else 'cross','mail' if b in (0,3) else 'cross'])
            if b in (1,2):tag(1278,333,'断电',R)
        else:
            written=(b>=5 and not (b==7 and p>.43))
            rows1=[('A7','已占用')] if written else []
            rows2=[('K7','待投递')] if b in [5,6,8,9] else []
            books(137,310,665,'占座记录',rows1,J,0 if written else -1,p)
            books(1116,310,665,'待发事件',rows2,N,0 if rows2 else -1,p)
            if b>=5:focus(955,504,1674,432,p,R if b==7 else J)
            if b==4:mail(1486-532*ease(p),562-95*sin(p*pi),.78,Y,-9+9*ease(p))
            if b==5 or b==6:link(334,636,1464,636,p,N,'dot')
            if b==7:check(948,489,1.25*ease(p*2),R,False);tag(959,686,'回滚   0  /  0',R)
            elif b==8:check(958,528,1.15*ease(2*p));tag(959,685,'提交   1  /  1')
            elif b!=4:mail(955 if b<9 else 953+660*ease(p),512 if b<9 else 527+140*sin(pi*p),.86,Y,-7+14*p)
        message(['一张票，一封通知','故障窗口 · 数据已提交，消息没发','没有留下待发记录','先发消息也可能错报成功','把待办事项持久化','共同提交，或者共同回滚','独立实验 · SQLite 发送端','实测 · 两张表均为 0 行','实测 · 重开数据库，各有 1 行','事务发件箱 · 提交后独立投递'][b],b)
    elif i==23:
        if b<4 or b>=8:
            flow([('db','发件箱','1','',1.06),('mail','稳定的事件编号' if b>=3 else '转发程序','','',1.18),('tower','消费者' if b<8 else '短信平台','','',1.17)],b,p,t,[0,1,2,1,0,1,2,2,2,1][b],(K,Y,J),['dot','mail'])
            if b==1:link(1572,329,354,329,p,R,'cross',stop=.73)
            elif b==2:tag(962,319,'第 2 次投递',R)
            elif b>=3:tag(964,329,'事件编号  K7',J)
        else:
            books(157,310,648,'收件箱',[('事件编号','K7')],J,0,p)
            mail(1067,539,.86,Y,-10+20*p)
            link(912,543,799,543,p,J,'tick' if b<6 else 'cross')
            db(1512,526,1.38,K,'0' if b==4 or (b==5 and p<.37) else '1')
            label(1507,775,'业务计数')
            if b>=6:tag(984,338,'K7 已登记',R)
        message(['第一次投递','结果已生效，确认尚未写回','恢复后重复投递','两次都携带同一个编号','先登记事件编号','登记和业务更新一起提交','重复事件跳过更新','实测 · 2 次投递，1 次生效','数据库之外，需另行保护','外部平台也需要幂等或查单'][b],b)
    elif i==24:
        if b<=3:
            seat(313,509,1.11,C,'A7',b!=2)
            watch(895,514,1.12,p,'05:00',C)
            link(499,531,722,531,p,J,'sheet')
            link(1060,531,1284,531,p,J,'tick' if b!=2 else 'cross')
            if b==1 or b==3:ticket(1539,522,.82,-6+7*p,'A7','R01','出票')
            else:seat(1546,512,1.12,K if b==2 else C,'A7')
            strips(244,736,['临时占座','确认付款','释放' if b==2 else '出票'],min(b,2),p)
        else:
            person(320,494,1.13,0,t);person(1577,494,1.13,1,t)
            label(319,758,'小林','R01');label(1577,758,'小陈','R02')
            seat(962,551,1.41,K if b==4 else C,'A7',b>4)
            if b==4:watch(955,321,.52,p,'00:00')
            if b==5:link(1413,553,1165,553,p,J,'sheet',name='R02')
            if b in (6,7):link(486,545,762,545,p,R,'sheet',name='R01');check(766,545,.81*ease(2*p),R,False)
            if b>=8:link(761,556,465,556,p,J,'mail');tag(575,363,'退款  R01')
            if b>4:tag(962,298,'持有人  R02',J)
        message(['','在有效期内付款','支付失败，释放临时占用','Saga · 本地事务与补偿','先过期，还是先付款？','R01 已过期，R02 生效','R01 的付款通知迟到','保留小陈的有效预订','退款失败也要留记录','补偿影响自己的业务，不能抹去后来的交易'][b],b)
    if i>=25:operations(i,b,t,p,k)
def operations(i,b,t,p,k):
    if i==25:
        if b<5:
            x1=475;x2=1440
            for j,x in enumerate([x1,x2]):
                r(x-310,336,620,414,[P,'E3E9EA'][j],40)
                server(x,507,.95,[J,N][j],'ok')
                label(x,683,['订票','库存'][j],(['127.0.0.1 : 8100','127.0.0.1 : 8101'] if b==0 else ['127.0.0.1','10.0.0.7' if b<4 else '10.0.0.9'])[j])
            if b==4:tx(951,426,'10.0.0.7',33,R,'m')
            if b==1 or b==2:
                arc(x1,498,213,186,-148,331*ease(p),R,5)
                phi=(-148+331*ease(p))*pi/180
                paper(x1+213*cos(phi),498+186*sin(phi),.37,'请求',R,10,'A7')
            else:link(620,490,1284,490,p,J,'cross' if b==4 else 'sheet',stop=.57 if b==4 else 1)
        else:
            server(300,524,1.02,J)
            paper(912,545,1.05,'服务名',N,-3+6*p,'库存')
            link(480,537,766,537,p,J,'sheet')
            for j in range(3):
                y=333+195*j
                live=(j!=2 or b>=6) and (j!=0 or b<7)
                server(1516,y,.68,K if live else S,'ok' if live else 'off')
                tx(1642,y+13,'就绪' if live else '移出',30,J if live else S,'b','l')
                if live:link(1059,542,1392,y,(p+.19*j)%1,J,'sheet' if j==1 else 'dot')
                else:dash(1059,542,1392,y,S)
            label(298,750,'订票');label(907,761,'稳定名称')
            if b>=8:lock(1254,307,.7+.14*sin(pi*p))
        message(['两个进程共享一台主机','容器采用独立的网络空间','回环地址指向调用方自己','实例地址只能暂时解决问题','新实例使用新地址','给库存配置稳定的服务名','平台动态维护可用实例','新连接发往可用后端','服务发现只解决寻址','数据约束仍要覆盖全部实例'][b],b)
    elif i==26:
        if b<=2:
            for j,(txt,c) in enumerate(zip(['启动','就绪','存活'],[N,J,C])):
                x=363+604*j
                arc(x,489,165,165,135,270,F,12)
                arc(x,489,165,165,135,270*(1 if j<b else ease(p) if j==b else 0),c,12)
                server(x,481,.74,c)
                label(x,706,txt+'探针',['初始化是否完成','还能接新流量吗','需要重启吗'][j],c)
            message(['初始化期间先不接单','先通过启动检查','接流量和重启是两种动作'][b],b)
        else:
            for j in range(3):
                y=346+176*j
                down=b in (4,5) and p>j*.23 or b in (7,8) and j==0
                server(530,y,.63,S if down else J,'off' if down else 'ok')
                if b==8 and not j:
                    arc(533,346,123,93,-50,354*p,C,7)
                    if p>.72:check(633,348,.48,J)
                link(685,y,1339,528,cl(p*1.25-.11*j),C if b<=5 else J,'cross' if down else 'sheet' if b<6 else 'dot')
                if b>=6 and j!=0:tag(291,y,'限流' if b==6 else '接单',J)
            db(1510,525,1.16,K);watch(1647,398,.58,p,'...',C)
            if b==5:
                for j in range(7):
                    y=324+64*j;dot(742+570*((p*1.6+.13*j)%1),y,11,C)
            if b==9:focus(1510,515,353,310,p,N)
            message(['共同依赖变慢','误判后，副本相继重启','重连压力继续上升','先限制工作量，控制等待','从可用名单移出故障实例','只有重启能修复时才重启','选择会让故障减轻的动作'][b-3],b)
    elif i==27:
        x0=445;q=2.70
        for j in range(7):
            x=x0+j*80*q;dash(x,355,x,827,F);tx(x,319,str(j*80)+' ms',28,S,'m')
        bars=[('入口',0,480,N),('库存',80,340,J),('数据库',127,250,C),('并行查询',55,135,Y)]
        for j,(name,st,w,c) in enumerate(bars):
            if b<j or (j==3 and b<7):continue
            y=391+j*121
            a=ease(p*1.45) if b==j or b==7 and j==3 else 1
            tx(152,y+28,name,35,I,'b','l')
            if j==3 and b>=8:w=w*(1-.5*(ease(p) if b==8 else 1))
            r(x0+st*q,y-26,w*a*q,79,c,12)
            if a>.47:tx(x0+(st+w*.5)*q,y+26,('%g ms'%w if w==int(w) else f'{w:.1f} ms'),34,WHT if j!=3 else I,'m',limit=w*q-12)
        if 3<=b<7:
            st,endp=[(0,480),(127,377),(80,420),(0,480)][b-3]
            x=x0+q*lerp(st,endp,ease(p));line(x,346,x,711,I,3,.8);dot(x,346,8)
            if b>=5:
                for u,v in [(0,80),(420,480)]:line(x0+u*q,457,x0+v*q,457,R,6)
            if b==6:
                for u,v in [(80,127),(377,420)]:line(x0+u*q,579,x0+v*q,579,R,6)
        if b>=7:line(x0+480*q,357,x0+480*q,820,R,5);dot(x0+480*q,371+409*ease(p),10,C)
        message(['示例追踪 · 端到端耗时 480 ms','上下文把调用关联起来','库存 340 ms，内部数据库 250 ms','直接相加得到 1070 ms，重复统计了什么？','数据库这一段已包含在库存调用里','库存调用包含在入口时间里','入口其余 140 ms  ＋  库存其余 90 ms  ＋  数据库 250 ms','并行分支在主路径之前完成','并行分支耗时减半，终点仍是 480 ms','优化决定完成时间的关键路径'][b],b)
    elif i==28:
        if b<6:
            if b<=2:
                phone(342,544,1.02,'确认结果' if b==2 else '等待回执',J,t)
                link(511,513,773,513,p,J,'sheet')
                watch(958,529,1.12,p,str(int(800*p))+' ms')
                link(1157,513,1408,513,p,N,'tick' if b>=1 else 'cross')
                server(1576,514,1.12,J,'ok')
                label(344,811,'顾客');label(1572,811,'服务')
            else:
                ticket(409,537,1,-6+7*p,'A7','K7','确已售罄' if b==3 else '返回成功',J if b==3 else R)
                db(1521,544,1.31,K,'1' if b==3 else '0')
                link(709,544,1308,544,p,J,'sheet')
                check(966,392,1.13*ease(1.8*p),J if b==3 else R,b==3)
                label(966,766,'正确且及时' if b==3 else '成功回执与库存不符',c=J if b==3 else R)
        else:
            x=527
            arc(x,528,208,208,135,270,F,23)
            arc(x,528,208,208,135,269.73*(ease(1.4*p) if b==6 else 1),J,23)
            tx(x,578,'99.9%',134,J,'n');tx(x,741,'三十天内的目标',35,I,'b')
            for j in range(100):
                xx=1050+j%20*35;yy=445+(j//20)*52
                v=100*ease(p) if b==7 else 1 if b==8 else 73*ease(p) if b==9 else 0
                dot(xx,yy,12.1,F if b==6 else (C if j<v and b>=8 else J if b>=8 or j<v else F))
            tx(1385,367,'100,000 × 0.1%',47,I,'m')
            tx(1385,765,['十万次请求','预算 100 次','一次请求，只计一次','预算正在快速消耗'][b-6],37,J if b<9 else R,'b')
            if b==8:focus(1050,445,31,31,p,R)
        message(['在线不等于办得成','从顾客的结果倒推指标','及时  ＋  正确  ＋  明确','确实售罄，及时答复也达标','错误的成功同样要扣预算','用库存核对回执','合规请求作为分母','错误预算 · 最多 100 次','避免重复计数','消耗过快，暂停高风险变更'][b],b)
    elif i==29:
        for j,(name,val,c) in enumerate(zip(['旧座号','排号','位置'],['A7','A','7'],[N,J,C])):
            x=389+j*559
            visible=(j==0 and b not in (2,8,9)) or (j>0 and b>=4)
            empty=j>0 and b<5
            if b==0 and j>0:visible=p>.2*j;empty=False
            if b==2 and j and p>.45:visible=True
            if j==0 and b in (2,8,9):continue
            if not visible:dash(x-139,592,x+139,592,F);tx(x,545,'?',104,S,'r')
            else:
                z=.82+.27*ease(p*1.6) if (b==4 and j or b==0) else 1.05
                paper(x,543,z,name,c,0,'空' if empty else val)
                if b==6:check(x+77,662,.76*ease(cl(p*1.8-j*.2)))
            if j in [0,1] and b>=4:link(x+143,544,x+404,544,p,c,'dot' if b<8 else None)
        if b==1:
            focus(389 if p<.5 else 1228,546,280 if p<.5 else 850,335,(p*2)%1,N)
            tag(386 if p<.5 else 1230,297,'先改表？' if p<.5 else '先改读取逻辑？',N)
        if b==2:check(397,544,1.1*ease(p*2),R,False)
        if b==3:
            for u,name,c in [(0,'旧进程',N),(1,'新进程',J)]:
                x=665+u*558
                y=694+66*ease(p*1.7-u*.66)
                tag(x,y,name,c)
            line(778,758,778+335*ease(p),758,K,6)
        if b==2:tag(955,313,'旧读者找不到字段，新读者找不到值',R)
        elif b in (3,4,5,6,7):tag(955,315,'新旧版本共存' if b<=5 else '核对并切换读取',J)
        if b==7:focus(389 if p>.6 else 1507,543,266,315,p)
        if b==8:check(396,521,1.23*ease(1.5*p),R,False)
        if b==9:
            paper(389,543,1.05,'接口',N,0,'A7')
            tag(946,313,'兼容旧请求',N);check(1136,312,.8*ease(p*1.6))
            link(515,538,804,538,p,J,'sheet','A7')
        message(['一个字段改为两个字段','先改哪边？','两种直接替换都可能失败','过渡期必须允许新旧并存','扩展 · 添加可选字段','迁移 · 兼容读写','补齐旧数据，核对两份表示','观察旧字段的使用量','收缩 · 确认可以安全移除','旧客户端的契约也是迁移约束'][b],b)
    elif i==30:
        for j in range(100):
            x=151+j%20*31;y=386+j//20*68
            dot(x,y,11.6,(C if j>=95 else J) if b or j<=p*118 else F)
            if b==7 and j>=95:star(x,y,1.1,Y)
        tx(448,769,'20,000 次请求',38,I,'b')
        for j,(lab,n,v,c) in enumerate([('旧版','38 / 19,000',.2,J),('新版','20 / 1,000',2.0,R),('总体','58 / 20,000',.29,N)]):
            if b<j+1:continue
            y=382+j*177
            tx(862,y,lab,33,c,'b','l')
            tx(990,y,n,34,I,'m','l')
            tx(1757,y,('%.2f'%v).rstrip('0').rstrip('.')+'%',49,c,'m','r',229)
            r(862,y+27,881,45,F,8,.56)
            r(862,y+27,v*438*(ease(p*1.65) if b==j+1 else 1),45,c,8)
            if b in [4,5,6,8,9] and j==[2,1,1,1,0,1][b-4]:focus(1307,y+12,931,141,p,c)
        if b in [5,6]:tag(1406,280,'10 倍',R)
        if b>=7:focus(692,657,147,48,p,C)
        message(['95% 与 5% 的流量分配','旧版 · 千分之二','新版 · 百分之二','两个分组共 58 次超时','整体 0.29%','新版超时比例是旧版的 10 倍','暂停放量，进一步核对原因','热门场次可能干扰比较','按场次、时段分组，再看追踪','回滚后仍需对账'][b],b)
