"""Procedural art direction for The Last Seat. Coordinates in the 1920×1080 film frame."""
import skia as sk, math, random, re, os
from pathlib import Path
from functools import lru_cache
W,H=1920,1080
INK='091822';DEEP='06121C';GOLD='F2C780';BEIGE='FAECD5';WHITE='F1F6EE'
MINT='71E1C3';PINE='206B6A';TEAL='133D43';RED='FF927C';BLUE='9CBEEB';DIM='93AFB4';GRID='34505A';PAPER='F9E7C4'
CJK='/usr/share/fonts/opentype/noto/'
ART=os.environ.get('ART_FONTS','fonts')+'/'
faces={}
for key,file,index in [('cn',CJK+'NotoSansCJK-Regular.ttc',2),('bold',CJK+'NotoSansCJK-Bold.ttc',2),('serif',CJK+'NotoSerifCJK-Bold.ttc',2),('mono',ART+'dm-mono/DMMono_400Regular.ttf',0),('rom',ART+'cormorant-garamond/CormorantGaramond_700Bold.ttf',0),('num',ART+'barlow-condensed/BarlowCondensed_400Regular.ttf',0)]:
    faces[key]=sk.Typeface.MakeFromFile(file,index)
    if not faces[key]:raise RuntimeError('Missing '+file)
@lru_cache(maxsize=512)
def font(style,size):
    f=sk.Font(faces[style],size);f.setSubpixel(True);f.setEdging(sk.Font.Edging.kAntiAlias);return f
def col(c,a=1):return (int(min(1,max(0,a))*255)<<24)+int(c,16)
def paint(c,a=1,w=0):
    p=sk.Paint(Color=col(c,a),AntiAlias=True)
    if w:p.setStyle(sk.Paint.kStroke_Style);p.setStrokeWidth(w);p.setStrokeCap(sk.Paint.kRound_Cap)
    return p
def text(x,y,s,sz=32,c=WHITE,style='cn',align='left',a=1,maxw=0):
    if a<.005:return
    s=str(s);f=font(style,sz);l=f.measureText(s)
    if maxw and l>maxw:
        f=font(style,int(sz*maxw/l));l=f.measureText(s)
    if align=='center':x-=l/2
    if align=='right':x-=l
    cv.drawString(s,x,y,f,paint(c,a))
def center(x,y,s,sz=32,c=WHITE,style='cn',**kw):text(x,y,s,sz,c,style,'center',**kw)
def line(x,y,u,v,c=GRID,w=2,a=1):cv.drawLine(x,y,u,v,paint(c,a,w))
def rect(x,y,w,h,c=GRID,r=0,a=1,lw=0):
    if w<=0 or h<=0:return
    cv.drawRoundRect(sk.Rect.MakeXYWH(x,y,w,h),r,r,paint(c,a,lw))
def dot(x,y,r,c=GOLD,a=1,w=0):cv.drawCircle(x,y,r,paint(c,a,w))
def oval(x,y,w,h,c=GOLD,a=1,lw=0):cv.drawOval(sk.Rect.MakeXYWH(x-w,y-h,w*2,h*2),paint(c,a,lw))
def poly(pts,c=GOLD,a=1,lw=0,close=True):
    path=sk.Path();path.moveTo(*pts[0])
    for pt in pts[1:]:path.lineTo(*pt)
    if close:path.close()
    cv.drawPath(path,paint(c,a,lw))
def diamond(x,y,r=7,c=GOLD,a=1):poly([(x,y-r),(x+r,y),(x,y+r),(x-r,y)],c,a)
def glow(x,y,r,c,a):
    p=sk.Paint(AntiAlias=True);p.setShader(sk.GradientShader.MakeRadial((x,y),r,[col(c,a),col(c,0)]));cv.drawCircle(x,y,r,p)
def grad(x,y,w,h,c1,c2,a=1):
    p=sk.Paint();p.setShader(sk.GradientShader.MakeLinear([(x,y),(x,y+h)],[col(c1,a),col(c2,a)]));cv.drawRect(sk.Rect.MakeXYWH(x,y,w,h),p)
def arc(x,y,r,a,d,c=GOLD,w=2,alpha=1):cv.drawArc(sk.Rect.MakeLTRB(x-r,y-r,x+r,y+r),a,d,False,paint(c,alpha,w))
def clamp(a):return max(0,min(1,a))
def ease(a):
    a=clamp(a);return a*a*(3-2*a)
def mix(a,b,t):return a+(b-a)*t
def arrow(x,y,u,v,c=GOLD,w=2,a=1):
    line(x,y,u,v,c,w,a);theta=math.atan2(v-y,u-x)
    for da in (-.5,.5):line(u,v,u-14*math.cos(theta+da),v-14*math.sin(theta+da),c,w,a)
def dashed(x,y,u,v,c=GRID,w=2):
    n=max(1,int(math.hypot(u-x,v-y)/20))
    for i in range(n):line(mix(x,u,i/n),mix(y,v,i/n),mix(x,u,(i+.5)/n),mix(y,v,(i+.5)/n),c,w)
def pulse(x,y,u,v,t,c=MINT):
    k=ease(t%1)
    for j in range(6):
        p=clamp(k-j*.019)
        dot(mix(x,u,p),mix(y,v,p),7-j*.8,c,1-j*.16)
def local(x,y,z=1,deg=0):cv.save();cv.translate(x,y);cv.scale(z,z);cv.rotate(deg)
def pop():cv.restore()
def badge(x,y,scale=1,c=GOLD):
    local(x,y,scale)
    for j in range(-3,4):
        h=32-abs(j)*6
        line(j*7,-h*.6,j*7,h*.65,c,3)
    poly([(-27,8),(0,30),(27,8)],c,1,2,False);diamond(0,-27,4,c);pop()
