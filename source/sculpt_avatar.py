import numpy as np, struct, json, sys
from skimage.measure import marching_cubes
from scipy.spatial import cKDTree
import fast_simplification as fs
V=lambda *a:np.array(a,float)
def smin(a,b,k):
    h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k):return -smin(-a,-b,k)
def ell(p,c,r):
    q=(p-V(*c));r=V(*r);k0=np.linalg.norm(q/r,axis=-1);k1=np.linalg.norm(q/(r*r),axis=-1)+1e-9;return k0*(k0-1)/k1
def sph(p,c,r):return np.linalg.norm(p-V(*c),axis=-1)-r
def cap(p,a,b,ra,rb=None):
    rb=ra if rb is None else rb;a,b=V(*a),V(*b);d=b-a;t=np.clip(((p-a)@d)/(d@d),0,1);return np.linalg.norm(p-a-t[...,None]*d,axis=-1)-(ra+(rb-ra)*t)
def sym(p):q=p.copy();q[...,0]=np.abs(q[...,0]);return q
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
rng=np.random.default_rng(4)
def noise(p,f,s=0):
    x,y,z=p[...,0]*f+s,p[...,1]*f+s*1.7,p[...,2]*f+s*2.3
    return (np.sin(x+1.3*np.sin(y*1.1))*np.cos(y+1.1*np.sin(z*.9))+np.sin(z*1.2+np.cos(x*.8)))*.5
def skull(p):
    return smin(smin(ell(p,(0,.08,-.02),(.77,.82,.76)),ell(p,(0,-.33,.08),(.555,.54,.565)),.26),ell(p,(0,-.76,.27),(.25,.17,.25)),.24)
EY=(.285,.045,.545);ER=.205
def eyeop(q,g=0):
    lx=(q[...,0]-.287)/(.150+g);ly=q[...,1]-(.045+.010*lx);c=np.clip(1-lx**2,0,1)
    op=np.maximum(ly-(.100+g)*c**.5,-(.074+g)*c**.55-ly);return np.where(np.abs(lx)>1,np.maximum(op,(np.abs(lx)-1)*.15),op)
MY=-.405;MD=[.165]
def mouthop(p,g=0):
    x=p[...,0];u=np.clip(np.abs(x)/.262,0,1.3);sh=.070*u**2
    top=p[...,1]-(MY+sh+g);bot=(MY+sh-MD[0]*np.clip(1-u**2.2,0,1)-g)-p[...,1]
    return smax(np.maximum(top,bot),np.abs(x)-.255-g,.02)
def skin(p):
    q=sym(p);d=skull(p)
    d=smin(d,sph(q,(.40,-.24,.44),.17),.16)
    d=smin(d,smin(ell(p,(0,-.165,.765),(.098,.080,.115)),cap(p,(0,.02,.72),(0,-.13,.79),.035,.06),.06),.075)
    d=smin(d,ell(p,(0,-.45,.50),(.32,.20,.17)),.14)
    e=q-V(.775,-.05,-.03);ear=ell(e,(0,0,0),(.10,.185,.115));ear=smax(ear,-ell(e,(.075,.0,.045),(.055,.115,.07)),.035);d=smin(d,ear,.04)
    n=np.linalg.norm(q-V(*EY),axis=-1);op=eyeop(q)
    d=smin(d,np.maximum(n-(ER+.016),.45-q[...,2]),.075);d=smax(d,-np.maximum(n-(ER-.006),-9+0*n),.012);d=smax(d,-np.maximum(op,.45-q[...,2]),.022)
    if MD[0]>0:
        m=np.maximum(mouthop(p),.50-p[...,2]);d=smax(d,-m,.022)
    elif MD[0]==0:
        c,a=smile();near=(np.abs(p[...,0])<.42)&(p[...,1]>-.66)&(p[...,1]<-.22)&(p[...,2]>.3)
        if near.any():
            q2=p[near];dd=d[near]
            dd=smin(dd,chain(q2,[((x,y-.040,z-.034),w) for (x,y,z),w in a[3:-3]],.02),.05)
            dd=smax(dd,-chain(q2,c,.006),.012);d=d.copy();d[near]=dd
    d=d
    return d
