"""Parametric, closed sheet parts. Coordinates are Blender units, not millimetres."""
from math import pi,sin,cos,sqrt,copysign
from mathutils import Vector
from geometry import mesh

def span(a,b,n):
    return [a+(b-a)*i/n for i in range(n+1)]

def spline(table,t):
    """Hermite sections with non-uniform spacing and monotone slopes."""
    for i in range(len(table)-1):
        if t<=table[i+1][0]:break
    a,b=table[i:i+2]
    dt=b[0]-a[0]
    u=min(1,max(0,(t-a[0])/dt))
    out=[]
    for j in range(1,len(a)):
        def tangent(k):
            if not 0<k<len(table)-1:
                return (b[j]-a[j])/dt
            p,q,r=table[k-1:k+2]
            l=(q[j]-p[j])/(q[0]-p[0])
            h=(r[j]-q[j])/(r[0]-q[0])
            return 2*l*h/(l+h) if l*h>0 else 0
        out.append(a[j]+(b[j]-a[j])*u*u*(3-2*u)+dt*u*(1-u)*((1-u)*tangent(i)-u*tangent(i+1)))
    return out

def sheet(fn,us,vs,mat,delta,bevel=.006,cutouts=()):
    """A gridded solid with rounded openings. Each cutout has a rectangular grid
    boundary interpolated into a superellipse. The two skins share closed rims.
    cutouts = (i0,i1,j0,j1,center_u,center_v,ru,rv,exponent,slope).
    """
    pts=[]; faces=[]; base={}
    def point(u,v):
        p=Vector(fn(u,v))
        inner=Vector(delta(u,v,p) if callable(delta) else delta)
        pts.extend((p,p+inner))
        return len(pts)-2
    def node(i,j):
        if (i,j) not in base:base[i,j]=point(us[i],vs[j])
        return base[i,j]
    def quad(a,b,c,d):
        faces.extend(((a,b,c,d),(d+1,c+1,b+1,a+1)))
    def wall(ring):
        for a,b in zip(ring,ring[1:]+ring[:1]):
            faces.append((b,a,a+1,b+1))
    def border(a,b,c,d):
        return ([(i,c) for i in range(a,b)]+[(b,j) for j in range(c,d)]
            +[(i,d) for i in range(b,a,-1)]+[(a,j) for j in range(d,c,-1)])
    m,n=len(us)-1,len(vs)-1
    for i in range(m):
        for j in range(n):
            if any(a<=i<b and c<=j<d for a,b,c,d,*_ in cutouts):continue
            quad(node(i,j),node(i+1,j),node(i+1,j+1),node(i,j+1))
    wall([node(i,j) for i,j in border(0,m,0,n)])
    for a,b,c,d,uc,vc,ru,rv,power,slope in cutouts:
        loop=border(a,b,c,d)
        last=[node(i,j) for i,j in loop]
        for w in (.3,.58,.82,1.):
            new=[]
            for i,j in loop:
                x=us[i]-uc;y=vs[j]-vc-slope*x
                f=((abs(x)/ru)**power+(abs(y)/rv)**power)**(-1/power)
                assert f<1
                k=1-w+w*f
                new.append(point(uc+x*k,vc+(y+slope*x)*k))
            for k in range(len(new)):quad(last[k-1],last[k],new[k],new[k-1])
            last=new
        wall(last[::-1])
    mesh(pts,faces,mat,bevel,True)

def badge(fn,u,v,du,dv,mat,layer=.005,radius=.032,thick=.012,angle=0):
    """Rounded conforming surface inlay, positive offset faces outward."""
    du*=.5;dv*=.5
    rad=min(du*.99,dv*.99,radius)
    border=[]
    for i,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for j in range(6):
            a=(i+j/5)*pi*.5
            x=sx*(du-rad)+rad*cos(a)
            y=sy*(dv-rad)+rad*sin(a)
            border.append((x*cos(angle)-y*sin(angle),x*sin(angle)+y*cos(angle)))
    subdivisions=5
    pts=[];fs=[]
    def p(x,y,k):
        return fn(u+x,v+y,layer-thick*k)
    N=len(border)
    for side in range(2):
        start=len(pts)
        pts.append(p(0,0,side))
        for row in range(1,subdivisions+1):
            offset=len(pts)
            for j,(x,y) in enumerate(border):
                pts.append(p(x*row/subdivisions,y*row/subdivisions,side))
                a=offset+j;b=offset+(j+1)%N
                fs.append((start,a,b) if row==1 else (a-N,a,b,b-N))
    for j in range(N):
        a=1+N*(subdivisions-1)+j;b=1+N*(subdivisions-1)+(j+1)%N
        fs.append((a,b,b+start,a+start))
    mesh(pts,fs,mat,0,True)