@lru_cache(maxsize=5)
def background(ch):
    global cv
    prev=cv;surf=sk.Surface(W,H);cv=surf.getCanvas()
    grad(0,0,W,H,'0D2430',DEEP)
    glow(1450,390,880,'186665',.21);glow(170,650,620,'17374F',.25)
    rng=random.Random(ch)
    for i in range(540):
        x,y=rng.randrange(W),rng.randrange(935)
        dot(x,y,rng.choice([.7,.8,1.1,1.5]),PAPER,rng.uniform(.04,.19))
    for side in (0,1):
        local(W*side,0)
        if side:cv.scale(-1,1)
        for j in range(5):
            line(22+j*9,0,22+j*9,855-j*42,GOLD,1,.1-j*.012)
            line(22+j*9,855-j*42,0,890-j*42,GOLD,1,.1)
        pop()
    grad(0,877,1920,56,'0A1C25','07141D',.48)
    rect(0,933,W,147,'07141D')
    img=surf.makeImageSnapshot();cv=prev;return img
def seat(x,y,z=1,c=PINE,hot=False,label=''):
    local(x,y,z)
    if hot:glow(0,-20,114,c,.14)
    oval(0,39,53,9,'02090F',.6)
    for i in (-1,1):rect(i*28-5,14,10,23,'486064',2)
    rect(-43,-54,86,76,'081620',17)
    rect(-40,-54,80,72,c,17,.95)
    rect(-35,-50,70,65,WHITE,15,.25,1.5)
    for j in (-1,0,1):line(j*18,-39,j*18,-6,DEEP,1.4,.18)
    rect(-42,-4,84,27,DEEP,8)
    rect(-40,-6,80,22,c,8)
    line(-32,-1,32,-1,WHITE,1.7,.35)
    for i in (-1,1):
        rect(i*45-5,-11,10,30,INK,4)
        rect(i*45-5,-12,10,13,GOLD if hot else '63797B',4)
    if label:center(0,-19,label,22,INK if hot else WHITE,'mono')
    pop()
def ticket(x,y,z,angle,seatno='A7',key='K7',tag='夜场  /  20:00',fill=PAPER):
    local(x,y,z,angle)
    rect(-310,-129,632,274,'020809',14,.53);rect(-318,-140,636,274,fill,12)
    rect(-301,-124,602,242,'88653D',5,.78,1.8)
    for side in (-1,1):dot(119,137*side,15,INK)
    dashed(119,-118,119,115,'876C4D')
    badge(-255,-78,.85,TEAL);text(-216,-66,'月 桂 剧 场',26,TEAL,'bold')
    text(-274,24,seatno,89,INK,'rom');text(-274,83,tag,25,TEAL,'bold')
    for j in range(25):rect(153+j*4.8,-92,1.5+(j*13%3),101,INK)
    center(214,60,key,37,TEAL,'mono');center(214,92,'操作凭据',18,TEAL,'cn')
    pop()
def tower(x,y,z=1,c=MINT,kind=0):
    local(x,y,z)
    oval(0,93,162,30,'04101A',.55)
    for k in (0,1,2):
        dx=100-k*13
        yy=73-k*55
        poly([(-dx,yy),(0,yy+39),(dx,yy),(dx,yy-33),(0,yy-66),(-dx,yy-33)],INK)
        poly([(-dx,yy-33),(0,yy+6),(0,yy+39),(-dx,yy)],c,.42)
        poly([(0,yy+6),(dx,yy-33),(dx,yy),(0,yy+39)],c,.18)
        poly([(-dx,yy-33),(0,yy-71),(dx,yy-33),(0,yy+6)],c,.65)
        line(-dx,yy-33,0,yy+6,c,1.9);line(0,yy+6,dx,yy-33,c,1.9)
        for j in range(3):dot(17+j*10,yy+15-j*4.7,2.4,c)
    if kind:
        for i in range(3):
            rect(-45,-133-16*i,90,17,INK)
            rect(-45,-133-16*i,90,17,c,0,.4)
            oval(0,-116-16*i,45,13,c,.92,2)
            oval(0,-133-16*i,45,13,c)
    pop()
def phone(x,y,z=1,c=GOLD):
    local(x,y,z);rect(-59,-101,118,205,DEEP,17);rect(-59,-101,118,205,c,17,.9,3)
    rect(-48,-82,96,158,TEAL,5);badge(0,-15,1.15,c);line(-10,89,10,89,c,4);pop()
def servericon(x,y,c=MINT,z=1):
    local(x,y,z)
    for j in range(3):
        rect(-94,-76+j*56,188,45,INK,8);rect(-94,-76+j*56,188,45,c,8,1,2.6)
        for m in range(3):dot(-74+m*13,-54+j*56,3,c)
        line(37,-54+j*56,74,-54+j*56,c,3)
    pop()
def page(x,y,c=MINT,z=1,check=False):
    local(x,y,z)
    poly([(-59,-75),(32,-75),(59,-45),(59,75),(-59,75)],INK)
    poly([(-59,-75),(32,-75),(59,-45),(59,75),(-59,75)],c,1,3)
    poly([(32,-75),(32,-45),(59,-45)],c,1,2,False)
    for k in range(3):line(-35,-25+k*22,29-k*8,-25+k*22,c,3)
    if check:dot(40,51,28,c);poly([(25,49),(36,60),(54,40)],INK,1,5,False)
    pop()
def db(x,y,c=MINT,z=1):
    local(x,y,z)
    for j in range(3):
        y0=32-j*48
        rect(-85,y0,170,45,INK);oval(0,y0+45,85,21,INK)
        rect(-85,y0,170,45,c,0,.16);oval(0,y0+45,85,21,c,.16)
        oval(0,y0+45,85,21,c,1,3)
        for k in (-1,1):line(k*85,y0,k*85,y0+45,c,3)
    oval(0,-64,85,21,INK);oval(0,-64,85,21,c,.6);oval(0,-64,85,21,c,1,3);pop()
