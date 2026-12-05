def build_model():
    pe,og,io,lb,lp,hc,pa=[read_csv_rows(f"data/{f}.csv")[1:] for f in "periods origins accounts employment workforce training parameters".split()]
    iv,cy,w6,mpc,dpc,cfdp,c68,i68,s68,r68,mps,g,acc,tlo,tup=[float(v) for _,v in pa]
    n=len(pe); m=n-2; H=range(n); T=range(1,m+1)
    ti={p:h for h,(p,*_) in enumerate(pe)}
    PE=[[float(x) for x in w] for _,*w in pe]
    O={o:[float(x) for x in w] for o,_,_,*w in og}
    ID=list(O); I,IM,IX=[[o for o,z,*_ in og if c in z] for c in "DMX"]
    imp,ro=IX[0],{o:float(r) for o,_,r,*_ in og if r}
    Z={(r,c):0. for _,r,_,_ in io for _,_,c,_ in io}
    M,Y,B,xj=dict(Z),dict(Z),dict(Z),{c:0. for _,c in Z}
    for k,r,c,v in io:
        fv=float(v)
        if k=="tm60": M[r,c]=fv; xj[c]+=fv
        elif k=="t68": Y[r,c]=fv
        else: B[r,c]=fv
    q={c:Y[c,"gvp"]/xj[c] for c in xj if xj[c] and c!="exp"}
    g8={i:(Y[i,"gvp"]-Y[i,"exp"])/sum(M[i,c]*q[c] for c in q) for i in ID}
    rt={(i,h):(1+ro.get(i,g8[i]**(1/cy)-1))**(iv*h) for i in ID for h in H}
    a={(i,j,h):rt[i,h]*g8[i]*M[i,j]/xj[j]-(i==j) for i in ID for j in I for h in T}
    cw,zw={i:g8[i]*(M[i,"gc"]*q["gc"]+M[i,"hc"]*q["hc"]) for i in ID},{i:g8[i]*M[i,"tc"] for i in ID}
    apc,apz=[{(i,h):w[i]*rt[i,h]/sum(w[u]*rt[u,h] for u in ID) for i in ID for h in H} for w in (cw,zw)]
    b={(i,j,h):rt[i,h]*B[i,j] for i in ID for j in I for h in range(m+1)}
    kp={(j,h):sum(b[i,j,h] for i in ID) for j in I for h in range(m+1)}
    L={(j,s):(float(e),1+float(p)/100,float(r)) for j,s,e,p,r in lb}
    S,ls,sst=[],{},{}
    for t,s,v,f in lp:
        h=ti[t]; ls[h,s],sst[h,s]=float(v),"U" in f
        if not h: S.append(s)
        if "A" in f: un=s
    HC,lng=[],{p:0 for p in S}
    for k,s0,l,p,v in hc:
        il,fv=int(l),float(v); HC.append((k,s0,il,p,fv))
        if k=="change" and fv and il+1>lng[p]: lng[p]=il+1
    z0,gm,pci=q["tc"]*sum(zw.values()),(1+g)**iv,(1+acc)**iv-1
    eu={(i,h):Y[i,"exp"]*(1+O[i][3]/100)**(iv*h) for i in IM for h in H}
    zl,gs=[z0*(1+tlo/100)**(iv*h) for h in H],[sum(gm**u for u in range(h)) for h in H]
    sp=[(k,0,None) for k in [(x,h) for h in T for x in I+[0,1,2]]+[(h,x) for h in range(m+1) for x in I+[-1]]+[(w,s,h) for w in (0,1,2) for s in S for h in range(1,n)]]
    sp+=[("c",-c68/gs[-1],None),((2,0),s68,s68)]+[(i+str(h),Y[i,"exp"]*(1+O[i][2]/100)**(iv*h),eu[i,h]) for i in IM for h in T]+[((3,h),zl[h],z0*(1+tup/100)**(iv*h)) for h in T]+[((4,h),0,PE[h][2]) for h in T]
    rows=[({(0,-1):1,**{(0,j):kp[j,0] for j in I}},"=",i68),({(4,h):1 for h in T},"<=",cfdp)]
    dim={i:eu[i,n-1]-eu[i,m] for i in IM}; dtot=sum(dim.values())
    for h in T:
        fn=PE[h][0]+PE[h][1]-r68; fd={(4,h):-1,**{(4,u):pci for u in range(1,h)}}
        for i in ID:
            co={**{(j,h):a[i,j,h] for j in I},**{(h,j):b[i,j,h] for j in I},(h,-1):b[i,"agri",h]/kp["agri",h],"c":apc[i,h]*gs[h]}
            if i==imp: rows+=[({**co,**fd,(1,h):-1,(3,h):-1},"=",fn-apc[i,h]*c68)]
            else:
                co.update({**{(0,u):O[i][1]*(dpc-(dpc-1)*(h-u)/m) for u in range(1,h+1)},**{(1,s,h):L[i,s][2] for s in S},(3,h):apz[i,h],(1,h):O[i][0]})
                if i in IM: co[i+str(h)]=1
                rows+=[(co,"<=",-apc[i,h]*c68),({(i,h):1,**{(u,i):-iv for u in range(h)}},"<=",Y[i,"gvp"])]
                if h==m: rows+=[({"c":apc[i,m]*gm**m,**{(m,j):(gm-1)*b[i,j,m]+iv*a[i,j,m] for j in I}},"<=",-O[i][0]*dtot-dim.get(i,0)-zl[-1]*apz[i,n-1]+zl[m]*apz[i,m])]
        rows+=[({(1,h):1-sum(O[i][0] for i in ID),**{i+str(h):-1 for i in IM},**{(0,u):-1 for u in range(1,h+1)}},"=",0),({**fd,**{(h,j):kp[j,h] for j in I},(h,-1):1,(2,h):-1},"=",fn),({(2,h):1-mps,(2,h-1):mps-1,"c":-mps*gm**(h-1)},"<=",0)]
    for h in range(1,n):
        al=1/((w6/(10*mpc))*L["agri",un][1]**(cy+iv*h)); w=min(h,m)
        for s in S:
            lr={j:(L[j,s][0]/Y[j,"gvp"])*L[j,s][1]**(-iv*h) for j in I}
            rq={(j,w):lr[j] for j in I}
            if h>m: rq.update({(m,j):iv*lr[j] for j in I})
            if s==un:
                rq.update({(u,-1):-al*iv for u in range(h)})
                if h<=m: rq[h,-1]=-al
                rows+=[(rq,">=",0)]
            co=dict(rq)
            for k,s0,l,p,v in HC:
                if s0==s:
                    if k=="dg": co[0,p,h]=-v
                    elif k=="ug": co[1,p,h]=-v*sst[h,p]
                    else:
                        for u in (range(1,h+1) if k=="change" else (h,)):
                            if u+1+l>lng[p] and u+l<n: co[2,p,u+l]=co.get((2,p,u+l),0)-v
            rows+=[(co,"<=",ls[h,s])]
    return dict(variables=[dict(name=str(k),type="continuous",lb=x,ub=y) for k,x,y in sp],objective=dict(sense="max",coefficients={"c":1},constant=c68),constraints=[dict(name=f"c{r}",coefficients={str(k):v for k,v in c.items()},sense=s,rhs=d) for r,(c,s,d) in enumerate(rows)])