SM=None
def smile():
    global SM
    if SM is None:
        MD[0]=-1;c=[];a=[];z=np.linspace(1.1,.3,1600)
        for x in np.linspace(-.262,.262,23):
            u=abs(x)/.262;y=MY-.045+.098*u**2.1;f=skin(np.stack([np.full(1600,x),np.full(1600,y),z],-1));k=z[np.argmax(f<0)]
            c.append(((x,y,k+.004),.0200*(1-.40*u**3)));a.append(((x,y,k),.052*(1-u**2)+.008))
        MD[0]=0;SM=(c,a)
    return SM
def surfz(x,y):
    z=np.linspace(1.15,.2,700);d=skull(np.stack([np.full(700,x),np.full(700,y),z],-1));d=np.minimum(d,ell(np.stack([np.full(700,x),np.full(700,y),z],-1),(0,-.45,.50),(.32,.20,.17))-.02);i=np.argmax(d<0);return z[i]
def chain(p,pts,k=.02):
    d=None
    for (a,ra),(b,rb) in zip(pts[:-1],pts[1:]):
        c=cap(p,a,b,ra,rb);d=c if d is None else smin(d,c,k)
    return d
from scipy.interpolate import CubicSpline
def smooth(pts,n=16,dz=.012):
    a=np.array(pts);t=np.linspace(0,1,len(a));c=CubicSpline(t,a);return [((q[0],q[1],surfz(q[0],q[1])+dz),q[2]) for q in c(np.linspace(0,1,n))]
def mouthin(p):return np.maximum(np.maximum(mouthop(p,.03),np.abs(p[...,2]-.50)-.05),-9+0*p[...,0])
def teeth(p):
    x=p[...,0];zc=.665-.62*x*x;t=np.maximum(np.abs(p[...,1]-(MY-.012+.070*np.clip(np.abs(x)/.262,0,1)**2))-.048,np.abs(p[...,2]-zc)-.03);return np.maximum(t,np.abs(x)-.216)-.012
def tongue(p):return ell(p,(0,MY-.150,.575),(.13,.055,.10))
def hair(p):
    x,y,z=p[...,0],p[...,1],p[...,2];ax=np.abs(x);th=np.arctan2(ax,z+.05);sk=skull(p)
    # short sides and back
    d=sk-(.022+.040*ss(.0,.5,y))
    front=(.50-.10*ss(.30,.62,ax))-y;sb=np.maximum(-.13-y,(1.23-th-.10*ss(.1,-.1,y))*.55);back=np.maximum(-.44-y,(.0+z))
    r=smin(smin(front,sb,.09),back,.08);ear=ell(sym(p),(.82,-.06,-.03),(.17,.215,.150))
    d=smax(smax(d,r,.035),-ear,.03)
    # the big swept top
    ph=np.degrees(np.arctan2(y-.02,z+.10));ph=np.where(ph<-90,ph+360,ph)
    lift=.085+.26*np.exp(-((ph-66)/30.)**2)*(1-.55*(np.clip(x-.10,-1,1)/.80)**2)+.05*np.exp(-((ph-110)/40.)**2)
    s_=x+.0062*(ph-40)+.05*np.sin(ph*.035+x*3)
    g=0
    for f,a,o in((8.2,.062,.4),(19.,.012,1.1)):g=g+a*(np.sqrt(np.sin(s_*f+o)**2+.035)-.65)
    fade=ss(172,120,ph)
    top=sk-(lift*(.25+.75*fade)+g*(.35+.65*fade)*ss(25,48,ph))
    reg=np.maximum(np.maximum((36+5*np.sin(x*2.6+.8)-ph)*.0135,(ph-176)*.0135),ax-.70+.16*ss(70,30,ph))
    top=smax(top,reg,.13)
    return smin(d,top,.04)