def seal(x,y,c=MINT,z=1,ok=True):
    local(x,y,z);dot(0,0,64,c,.12);dot(0,0,64,c,1,3)
    if ok:poly([(-29,-1),(-8,19),(31,-22)],c,1,8,False)
    else:line(-20,-20,20,20,c,6);line(-20,20,20,-20,c,6)
    pop()
def titleframe(s,f):
    i=s['i'];ch=s['ch'];t=f/24
    cv.drawImage(background(ch),0,0)
    badge(120,70,.72)
    text(166,82,'仓颉微服务开发',28,BEIGE,'serif')
    line(404,70,454,70,GOLD,1.6,.55)
    text(476,78,'CANGJIE   /   MICROSERVICES',21,DIM,'mono')
    text(1788,81,f'{ch:02d}    {s["name"]}',27,GOLD,'bold','right')
    line(112,119,1808,119,GRID,1.5)
    if i not in (1,40):
        dy=(1-ease(t/.78))*26
        text(124,229+dy,s['title'],69,WHITE,'serif',maxw=1280)
        text(1794,222+dy,s['en'],24,GOLD,'mono','right')
    line(112,917,1808,917,GRID,1.5)
    for n in range(8):
        x=112+n*213
        line(x,917,x+202,917,GOLD if n<ch-1 else GRID,3,.75)
        if n==ch-1:line(x,917,x+202*chapter_fraction(i,f/s['frames']),917,GOLD,3.7)
    for a,b,tx in s['subs']:
        if a<=f<b:
            center(960,1011,tx,43,WHITE,'cn',maxw=1660);break
def note(msg,c=BEIGE):
    center(960,856,msg,35,c,'cn',maxw=1580)
def marquee(s,b,t,p,k):
    end=s['i']==40
    rect(934,148,815,722,'081621',380,.65)
    for r in [342,354,371]:
        arc(1342,524,r,145,250,GOLD,1.6,.46)
    for j in range(-27,28):
        ang=j*math.pi/43
        a=(math.sin(2*t+j*.63)+2)/3
        dot(1342+360*math.sin(ang),524-360*math.cos(ang),2.8,GOLD,a*.75)
    for i in range(3):
        u=1342+(i-1)*160
        poly([(u-3,211+abs(i-1)*37),(u+3,211+abs(i-1)*37),(u+180,654),(u-180,654)],GOLD,.038)
    for row in range(4):
        cnt=5+row
        for j in range(cnt):
            x=1342+(j-(cnt-1)/2)*(93+row*9)
            y=453+row*89-abs(j-(cnt-1)/2)**2*3
            focus=(j==2 and row==0)
            seat(x,y,(.76+row*.094)*(.85+.15*ease((t-row*.1)/.65)),GOLD if focus else ('236566' if row%2 else '225359'),focus,'A7' if focus else '')
    glow(1342,433,148,GOLD,.13+.04*math.sin(t*1.3))
    if end or b>=2:
        y=545+8*math.sin(t*.77)+(0 if end or b>2 else 310*(1-k))
        ticket(1337,y,1.06,-8+2*math.cos(t*.5))
        if end:seal(1630,y+113,MINT,.8)
    text(134,294,'THE LAST SEAT    /    CANGJIE  1.0.6',26,GOLD,'mono')
    text(122,455,'再按一次确认' if end else '最后一个座位',108,BEIGE,'serif')
    text(138,555,'有凭据，才能找回结果' if end else '仓颉微服务开发',50,WHITE,'cn')
    line(142,628,795,628,GOLD,1.5,.45);diamond(808,628)
    line1=(['结果待确认','同一个键 · 同一张回执','谁对这条规则负责？','让故障成为一道测试'] if end else ['月桂剧场    /    20:00 开票','等待超时，请重试','再点一次，会重复购买吗？','从一次超时到可靠交付'])[b]
    if not end and b==0:
        arc(164,712,17,220*t,246,MINT,4)
    else:diamond(164,712,10,RED if b==1 and not end else MINT)
    text(202,726,line1,39,MINT if end or b!=1 else RED,'cn')
    if end and b>0:text(140,811,'github.com/SunriseSummer/Microservices',26,DIM,'mono')
