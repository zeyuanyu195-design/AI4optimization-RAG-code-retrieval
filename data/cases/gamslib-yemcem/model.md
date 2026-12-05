Sets
- I: plants; J: markets; T: periods (index o(t)), TE: expansion periods, TE(t)={tp in TE: o(tp)<=o(t)}
- M=MS union MP: kilns and mills; S: kiln sizes; P: processes; Commodities: CR, CI, CF, C=CF union CI

Parameters
- a(c,p), b(m,p), k0(m,i), site(i), klim(i), dd(j), fc(m), sz(s), pd(cr), pv(c), ebu, vbu, vibu, Kfix
- inv(m,s)=ref_cost(m)*(sz(s)/ref_size(m))^scale(m) (MS); inv_p(m)=ref_cost(m)/ref_size(m) (MP); rc(p)=-sum_cr a(cr,p)*pd(cr)
- mid(t)=y0+L*o(t); sig=rho/(1-(1+rho)^(-zeta)); dl(t)=(1+rho)^(yb-mid(t)); wk=1+theta_wc*r_wc; d(j,t)=D0*(1+g)^(mid(t)-yd)*dd(j)/100
- Road rates muf(i,j), muv(j), mue(i), mui(c,i)

Variables
- z(p,i,t), x(c,i,j,t), v(c,j,t), vi(c,i,t), e(c,i,t), h(m,i,te) >= 0 continuous; y(m,i,s,te) in {0,1} binary

Objective
- min sum_t dl(t) * (C_cap(t) + 0.001*wk*C_op(t) + 0.001*C_tr(t)), where C_cap(t) = sig*sum_{tp in TE(t)}(sum_{m,i,s} site(i)*inv(m,s)*y(m,i,s,tp) + sum_{m,i} site(i)*inv_p(m)*h(m,i,tp)), C_op(t) = sum_{p,i} rc(p)*z(p,i,t) + sum_{i,m} fc(m)*(k0(m,i)+sum_{tp in TE(t)} h(m,i,tp)) + sum_{c,j} pv(c)*v(c,j,t) + sum_{c,i} pv(c)*vi(c,i,t), and C_tr(t) sums muf*x + muv*v + (mue-r_exp)*e + mui*vi.

Constraints
- Balance: sum_p a(c,p)*z(p,i,t) + [c in CI]*vi(c,i,t) >= [c in CF]*(sum_j x(c,i,j,t) + e(c,i,t)), for all c, i, t
- Capacity: sum_p b(m,p)*z(p,i,t) <= k0(m,i) + sum_{tp in TE(t)} h(m,i,tp), for all m, i, t
- Kilns: h(m,i,te) = sum_s sz(s)*y(m,i,s,te) and sum_s y(m,i,s,te) <= 1 for all m in MS, i, te; y(q) = 1 for q in Kfix; sum_{m in MS}(k0(m,i)+sum_te h(m,i,te)) <= klim(i) for all i
- Demand & trade: sum_i x(c,i,j,t) + v(c,j,t) >= d(j,t) for all c in CF, j, t; sum_{c,i} e(c,i,t) <= ebu, sum_{c,j} v(c,j,t) <= vbu, sum_i vi(clinker,i,t) <= vibu for all t