def beard(p):
    x,y,z=p[...,0],p[...,1],p[...,2];ax=np.abs(x);th=np.arctan2(ax,z+.05)
    d=smin(skull(p),ell(p,(0,-.45,.50),(.32,.20,.17)),.14)-.044
    lim=-.60+.0*x+1.02*np.clip(ax-.26,0,.6)**.92
    r=y-np.minimum(lim,.02);r=np.maximum(r,(th-1.42)*.6);r=np.maximum(r,-.985-y)
    side=np.maximum(np.maximum(y-.02,(1.13-th)*.6),(th-1.42)*.6);side=np.maximum(side,-.5-y);r=smin(r,side,.08)
    d=smax(d,r,.05);d=smax(d,-mouthop(p,.050),.03)
    return d
MP=None
def must(p):
    global MP
    if MP is None:
        pts=[(0,-.318,.030),(.07,-.312,.042),(.15,-.318,.042),(.23,-.338,.038),(.300,-.385,.034),(.335,-.45,.034),(.335,-.53,.036)]
        MP=[((x,y,surfz(x,y)+.012),w) for x,y,w in pts]
    return chain(sym(p),MP,.03)
def hand(p):
    d=smin(ell(p,(0,-.02,0),(.215,.225,.10)),ell(p,(-.09,-.10,.035),(.12,.14,.095)),.06)
    for a,b,w in(((-.135,.12,0),(-.195,.41,.02),.062),((-.045,.15,0),(-.062,.50,.025),.066),((.048,.14,0),(.070,.47,.025),.064),((.133,.10,0),(.190,.36,.02),.056)):d=smin(d,cap(p,a,b,w*1.02,w),.028)
    d=smin(d,cap(p,(-.13,-.10,.02),(-.37,.10,.05),.075,.066),.06)
    return smin(d,cap(p,(0,-.18,-.01),(0,-.33,-.02),.125,.115),.07)
BP=None
def brow(p,side=0):
    global BP
    if BP is None:
        pts=[(.13,.285,.026),(.20,.315,.036),(.30,.335,.037),(.39,.315,.029),(.46,.270,.014)]
        BP=smooth(pts,18,.022)
    return np.maximum(chain(sym(p),BP,.012),-side*p[...,0])
def beanie(p):
    y=p[...,1];d=skull(p)-(.125+.10*ss(.5,.9,y));d=smax(d,.36-y-.0*p[...,2],.03)
    rib=np.arctan2(p[...,0],p[...,2]);band=skull(p)-(.165+.010*np.sin(rib*46));band=smax(band,np.abs(y-.44)-.115,.05)
    return smin(smin(d,band,.02),sph(p,(0,1.17,-.05),.15)+.016*np.sin(p[...,0]*46)*np.sin(p[...,1]*46)*np.sin(p[...,2]*46),.02)
K=.70;OFF=-.150
def torso(p):
    p=(p-V(0,OFF,0))/K
    p=p-V(0,.17,0)
    q=sym(p);d=ell(p,(0,-2.55,-.28),(1.18,1.0,.60));d=smin(d,cap(q,(.30,-1.66,-.30),(1.10,-1.93,-.34),.27,.29),.24)
    d=smin(d,cap(q,(1.12,-1.95,-.34),(1.34,-2.9,-.25),.29,.27),.14)
    d=d+.006*noise(p,4,1)
    d=smax(d,-cap(p,(0,-1.0,-.18),(0,-1.70,-.26),.44),.03)       # neck hole
    v=np.maximum(np.abs(p[...,0])-(p[...,1]+2.03)*.36,-(p[...,2]-.0));d=smax(d,-v,.02)   # open neck
    pl=np.maximum(np.maximum(np.abs(p[...,0]-.015)-.055,np.abs(d)-.012),p[...,1]+1.98);d=smin(d,np.where(p[...,2]>0,pl,9),.012)
    return d