def triplet(s,b,t,p,k):
    i=s['i'];tags=s['tags'];colors=[GOLD,BLUE,MINT]
    y=506;xs=[395,960,1525]
    names={2:['观众','订票服务','库存服务'],3:tags,4:['各渠道入口','预订服务','库存服务'],6:tags,10:['扩展库','框架适配层','领域对象'],11:['编译器','扩展库','可执行文件'],29:['转发程序','消费者','业务计数'],31:['订票服务','稳定服务名','库存副本'],33:['用户身份','资源授权','库存权限']}[i]
    labels={2:['CLIENT','BOOKING','INVENTORY'],3:['SCHEDULE','BOOKING','INVENTORY'],4:['CHANNELS','BOOKING','INVENTORY'],6:['CLIENT','127.0.0.1:8100','127.0.0.1:8101'],10:tags,11:tags,29:['outbox','inbox','tally'],31:['booking','inventory','replicas'],33:['WHO','WHICH BOOKING','HOLD ONLY']}[i]
    if i==3:
        rect(155,281,1610,495,MINT,25,.6,2)
        center(960,332,'一个进程   /   一次部署',28,MINT)
    for j,x in enumerate(xs):
        c=colors[j]
        if j==min(2,b) or i in (2,6):glow(x,y,213,c,.09)
        z=(.86+.14*ease((t-.12*j)/.65))
        if j==0 and i in (2,4,6,33):phone(x,y,z,c)
        elif j==2 and i in (2,3,4,6,10,33):tower(x,y+15,z,c,1)
        elif i==11 and j==2:
            for m in range(2):servericon(x+(-1)**m*110,y,c,.74)
        elif i==29:
            if j==0:page(x,y,c,z*1.1,True)
            if j==1:db(x,y,c,z)
            if j==2:center(x,y+48,'1' if b>0 else '0',152,c,'num')
        elif i==31 and j==2:
            for h in range(3):servericon(x,y-85+h*86,RED if b==1 and h==2 else MINT,.45)
        elif i==33 and j==1:seal(x,y,c,1.3)
        elif i==3 and j==0 or i==10 and j==1:page(x,y,c,z*1.18,True)
        else:tower(x,y+15,z,c)
        center(x,692,names[j],42,WHITE,'serif');center(x,745,labels[j],26,c,'mono')
    for j in range(2):
        start=xs[j]+168;dest=xs[j+1]-168
        if i==3:continue
        if i==11 and j==0:
            center(682,523,'+',66,DIM,'mono');continue
        arrow(start,y-12,dest,y-12,GRID,3)
        if i==2 and b==1 and j==1:seal((start+dest)/2,y-12,RED,.49,False)
        else:pulse(start,y-12,dest,y-12,t/3-j*.5,colors[j])
        if i in (2,6):
            arrow(dest,y+48,start,y+48,GRID,2)
            if i==2 and b==2 and j==1:seal((start+dest)/2,y+48,RED,.48,False)
            elif i==6:pulse(dest,y+48,start,y+48,t/3+j*.5,MINT)
            center((start+dest)/2,y-53,['/book','/hold'][j],27,BEIGE,'mono')
    notes={2:['两条不同的路径','请求没到 · 座位仍空着','回执没到 · 座位已占用','超时只说明等待结束，结果仍需确认'],3:['把相关的变化放在一起','在进程内调用函数','只有库存模块可以改座位','会员提前选座，规则放在哪里？'],4:['十个渠道，一份库存','复制可写数据会制造冲突','库存服务拥有唯一裁决权','独立部署的代价是远程调用'],6:['一份程序，两种角色','地址确定主机，端口区分服务','两跳请求，共用一个操作标识','本机回环地址仅用于实验'],10:['控制反转 · 等请求触发回调','协议处理 → 参数校验 → 业务动作','NaiveToolkit 提供依赖注入、日志和健康检查等组件','只有领域对象负责决定能否占座'],11:['把三个源文件编成一个程序','编译时找包，运行时找动态库','同一个可执行文件，分别启动两个角色','停掉库存，订票入口仍可响应'],29:['发送后崩溃，标记尚未更新','同一事件编号只登记一次','实测 · 投递 2 次，计数增加 1 次','外部副作用仍需对方支持幂等或查单'],31:['容器是实例的运行环境','实例地址可能改变','按稳定名称访问就绪副本','先迁移配置，再考虑扩容'],33:['谁在请求？','他有权读取这笔预订吗？','只授予必需的操作权限','上线前移除故障开关，日志排除敏感字段']}
    note(notes[i][b])
def hall(s,b,t,p,k):
    for row in range(4):
        count=10+row
        for j in range(count):
            x=960+(j-(count-1)/2)*(115+row*3.8)
            y=393+row*118-(j-(count-1)/2)**2*1.2
            hot=row==0 and j in ([6] if b!=2 else [6,7])
            seat(x,y,.94+row*.08,GOLD if hot else '23575A',hot,('A'+str(j+1)) if hot else '')
    for h in range(3):line(492,277+h*6,1428,277+h*6,GOLD,1,.65)
    note(['同一场次 × 同一座位，至多一份有效预订','周五 A7 与周六 A7 是两份库存','实验范围 · 单场，仅开放 A7 和 A8','核对实际占用，不能只数成功响应'][b])
def slip(s,b,t,p,k):
    i=s['i']
    if i==7:
        ticket(505,544,1.07,-8+1.4*math.sin(t*.48))
        x=957
        for j,(a,d) in enumerate(zip(s['tags'],['提交预订','这一次购买的标识','想要的座位'])):
            y=355+j*164
            line(x,y-50,1730,y-50,GRID,1.5)
            text(x,y+20,a,42,[GOLD,MINT,BLUE][j],'mono')
            text(x,y+74,d,29,WHITE)
            if j==[0,1,2,1][b]:diamond(x-36,y+5,10)
        note(['方法和路径说明要办什么事','两个请求头携带必要信息','同一座位，可以有不同的申请','同一笔购买的重试，必须带回原键'][b]);return
    if i==8:
        for j,(a,r,m) in enumerate(zip(['201','409','504'],['held:A7','taken / key_mismatch','unknown'],['出示预订回执','换座位，或核对申请','保留操作键，继续确认'])):
            x=391+j*573;c=[MINT,GOLD,RED][j]
            a1=1 if j<=b else .26
            arc(x,466,154,133,275,c,2,a1*.6);arc(x,466,143,135,270,c,5,a1*.3)
            if j==b:arc(x,466,154,t*40,54,c,5)
            center(x,513,a,135,c,'num',a=a1)
            center(x,645,r,32,WHITE,'mono',a=a1)
            center(x,724,m,31,c,a=a1)
        note(['预订成功','业务冲突，进一步区分原因','下游超时，结果未知','失败与未知需要不同的处理路径'][b]);return
    if i==9:
        for j,(a,d) in enumerate(zip(s['tags'],['解析请求，写回响应','核对资格，申请占座','判断是否允许占用'])):
            c=[BLUE,GOLD,MINT][j];y=375+j*157
            x=216+90*j
            poly([(x,y),(x+95,y-55),(x+865-j*139,y-55),(x+770-j*139,y)],c,.54)
            poly([(x,y),(x+770-j*139,y),(x+770-j*139,y+57),(x,y+57)],c,.18)
            poly([(x+770-j*139,y),(x+865-j*139,y-55),(x+865-j*139,y),(x+770-j*139,y+57)],c,.32)
            center(x+(770-j*139)/2,y+41,a,32,WHITE,'bold')
            line(1108-j*48,y,1210,y,c,1.6);diamond(1210,y,6,c)
            text(1250,y+13,d,34,c if b>=j else DIM)
        note(['换成自助售票机，哪一层要改？','网络协议停在最外层','业务步骤与占座规则分开','断开网络后，核心规则还能单独测试吗？'][b])
