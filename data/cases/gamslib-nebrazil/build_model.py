def build_model():
 yl,tb,cr,fm,dm,lv,zn,pa=[[r[:k]+[float(x) for x in r[k:]] for r in read_csv_rows(f"data/{f}.csv")[1:]] for k,fs in ((4,"yields tables"),(2,"crops farms demand livestock"),(1,"zones parameters")) for f in fs.split()]
 dpm,fr,lpa,vet,mk,fw,sfs,pwf,pmx,pmn,nG=[v for _,v in pa]; nG=int(nG); T={k:[] for k,*_ in tb}
 for k,*r in tb: T[k].append(r)
 ZP={z:w for z,*w in zn}; CP={c:w for c,*w in cr}; CL=[c for c,v in CP.items() if "L" in v[0]]
 FM={(z,f):(n/1000,fs0,sh>0,ph) for z,f,n,fs0,sh,ph in fm}
 S=[s for s,_,_,a in T["so"] if a]; DT={s:d for s,d,_,a in T["so"] if a and d}
 LC={(z,s,f):v for z,s,f,v in T["ld"] if s in S}; LCC={(z,s,c):v for z,s,c,v in T["lc"]}; PFM={(s,p):v for s,p,_,v in T["pf"]}
 DR={d:1 for _,_,d,_ in T["cb"]}; CB={(c,z,d):v for c,z,d,v in T["cb"]}
 YL={(c,p,s,z):v/1000 for c,p,s,z,v in yl}; P={p:1 for _,p,*_ in yl}
 LB={(p,z,m):v for p,z,m,v in T["lb"]}; M={m:v for m,_,_,v in T["mo"]}
 SW={(st,z):v for st,z,_,v in T["wt"]}; TY={t:1 for _,_,t,_ in T["rv"]}; CRV={(st,c,t):v for st,c,t,v in T["rv"]}
 tx=sum(v[1] for v in CP.values()); CPL={(c,p) for c in CL for p in P if any(YL.get((c,p,s,z),0) and LCC.get((z,s,c),0) for s in S for z in ZP)}
 PL={p for _,p in CPL}; gv,gr=[],[]
 for z,(sel,plv,rls,tw,pw0,vsc,sps) in ZP.items():
  if not sel: continue
  FZ=[f for zz,f in FM if zz==z]; PZ=list({(p,s):1 for _,p,s,z0,_ in yl if z0==z}); R={r:w for z0,r,*w in lv if z0==z}
  QD={c:(q,1000*p0) for c,z0,q,p0 in dm if z0==z}; CN=[c for c,(q,_) in QD.items() if q>0]
  YX={c:[(x,y) for x in PZ if (y:=YL.get((c,x[0],x[1],z)))] for c in CP}; CPZ=[c for c,v in YX.items() if v]
  pc={p:sum(v for p0,z0,_,v in T["tc"] if p0==p and z0==z) for p in P}
  sw=[(st,v) for (st,zz),v in SW.items() if zz==z]; wsz=sum(v for _,v in sw); dv={}
  for c in CPZ:
   rz=[sum(v*CRV.get((st,c,t),0) for st,v in sw)/wsz for t in TY]; rm=sum(rz)/len(TY)
   for t,rv in (zip(TY,rz) if rm else ()): dv[c,t]=QD.get(c,(0,0))[1]*(rv/rm-1)
  for f in FZ:
   fn,fs0,sh,ph=FM[z,f]; U=(0,1)[:1+sh]
   fv=[((0,x),None,-pc[x[0]]) for x in PZ]+[(r,None,plv-vet-v[2]) for r,v in R.items()]+[((u,d),None,vsc) for u in U for d in DR]+[((k,m),u,-w/dpm) for m in M for k,u,w in ((5,dpm*fn*fs0,fw),(6,None,tw))]+[(7,None,-pw0*pwf)]+[(k,None,0) for k in [(1,x) for x in PZ]*sh+[s for s in DT if LC.get((z,s,f))]+[(u,c) for u in U for c in CPZ]+[11]*sh]+([((k,t),None,-ph/len(TY)) for t in TY for k in (12,13)] if ph else [])
   frw=[({(u,d):1 for d in DR}|({11:-1} if u else {}),"=",0 if u else fn) for u in U]
   for s in S:
    if a0:=LC.get((z,s,f)):
     frw.append(({(0,(p,s)):(1 if p not in PL else -PFM.get((s,p),0)) for p,s0 in PZ if s0==s}|({s:1} if s in DT else {})|{s0:-1 for s0,d in DT.items() if d==s and LC.get((z,s0,f))}|{r:v[s!="medium"] for r,v in R.items() if s!="good"},"<=",(1-sum(LCC.get((z,s,c),0) for c in CL)/100)*fn*a0))
     frw+=[(co,"<=",fn*a0*LCC.get((z,s,c),0)/100) for c in CL if (co:={(0,(p,s)):1 for p,s0 in PZ if s0==s and (c,p) in CPL})]
   for c in CPZ:
    sp,yx=CP[c][3],YX[c]
    for u in U: frw.append(({(u,c):-1}|{(u,d):-CB.get((c,z,d),0) for d in DR}|({(1,x):(1-sp)*y for x,y in yx} if u else {(0,x):y for x,y in yx}|({(1,c):mk}|{(1,x):-(1-sp)*y for x,y in yx} if sh else {})),">=",0))
   for m,lm in M.items():
    lx=[(x,v) for x in PZ if (v:=LB.get((x[0],z,m)))]
    frw.append(({(5,m):-1,(6,m):-1,7:-dpm}|{(0,x):v for x,v in lx}|{r:lpa+v[1]*lm for r,v in R.items()}|({(1,x):-v for x,v in lx} if sh else {}),"<=",0))
    if sh: frw.append(({11:-dpm*sfs}|{(1,x):v for x,v in lx},"<=",0))
   if sh: frw.append(({(1,x):1 for x in PZ}|{11:-sps},"=",0))
   if ph: frw+=[({(12,t):-1,(13,t):1}|{(0,c):dv.get((c,t),0) for c in CPZ}|({(1,c):(1-mk)*dv.get((c,t),0) for c in CPZ} if sh else {}),"=",0) for t in TY]
   gv+=[((z,f,k),u,o) for k,u,o in fv]; gr+=[({(z,f,k):v for k,v in c.items()},s,b) for c,s,b in frw]
  gr+=[({(z,f,(6,m)):1/dpm for f in FZ}|{(z,f,7):1 for f in FZ}|{(z,f,11):sfs for f in FZ if FM[z,f][2]},"<=",rls) for m in M]
  for c in CN:
   q0,pr=QD[c]; g0,ex,eg,_=CP[c]; bs=ex/tx; bt=pr/q0/(-eg*(bs-(1-bs*eg)/fr)); al=pr-bt*q0
   qs=[((pmx+(pmn-pmx)*g/(nG-1))*pr-al)/bt/1000 for g in range(nG)]; gv+=[((z,c,g),None,al*qs[g]+500*bt*qs[g]**2) for g in range(nG)]+([((z,c,"x"),None,pr)] if "X" in g0 else [])
   gr+=[({(z,c,g):qs[g] for g in range(nG)}|({(z,c,"x"):1} if "X" in g0 else {})|{(z,f,(0,c)):-1 for f in FZ}|{(z,f,(1,c)):mk-1 for f in FZ if FM[z,f][2]},"=",0),({(z,c,g):1 for g in range(nG)},"=",1)]
 return dict(variables=[dict(name=str(k),type="continuous",lb=0,ub=u) for k,u,_ in gv],objective=dict(sense="max",coefficients={str(k):.001*o for k,_,o in gv if o},constant=0),constraints=[dict(name=f"c{i}",coefficients={str(k):v for k,v in c.items()},sense=s,rhs=b) for i,(c,s,b) in enumerate(gr)])
