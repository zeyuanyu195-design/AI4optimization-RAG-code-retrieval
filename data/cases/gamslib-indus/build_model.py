def build_model():
 pg,cr,ac,am,dv,pm,hy,mo,an,pr0,pa=[[r[:3-(i>0)-(i>6)]+[float(x) for x in r[3-(i>0)-(i>6):]] for r in read_csv_rows(f"data/{f}.csv")[1:]] for i,f in enumerate("polygons crops activities monthly deviations weather hydro months animals products parameters".split())]
 fc,pk,rr,pn,pp,pd,pr,di,wi,ri,wo,ro,do,rc,wc,dw,bm,qm,fm,rp,gr,fp,ls,aj,fh,lh,fs,mu,al,bt,pe,nr,gm,um,dr,th,dm,sk,rs=[v for _,v in pa]
 CP,A,MO,AN,PR=[{r[0]:r[1:] for r in t} for t in (cr,ac,mo,an,pr0)]; PM,PG={(g,m):w for g,m,*w in pm},{}
 for g,gp,_,v in pg: PG[g]=PG.get(g,[gp])+[v]
 MA={m:[(a,w) for a,m0,*w in am if m0==m] for m in MO}; Y={y:1 for _,y,_ in dv}; nY=len(Y); DV={(c,y):v*pd for c,y,v in dv}
 fn,fg=[[(x,y) for k,_,x,y in hy if k==t] for t in ("fn","fg")]; nd={a:(x,y) for k,a,x,y in hy if k=="nd"}
 nt,na,ag={},{},{}; wtc,wdc=CP["berseem"][7]*fc,CP["sorghum"][8]*fc
 for a,(c,y0,s0,c0,n0,p0,wk,wr) in A.items():
  g,p1,g0,*cv=CP[c]; ag[a]=g; f=min(fm,(g0*p1*y0*fc/pn/(n0 or 1))**(1/(1-g0)))**("R" in g and n0>0)
  ya,sa=y0*f**g0*fc,s0*f**g0*fc; A[a]=c,ya; bs=ya if "F" in g else sa
  na[a]=(c0+pn*n0*f+pp*p0)*(c0>0)+ro*sum(w[3] for a0,_,*w in am if a0==a)-p1*ya*("F" not in g)
  nt[a]=[(cv[3+s]*bs+wtc*w,cv[5+s]*bs+wdc*w,cv[3+s]*bs*("F" in g)+wtc*w) for s,w in ((0,wk),(1,wr))]
 CM={u:(p*(m-1),mu*e*b/p,g,p*g,s,q) for u,p,g,e,b,m,s,q in [(c,v[1],*v[3:6],bm,1,{a:y for a,(c0,y) in A.items() if c0==c}) for c,v in CP.items() if "C" in v[0]]+[(q,*w[:4],qm,-1,{l:AN[l][i] for l in AN}) for i,(q,w) in enumerate(PR.items())]}
 wd,sub={u:v[0] for u,v in CM.items()},sum(v[3] for v in CM.values())/fs
 nl={l:-sum(w[0]*AN[l][i] for i,w in enumerate(PR.values())) for l in AN}
 rk,cdw=-rr*(pk*nY/(nY-1)/2)**.5/nY/1000,-(dw*do+di)/dw/1000; V,O,R,umb=[],{},[],{}
 hf,hl=[f*sum(x*y for k,_,x,y in hy if k==h) for h,f in (("fh",fh),("lh",lh))]
 for gi,(g,(gp,*p)) in enumerate(PG.items()):
  q0=p[0]*aj/1000; fr,sa,ds="F" in gp,"S" in gp,"D" in gp; pmx=max(PM[g,m][0] for m in MO); d0,a5,a6=p[1]-p[2],p[5],p[6]
  fga,fgc,*iv=[sum(y0+(z-x0)*(y1-y0)/(x1-x0) for (x0,y0),(x1,y1) in zip(t,t[1:]) if x0<=z<x1) for t,z in [(fg,d0),(fg,dm*d0)]+[(fn,p[15+2*i]) for i in range(4)]]
  f0,f1=p[14]*iv[0]+p[16]*iv[1],p[18]*iv[2]+p[20]*iv[3]
  gv=[(2,None,None,.001),(3,None,None,0)]+[(x,0,None,0) for x in [0,1,4,*A,*CM,*AN]+([5,*MO] if fr else [])]+[((k,y),0,None,rk) for y in Y for k in (2,3)]+[((1,m),0,hl*q0*ls,0) for m in MO]+([(k,0,None,cdw) for k in (6,7)] if sa else [])
  yf={2:1,0:pr,1:pr,4:ri}|na|nl|wd|{(1,m):MO[m][0] for m in MO}|({5:wi}|{m:wo for m in MO} if fr else {})
  rw=[(yf,"=",0),({3:1,2:-1}|{u:v[4]*v[0] for u,v in CM.items()},"=",0),({a:1 for a in A if "S" in ag[a]},"<=",p[7]/1000),({"bullock":1,"cattle":-rp},"<=",0)]+[({a:DV[A[a][0],y] for a in A}|{(2,y):-1,(3,y):1},"=",0) for y in Y]+[({3:-v[1],u:1}|v[5],">=",(v[2]-v[1]*sub)*fp*q0) for u,v in CM.items()]+[({l:w*AN[l][j] for l in AN}|{a:-nt[a][s][k] for a in A}|q,"<=",0) for s in (0,1) for j,w,k,q in ((4,1,1,{s:-1}),(3,1,0,{}),(3,gr,2,{}))]
  grhs=-sum(b*(nd[n][1]+nd[g][1])*(nd[n][0]-nd[g][0])*nr/d/2e6 for g0,n,d,b in hy if g0==g)
  gw={a:rs*("I" in ag[a]) for a in A}
  for m,mv in MO.items():
   pv,ma=PM[g,m],MA[m]; rpe,dh,r0=pv[0]/pmx,pv[3]-p[2],pv[1]/a5; k0=pv[4]*pe*nr*dh; e,cs=1,0
   smb,sdm,swc,sfd=k0*f0/p[12],k0*f1/p[13],bt-al*rpe+mv[2],bt-al*rpe+mv[3]
   lmb,ldm,lwc,lfd=smb+p[8]*pv[0]*p[11]*1e-6,sdm+p[9]*pv[0]*p[10]*1e-6,swc+al*rpe+mv[4],sfd+al*rpe+mv[5]; lpg=gm*lwc
   for s0,l0 in ((smb,lmb),(sdm,ldm),(swc,lwc),(sfd,lfd)): cs+=e*s0; e*=1-l0
   if "U" in gp: umb[m]=lmb; grhs-=sum(PM[d,m][5] for d in PG if d!=g)*1000*um*smb
   rw+=[({a:w[1] for a,w in ma}|{"bullock":-mv[1]},"<=",0),({a:w[3] for a,w in ma}|{4:-rc},"<=",p[4]/1000),({a:w[2] for a,w in ma}|{l:AN[l][5] for l in AN}|{(1,m):-1},"<=",hf*q0*ls),({a:w[0] for a,w in ma},"<=",a6/1000)]
   wde=(pv[5]*(1-ds*um*umb[m])+pv[6])*1000; efr,sbi,efs=(1-dr-lfd)*r0*1000,pv[0]*(1-th)*fga,(1-dr)*sk*r0
   wco={a:max(0,w[4]-efr-sbi) for a,w in ma}
   if fr: wco[m]=-(1-lpg)*(1-lfd); gw[m]=gm*swc+(1-lpg)*sfd-1; rw.append(({m:1,5:-wc},"<=",p[3]/1000))
   rw.append((wco,"<=",wde*e))
   for a,w in ma: gw[a]-=efs*w[0]
   grhs+=(pv[0]*((p[8]+p[9])*fgc+a6*fga)-pv[2]-efs*a6)/1000-(1-dr)*sfd*pv[1]-efs*(a5-a6)-wde*cs
  if sa: gw[6],gw[7]=-1,1
  rw.append((gw,"=",grhs))
  for k,l,h,c in gv:
   n=f"{gi}{k}"; V.append(dict(name=n,type="continuous",lb=l,ub=h))
   if c: O[n]=c
  R+=[dict(name=f"{gi}{i}",coefficients={f"{gi}{k}":v for k,v in c.items()},sense=s,rhs=d) for i,(c,s,d) in enumerate(rw)]
 return dict(variables=V,objective=dict(sense="max",coefficients=O,constant=0),constraints=R)