@lru_cache(None)
def src(name):return Path('../lab/src/'+name+'.cj').read_text().splitlines()
def tokens(x,y,s,sz):
    for tk in re.findall(r'"[^"]*"|[A-Za-z_]\w*|\d+|\s+|.',s):
        c=BEIGE if tk[0]=='"' else GOLD if tk.isdigit() else MINT if tk in ('if','else','let','var','func','class','private','return','synchronized','true','false') else BLUE if tk[0].isupper() else WHITE
        text(x,y,tk,sz,c,'mono');x+=font('mono',sz).measureText(tk)
def editor(s,b,t,p,k):
    i=s['i'];name,m,n=s['tags'][0].split(':');m=int(m);n=int(n)
    rows=src(name)[m-1:n]
    calls={
    12:[(51,51,'Client','连接池上限 40'),(52,53,'127.0.0.1','仅监听本机'),(54,56,'/book','注册闭包'),(57,57,'serve()','进入服务循环')],
    13:[(20,21,'→ Reply','把函数当作参数'),(25,27,'K7  /  A7','申请内容与故障开关'),(25,26,'??  ""','处理缺失字段'),(25,26,'""','交给校验逻辑')],
    14:[(28,30,'405','请求方法不符'),(31,33,'400','拒绝无效输入'),(31,32,'1 × key','拒绝重复的请求头'),(35,38,'Reply','调用业务，写回响应')],
    15:[(6,10,'/hold','转到库存服务'),(9,10,'K7 → K7','重试时保持原键'),(12,12,'300 ms','等待下游读取'),(15,15,'send','开始远程调用')],
    16:[(16,17,'2','座位表与回执簿'),(16,16,'A7','有没有人占用？'),(17,17,'K7 → A7','原来的答复是什么？'),(20,20,'Mutex','同一把锁保护决策')],
    17:[(21,21,'K7','按操作标识查找'),(25,25,'201','命中后重放原结果'),(22,24,'409','同键却换了座位'),(21,21,'user + key','生产还需身份隔离')],
    18:[(27,27,'add','本次是否首次加入？'),(28,33,'201 / 409','成功与冲突都记账'),(33,34,'race','并发覆盖的风险'),(27,34,'1','一个完整的临界区')],
    19:[(38,41,'900 ms','写入之后再延迟'),(38,38,'A7','锁已释放，回执可查'),(39,41,'A8','别让其他座位排队'),(38,42,'900 ms','等待时持有什么？')]}
    lo,hi,val,desc=calls[i][b]
    oldlo,oldhi,*_=calls[i][max(0,b-1)]
    a=mix(oldlo,lo,k);z=mix(oldhi,hi,k)
    rect(121,285,1240,567,'05131E',16,.96)
    rect(121,285,1240,567,GRID,16,.78,1.4)
    text(166,339,name+'.cj',29,GOLD,'mono')
    text(1315,338,f'CANGJIE   1.0.6     /     {m:02d} - {n:02d}',22,DIM,'mono','right')
    line(152,364,1328,364,GRID,1.2)
    dy=min(47,439/len(rows));y0=613-(len(rows)-1)*dy/2
    sz=min(33,int(1104/(.601*max(map(len,rows)))))
    rect(145,y0+(a-m)*dy-dy*.76,1190,(z-a+1)*dy,'1D5D5D',5,.54)
    rect(145,y0+(a-m)*dy-dy*.76,5,(z-a+1)*dy,MINT,2,.96)
    for j,row in enumerate(rows):
        y=y0+j*dy
        text(202,y,str(m+j),21,MINT if lo<=m+j<=hi else DIM,'mono','right')
        tokens(231,y,row,sz)
    x=1580
    arc(x,505,154,138,265,GOLD,1.7,.56)
    arc(x,505,143,138,265,GOLD,1.4,.23)
    for j in range(4):
        phi=math.radians(138+265*j/3)
        diamond(x+154*math.cos(phi),505+154*math.sin(phi),8 if j==b else 4,GOLD if j<=b else GRID)
    if '→' in val:
        center(x,529,val,55,MINT,'bold',maxw=322)
    else:center(x,530+(1-k)*8,val,70 if len(val)<7 else 54,MINT,'mono',maxw=338)
    center(x,687,desc,31,WHITE,'bold',maxw=387)
    center(x,760,'L'+str(lo)+((' – L'+str(hi)) if hi!=lo else ''),26,GOLD,'cn')
@lru_cache(None)
def results():return Path('../lab/verified.txt').read_text().splitlines()
def trackbar(x,y,w,t,c):
    rect(x,y,w,15,GRID,7,.6);rect(x,y,w*t,15,c,7)