def collar(p):
    p=(p-V(0,OFF,0))/K
    p=p-V(0,.17,0)
    # a band standing round the neck, folded into two points
    c=V(0,-1.36,-.23);w=p-c;t=.38;y=w[...,1]*np.cos(t)+w[...,2]*np.sin(t)*-1*-1;z=w[...,2]*np.cos(t)-w[...,1]*np.sin(t)
    ang=np.arctan2(w[...,0],z);aa=np.abs(ang);r=np.sqrt(w[...,0]**2+z**2)
    R=.475-.16*(-y)*-1*0+np.clip(-y,-.2,.6)*.42
    band=np.abs(r-R)-.020
    top=.075;fr=np.clip((np.pi*.98-aa)/np.pi,0,1)
    low=-.13-.235*np.exp(-((aa-.50)/.24)**2)
    d=np.maximum(band,np.maximum(y-top,low-y));d=np.maximum(d,(.20+np.clip(-y,0,1)*.42)-aa)
    return d*.8-.006
def mesh(f,lo,hi,h,target):
    ax=[np.arange(a,b,h) for a,b in zip(lo,hi)];sh=[len(a) for a in ax];vol=np.empty(sh,np.float32)
    Y,Z=np.meshgrid(ax[1],ax[2],indexing='ij')
    for i,x in enumerate(ax[0]):
        vol[i]=f(np.stack([np.full_like(Y,x),Y,Z],-1))
    v,t,_,_=marching_cubes(vol,0,spacing=(h,h,h));v=v+V(*lo);t=t[:,::-1]
    if len(t)>target:v,t=fs.simplify(v.astype(np.float32),t.astype(np.int32),target_count=target)
    e=.004;n=np.stack([f(v+V(e,0,0))-f(v-V(e,0,0)),f(v+V(0,e,0))-f(v-V(0,e,0)),f(v+V(0,0,e))-f(v-V(0,0,e))],-1);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    a,b,c=v[t[:,0]],v[t[:,1]],v[t[:,2]]
    if (np.cross(b-a,c-a)*n[t[:,0]]).sum()<0:t=t[:,::-1]
    return v,n,t
hx=lambda s:(np.array([int(s[i:i+2],16) for i in(1,3,5)])/255)**2.2
mixc=lambda a,b,k:a*(1-k[:,None])+b*k[:,None]
DEL={}
def closing(v):
    from scipy.interpolate import RegularGridInterpolator as RG
    MD[0]=-1;gx=np.linspace(-.5,.5,41);gy=np.linspace(-.98,-.12,60);z=np.linspace(1.1,.1,900);S=np.zeros((41,60))
    for i,x in enumerate(gx):
        f=skin(np.stack(np.broadcast_arrays(x,gy[:,None],z[None]),-1));S[i]=z[np.argmax(f<0,1)]
    MD[0]=.165;I=RG((gx,gy),S,bounds_error=False,fill_value=None)
    x,y,zz=v.T;u=np.abs(x)/.262;c=np.clip(u,0,1);yu=MY+.070*np.clip(u,0,1.3)**2;yl=yu-.165*(1-c**2.2);yc=MY-.045+.098*c**2.1
    fl=1-ss(0,.30,yl-y);fu=1-ss(0,.17,y-yu);k=np.where(y<yl,(yc-yl)*fl,np.where(y>yu,(yc-yu)*fu,(yc-y)))
    k=k*(1-ss(1,1.4,u))*(zz>.3);y2=y+k;dz=np.where(np.abs(k)>1e-5,I(np.stack([np.clip(x,-.5,.5),y2],-1))-I(np.stack([np.clip(x,-.5,.5),y],-1)),0)*ss(.4,.55,zz)
    return np.stack([0*x,k,np.clip(dz,-.1,.1)],-1)
