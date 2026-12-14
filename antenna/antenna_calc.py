import math, itertools
mu0=4e-7*math.pi
def self_L(l,w,t):
    # thin rectangular bar (Ruehli/Grover) in H, dims in m
    return mu0/(2*math.pi)*l*(math.log(2*l/(w+t))+0.50049+(w+t)/(3*l))
def mutual(l1,l2,d,offset):
    # parallel filaments, general (Grover) using Neumann for segments
    # use integral formula: segment1 from 0..l1, segment2 from offset..offset+l2, separation d
    def F(x):
        return x*math.asinh(x/d)-math.sqrt(x*x+d*d)
    a=offset; b=offset+l2
    return mu0/(4*math.pi)*(F(b)-F(b-l1)-F(a)+F(a-l1))
def spiral(Wout,Hout,N,w,s,t):
    segs=[] # (x1,y1,x2,y2) going clockwise inward
    p=w+s
    for i in range(N):
        W=Wout-w-2*i*p; H=Hout-w-2*i*p
        x0=-W/2; y0=-H/2
        segs += [((x0,y0),(x0+W,y0)),((x0+W,y0),(x0+W,y0+H)),((x0+W,y0+H),(x0,y0+H)),((x0,y0+H),(x0,y0))]
    L=0
    for (a,b) in segs:
        L+=self_L(math.dist(a,b),w,t)
    for i in range(len(segs)):
        for j in range(i+1,len(segs)):
            (a1,b1),(a2,b2)=segs[i],segs[j]
            d1=(b1[0]-a1[0],b1[1]-a1[1]); d2=(b2[0]-a2[0],b2[1]-a2[1])
            l1=math.hypot(*d1); l2=math.hypot(*d2)
            u1=(d1[0]/l1,d1[1]/l1); u2=(d2[0]/l2,d2[1]/l2)
            dot=u1[0]*u2[0]+u1[1]*u2[1]
            if abs(abs(dot)-1)>1e-9: continue
            # coordinates along u1
            pa=(a2[0]-a1[0])*u1[0]+(a2[1]-a1[1])*u1[1]
            pb=(b2[0]-a1[0])*u1[0]+(b2[1]-a1[1])*u1[1]
            d=abs((a2[0]-a1[0])*(-u1[1])+(a2[1]-a1[1])*u1[0])
            if d<1e-12: continue
            lo,hi=min(pa,pb),max(pa,pb)
            M=mutual(l1,hi-lo,d,lo)
            L+=2*M*(1 if dot>0 else -1)
    length=sum(math.dist(a,b) for a,b in segs)
    return L,length
f=13.56e6;C=50e-12
Lt=1/((2*math.pi*f)**2*C)
print("target uH",Lt*1e6)
rho=1.72e-8
for (Wo,Ho) in [(81.6e-3,50e-3),(80e-3,48e-3)]:
  for w,s in [(0.4e-3,0.3e-3),(0.5e-3,0.3e-3),(0.6e-3,0.3e-3),(0.8e-3,0.4e-3)]:
    for N in range(2,8):
        L,len_=spiral(Wo,Ho,N,w,s,18e-6)
        R=rho*len_/(w*18e-6)
        # skin depth at 13.56MHz ~17.7um ~ copper thickness, so approx ok x~1.2
        R*=1.2
        Q=2*math.pi*f*L/R
        print(f"{Wo*1e3:.1f}x{Ho*1e3:.0f} w={w*1e3} s={s*1e3} N={N} L={L*1e6:.2f}uH Rdc~{R:.2f} Q~{Q:.0f}")