def labs(s,b,t,p,k):
    i=s['i']
    if i==20:
        x1,x2,x3=445,850,1660
        for x,lab in zip([x1,x2,x3],s['tags']):
            center(x,348,lab,33,GOLD,'mono')
            dashed(x,385,x,720,GRID)
        for y,n in [(464,'订票入口'),(653,'库存进程')]:
            text(146,y+12,n,35,WHITE,'serif')
            line(x1,y,x3,y,GRID)
        arrow(x1,464,x1+60,653,BLUE,3)
        dot(x1+60,653,11,MINT)
        text(x1+86,718,'占座完成',30,MINT)
        if b==0:pos=mix(x1+60,x2,ease(p))
        elif b==1:pos=x2
        elif b==2:pos=mix(x2,x2+330,ease(p))
        else:pos=mix(x2+330,x3,ease(p*1.65))
        line(x1+60,653,pos,653,MINT,6)
        dot(pos,653,9,MINT)
        if b>0:
            seal(x2,464,RED,.44,False)
            text(x2+51,475,'504  unknown',32,RED,'mono')
            if b==2:page(1240,560,GOLD,.53,True);text(1304,573,'count = 1',32,MINT,'mono')
            if b>2:
                dashed(x3,653,x3-65,464,RED,3)
                seal(x3-65,464,RED,.39,False);center(1500,559,'回包迟到',29,RED)
        note(['写入完成后才延迟','上游停止等待','独立查询已能看到占座','连接关闭不会撤回占座'][b])
    elif i==21:
        rect(137,289,1142,560,'06131D',12)
        text(185,351,'lab / verified.txt',32,GOLD,'mono')
        line(180,376,1230,376,GRID,1)
        idx=[2,3,5,6,7,8,9,10,11];lo,hi=[(0,3),(4,6),(7,8),(7,8)][b]
        for j,h in enumerate(idx):
            tx=results()[h];y=425+j*48;c=[RED if '504' in tx else MINT if '201' in tx or '200' in tx else GOLD][0]
            if lo<=j<=hi:
                rect(170,y-32,1060,46,TEAL,5,.82)
                rect(170,y-32,5,46,c)
            text(198,y,tx[:22],30,WHITE if lo<=j<=hi else DIM,'mono');text(773,y,tx[22:].strip(),30,c,'mono')
        x=1544
        seat(x,525,2.24,GOLD if b else PINE,b>0,'A7')
        center(x,694,'实际占用',30,WHITE)
        center(x,768,'1' if b else '0',70,GOLD,'num')
    elif i==22:
        center(566,341,'同一张回执 × 32' if b<2 else '不同的请求 × 32',40,BEIGE,'serif')
        for j in range(32):
            x=235+(j%8)*94;y=430+(j//8)*91
            c=BLUE if b==0 else MINT if b==1 or j==13 else RED
            a=ease(p*5-j/10) if b==0 else ease(k*3-j/18)
            dot(x,y,28,c,.12);dot(x,y,25,c,.55,2);dot(x,y,7+a*8,c,.96)
        for y in [430,521,612,703]:
            line(950,y,1109,568,GRID,2)
            pulse(950,y,1109,568,t*.41+y*.06,GOLD)
        seat(1220,570,1.62,GOLD,True,'A7' if b<2 else 'A8')
        x=1542
        center(x,536,['32','32','1','1'][b],127,MINT,'num')
        center(x,615,['等待放行','份成功答复','人成功','人成功'][b],34,WHITE)
        if b>=2:center(x,711,'31 人冲突',35,RED,'bold')
        note(['并发起点 · 线程在屏障处会合','32 份成功答复，仍然只占一个座位','实测 · A8 只增加一次占用','并发实验与临界区分析互相印证'][b])
    elif i==23:
        x=205
        for j in range(9):
            xx=x+j*188.75;line(xx,497,xx,657,GRID,1.6)
            center(xx,698,str(j*100),24,DIM,'mono')
        line(x,487,1715,487,GRID,2);line(x,650,1715,650,GRID,2)
        text(196,391,'总预算',38,WHITE);text(1710,397,'800 ms',76,GOLD,'num','right')
        parts=[(0,80,BLUE,'校验'),(80,300,MINT,'首次读取'),(700,100,GOLD,'回包')]
        parts+=([(380,60,RED,'退让'),(440,260,'C4B4E5','二次尝试')] if b>=2 else [(380,320,'50787A','剩余')])
        for off,value,c,label in parts:
            if b==0:continue
            a=x+off*1.8875;w=value*1.8875
            rect(a+2,504,w-4,131,c,6,.86);center(a+w/2,557,label,26,INK,'bold');center(a+w/2,607,value,37,INK,'mono')
        if b==0:rect(x,505,1510*ease(p*1.7),130,GOLD,4,.22)
        note(['每一层都给 800 毫秒，会发生什么？','800 − 80 − 300 − 100 = 320 毫秒','320 − 60 = 260 毫秒','设计示例 · 读取超时不能代替端到端截止时间'][b])
    elif i==24:
        for j,(x,n,tt) in enumerate(zip([246,662,1080,1576],[1,3,9,27],['用户操作','手机尝试','网关尝试','库存调用'])):
            ystep=min(129,406/max(1,n-1))
            for l in range(n):
                y=559+(l-(n-1)/2)*ystep
                c=GOLD if j==0 else RED if j==3 else BLUE
                if j>0:
                    px=[246,662,1080][j-1]
                    py=559+(l//3-(n/3-1)/2)*min(129,406/max(1,n/3-1))
                    line(px,py,x,y,c,1.65,.49)
                    if (l%3==0 or j<3) and b<2:pulse(px,py,x,y,t*.35-j*.26,c)
                dot(x,y,[20,15,10,6][j],c)
            center(x,312,str(n)+'  '+tt,32,RED if j==3 else BEIGE,'bold')
        note(['每层的上限都只有三次','最坏情况 · 3 × 3 × 3 = 27','控制重试层次，加入退避和随机抖动','业务冲突不重试，持续故障时限制调用'][b])
    elif i==25:
        for j,(x,label,val) in enumerate(zip([388,965,1530],['重启之前','停止库存','重新启动'],['2','502','0'])):
            c=[MINT,RED,GOLD][j];a=1 if j<=b+1 else .3
            arc(x,516,159,135,270,c,2,a)
            center(x,569,val,148,c,'num',a=a)
            center(x,731,label,37,WHITE,'serif',a=a)
            if j<2:arrow(x+198,515,x+380,515,GRID,3)
        note(['下游不可达 · 入口返回 502','重启之后，库存计数回到零','两份内存无法共同裁决','跨实例的约束需要可靠的共享存储'][b])
    elif i in (26,27,28):
        rect(197,321,1526,435,GOLD if b>0 else GRID,20,.52,2)
        msg={26:['有效占座唯一','请求键唯一','同一本地事务','保留历史，释放有效占用'],27:['先写入，再发布？','两步之间可能中断','一笔事务','提交后由转发程序投递'],28:['独立实验 · SQLite','回滚','提交后重新打开','数据库事务到此为止']}[i][b]
        center(960,386,msg,37,GOLD,'serif')
        db(478,548,MINT,1.02);page(1440,544,BLUE,1.1,b>=2)
        center(478,711,'有效占座表',32,WHITE)
        center(1440,711,'操作记录' if i==26 else '发件箱',32,WHITE)
        if i==26:
            center(953,512,'场次 + 座位',37,MINT,'bold')
            line(744,556,1160,556,GRID,2)
            center(953,623,'用户 + 类型 + 操作键',34,BLUE,'bold')
        elif i==27:
            dashed(658,541,1257,541,DIM,2.1)
            if b==1:seal(960,541,RED,.94,False)
            if b>=2:seal(960,541,MINT,.94)
        else:
            for x in [785,1100]:
                center(x,606,['?','0','1','1'][b],134,RED if b==1 else MINT,'num')
            line(941,487,941,615,GRID,2)
        note({26:['并发插入交由唯一约束裁决','核对摘要，保存答复','取得资格 → 尝试占座 → 保存结果','约束的是当前有效的占用'],27:['两次分离的写入留下故障窗口','换个顺序，仍然可能不一致','占座与待发事件共同提交','消息系统在本地事务之外'],28:['左表记录座位，右表记录待发事件','实测 · 异常后两张表都为空','实测 · 重开数据库，两张表各有一行','还要处理重复投递']}[i][b])
def production(s,b,t,p,k):
    i=s['i']
    if i==30:
        center(948,341,'Saga   /   多个本地事务与补偿动作',34,GOLD)
        for x,y,c,tx in [(354,552,BLUE,'临时占座'),(860,552,GOLD,'等待付款'),(1476,423,MINT,'确认出票'),(1476,690,RED,'释放座位')]:
            rect(x-163,y-57,326,114,c,55,.09)
            rect(x-163,y-57,326,114,c,55,.96,2)
            center(x,y+14,tx,38,c,'serif')
        arrow(523,552,684,552,GOLD,2)
        for j,(y,name,c) in enumerate([(423,'成功',MINT),(690,'失败',RED)]):
            poly([(1024,552),(1107,552),(1107,y)],c,1,2,False)
            arrow(1107,y,1300,y,c,2)
            center(1200,y-17,name,27,c)
        if b>=2:
            dashed(860,612,860,695,RED,2)
            text(829,711,'过期后才付款',32,RED,'bold','right')
            diamond(860,699,8,RED)
        note(['先占座，再按付款结果推进','为每一步记录进度，补偿也可以失败','核对预订编号，不能误动下一笔预订','无法出票时进入退款或人工处理'][b])
    elif i==32:
        for j,(x,c,label,detail,word) in enumerate(zip([388,960,1532],[GOLD,MINT,BLUE],s['tags'],['初始化完成了吗？','现在能接单吗？','需要重启吗？'],['STARTUP','READINESS','LIVENESS'])):
            arc(x,500,135,148,245,c,2.4,.9)
            if b==j:arc(x,500,135,148,245*ease(p*1.8),c,6)
            if j==0:
                for m in range(5):rect(x-80+35*m,475-(m*6),19,42+12*m,c,3,1 if b or p*6>m else .24)
            if j==1:
                for m in range(3):dot(x-64+64*m,500,19,c if b!=3 or m<2 else RED)
            if j==2:
                poly([(x-93,503),(x-51,503),(x-23,450),(x+5,554),(x+28,484),(x+47,503),(x+95,503)],c,1,4,False)
            center(x,683,label,41,WHITE,'serif');center(x,742,detail,30,c)
            center(x,328,word,25,c,'mono')
        note(['启动完成后再执行其他探测','退出前先撤去就绪状态，再排空请求','存活探针仅针对重启能修复的故障','把下游波动当作进程死亡，可能引发重启风暴'][b])
    elif i==34:
        for j in range(7):
            x=410+210*j
            center(x,353,str(j*80)+' ms',25,GOLD,'mono')
            dashed(x,381,x,764,GRID)
        for j,(lab,start,val,c) in enumerate(zip(['订票入口','调用库存','等待数据库'],[0,80,127],[480,340,250],[BLUE,MINT,GOLD])):
            y=439+j*129;x=410+start*2.625;w=val*2.625
            text(159,y+12,lab,33,WHITE,'bold')
            a=ease(p*3-j*.85) if b==0 else 1
            rect(x,y-34,w*a,70,c,5,.83)
            if a>.5:center(x+w*.5,y+12,str(val)+' ms',33,INK,'mono')
        if b>=2:
            for x,w in [(410,210),(1512.5,157.5)]:
                line(x,392,x+w,392,RED,5)
            center(932,785,'480 − 340 = 140 ms',34,BEIGE)
        note(['示例追踪 · 同一请求的三个时间片','下层耗时已经包含在上层之内','库存调用之外，入口还花了 140 毫秒','追踪定位路径，日志记录细节，指标观察整体'][b])
    elif i==35:
        x=523
        arc(x,547,191,135,270,GRID,16)
        arc(x,547,191,135,269.73*ease(t*.42),MINT,16)
        center(x,580,'99.9%',110,WHITE,'num');center(x,679,'服务水平目标',32,MINT)
        for j,(label,val) in enumerate(zip(['统计窗口','及时且正确','合规请求','错误预算'],['30 天','≤ 800 毫秒','100,000 次','100 次'])):
            y=376+j*118
            a=1 if j<2 or b>=2 else .26
            line(925,y+43,1700,y+43,GRID,1.6)
            text(931,y,label,33,DIM,'cn',a=a);text(1690,y,val,41,GOLD if j==3 else WHITE,'bold','right',a)
        note(['用用户能感受到的结果定义目标','正确的售罄答复也可以达标','100,000 × 0.1% = 100','通过业务对账识别假成功'][b])
    elif i==36:
        for j,(name,tx,c) in enumerate(zip(['端到端测试','契约测试','领域测试'],['两个真实进程，延迟与重启','核对字段、状态与错误含义','同键重试，异键竞争'],[GOLD,BLUE,MINT])):
            y=329+149*j;w=195+109*j
            a=1 if j==[1,2,1,0][b] else .56
            poly([(619-w+101,y),(619+w-101,y),(619+w,y+133),(619-w,y+133)],c,.82*a)
            center(619,y+87,name,34,INK if a==1 else WHITE,'bold')
            line(1085,y+69,1160,y+69,c,2);diamond(1173,y+69,7,c)
            text(1211,y+82,tx,33,c,'cn',maxw=558)
        note(['如果错误正文变了，谁会提醒我们？','领域测试直接调用规则','契约测试守住消费者依赖的含义','自动构建逐层验证，失败就停下交付'][b])
    elif i==37:
        x=252
        for j,word in enumerate(['扩展','迁移','收缩']):
            x=396+j*565
            c=[BLUE,GOLD,MINT][j]
            center(x,359,word,44,c,'serif')
            for q,lab in enumerate(['原座号 A7','排号 A','座号 7']):
                y=457+q*115
                removed=j==2 and q==0
                rect(x-187,y-39,374,86,c,5,.04 if removed else .14)
                center(x,y+17,lab,36,DIM if removed else WHITE)
                if removed:line(x-140,y+1,x+140,y+1,RED,3)
                elif j==0 and q: center(x+141,y+10,'?',32,GOLD,'mono')
                else:seal(x+139,y+3,c,.24)
            if j!=2:arrow(x+206,567,x+350,567,c,2)
        note(['直接替换字段，哪些消费者会中断？','新旧程序需要一段共存期','先兼容读写，再回填和核对','确认回滚窗口已过，最后再删除旧字段'][b])
    elif i==38:
        for j,(y,caption,num,label,c) in enumerate(zip([378,551,724],['旧版本 · 95% 流量','新版本 · 5% 流量','加权总体'],[.2,2,.29],['0.2%','2.0%','0.29%'],[BLUE,RED,MINT])):
            a=1 if j<2 or b else .22
            text(172,y+11,caption,36,WHITE,'bold',a=a)
            rect(622,y-25,894,58,GRID,4,.45)
            length=894*num/2
            rect(622,y-25,length*(ease(t*.7) if j<2 else k if b==1 else 1),58,c,4,a)
            text(1740,y+22,label,65,c,'num','right',a)
        note(['示例 · 同一时间窗口内的超时率','0.95 × 0.2% + 0.05 × 2.0% = 0.29%','先暂停放量，再核对样本量与分组','回滚程序不能自动恢复已经写入的数据'][b])
    elif i==39:
        ticket(437,515,.81,-7,'A7','R01','小陈  /  已取消')
        seat(946,526,2.18,GOLD,True,'A7')
        if b>0:ticket(1462,515,.83,7,'A7','R02','小林  /  已预订',MINT)
        if b>=1:
            dashed(646,707,936,707,RED)
            if b==1:pulse(646,707,936,707,t*.36,RED)
            if b>=2:seal(946,707,RED,.4,False)
            center(422,719,'迟到的取消请求',32,RED)
        if b==3:seal(1625,662,MINT,.71)
        note(['动手练习 · 给服务增加取消能力','旧的取消消息，再次到达','仅凭座位号，能安全地取消吗？','核对归属、预订编号和状态，保留小林的座位'][b])
def chapter_fraction(i,q):
    if i==41:return .40+.15*q
    if i in (23,24,25):return .55+.15*(i-23+q)
    return ((i-1)%5+q)/5

def pool_story(s,b,t,p,k):
    for j in range(32):
        x=240+(j%8)*81;y=392+(j//8)*89
        c=MINT if j<23 else RED
        dot(x,y,29,c,.12);dot(x,y,28,c,.8,2)
        if b<2 or j<23:dot(x,y,13,c)
        else:seal(x,y,RED,.23,False)
    center(519,747,'23 份成功答复，9 次网关错误',35,BEIGE,'bold')
    if b<2:
        center(1332,479,'502',153,RED,'num')
        center(1332,565,'HttpException',33,WHITE,'mono')
        center(1332,637,'Too many connections',31,GOLD,'mono')
        center(1332,686,'to the same server!',31,GOLD,'mono')
    else:
        center(1330,354,'单目标连接上限',32,BEIGE,'bold')
        for j in range(40):
            x=1060+(j%10)*60;y=435+(j//10)*68
            rect(x-16,y-22,32,44,MINT if j<10 or (b==3 and j<10+k*30) else GRID,5)
        center(1330,749,'10' if b==2 else '40',68,GOLD,'mono')
    note(['故障复盘 · 修改配置前的一轮实测','故障发生在调用下游时','默认上限为 10，部分请求未到达库存','实验配置 40，生产环境按下游容量设计'][b])