def out():
    H=[]
    for nm,dep in(('skin',.165),('skinC',0)):
        MD[0]=dep
        v,n,t=mesh(skin,(-1.02,-1.08,-.95),(1.02,1.02,1.1),.0098,125000 if dep==0 else 80000);c=np.tile(hx('#d2946a'),(len(v),1));x,y,z=np.abs(v[:,0]),v[:,1],v[:,2]
        c=mixc(c,hx('#ee7f66'),.42*np.exp(-(((x-.43)/.17)**2+((y+.20)/.13)**2))*(z>.2));c=mixc(c,hx('#e8846a'),.30*np.exp(-((x/.13)**2+((y+.17)/.10)**2))*(z>.7))
        c=mixc(c,hx('#d98263'),.45*ss(.80,.90,x)*(np.abs(y)<.3));pass
        if dep>0:ins=(mouthop(v)<.004)&(z>.45)&(z<.80)&(skull(v)<.02);c[ins&(z<.72)]=hx('#4a1512')
        H.append((nm,v,n,t,c))
        if dep==0:
            pts=np.array([q for q,_ in smile()[0]]);k=cKDTree(pts);T=np.linspace(0,1,23);from numpy import interp
            fine=np.stack([interp(np.linspace(0,1,300),T,pts[:,i]) for i in range(3)],-1);dd=cKDTree(fine).query(v)[0]
            c=mixc(c,hx('#c9705a'),.45*np.exp(-(((v[:,0])/.20)**2+((v[:,1]-MY+.085)/.035)**2))*(z>.5));c=mixc(c,hx('#471610'),.96*ss(.031,.015,dd))
            H[-1]=(nm,v,n,t,c)
    MD[0]=.165;DEL['skin']=closing(H[0][1])
    L=[('mouth',mouthin,(-.32,-.64,.40),(.32,-.28,.60),.010,3000,'#4a1512'),('teeth',teeth,(-.30,-.52,.52),(.30,-.28,.74),.0065,6000,'#ffffff'),('tongue',tongue,(-.18,-.65,.42),(.18,-.45,.72),.010,2500,'#e0685f'),('hair',hair,(-1.0,-.55,-1.1),(1.0,1.35,1.15),.0105,95000,'#3b2114'),('browL',lambda p:brow(p,-1),(-.55,.15,.4),(0,.45,.98),.0070,4000,'#3a2114'),('browR',lambda p:brow(p,1),(0,.15,.4),(.55,.45,.98),.0070,4000,'#3a2114'),('hand',hand,(-.55,-.45,-.25),(.45,.68,.25),.0085,26000,'#d2946a')]
    for nm,f,lo,hi,h,tg,col in L:
        v,n,t=mesh(f,lo,hi,h,tg);c=np.tile(hx(col),(len(v),1))
        if nm=='hair':
            ph=np.degrees(np.arctan2(v[:,1]-.02,v[:,2]+.10));q=v[:,0]+.0062*(ph-40)+.05*np.sin(ph*.035+v[:,0]*3);rg=np.abs(np.sin(q*8.2+.4))
            c=mixc(c,hx('#6e4429'),.55*ss(.45,.95,rg)*ss(.55,.95,v[:,1]));c=mixc(c,hx('#2a160c'),.6*ss(.4,.0,rg)*ss(.5,.8,v[:,1]));c=mixc(c,hx('#2c180e'),ss(.35,-.1,v[:,1])*.6)
        if nm=='hand':c=mixc(c,hx('#ee8f70'),.35*ss(.30,.60,v[:,1]))
        H.append((nm,v,n,t,c))
    head=[];blob=b''
    for nm,v,n,t,c in H:
        lo,hi=v.min(0),v.max(0);p=np.round((v-lo)/(hi-lo)*65535).astype('<u2');nn=np.round(n*127).astype('i1');cc=np.round(np.clip(c,0,1)**(1/2.2)*255).astype('u1')
        big=len(v)>65535;ix=t.astype('<u4' if big else '<u2')
        o={'n':nm,'v':len(v),'t':len(t),'lo':lo.tolist(),'hi':hi.tolist(),'big':big}
        for k,a in (('p',p),('nn',nn),('c',cc),('i',ix))+((('d',np.round(DEL[nm]/.3*32767).astype('<i2')),) if nm in DEL else ()):
            blob+=b'\0'*(-len(blob)%4);o[k]=len(blob);blob+=a.tobytes()
        head.append(o);print(nm,len(v),len(t))
    open('m.bin','wb').write(blob);json.dump(head,open('m.json','w'));print(len(blob)//1024,'KB')
out()
