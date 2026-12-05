Sets
- I = 0..nI-1: customers (num_customers); S1 = 0..n1-1, S2 = 0..n2-1: tier-1/2 sites; F = 0..n1+n2-1: all sites (S1 then S2)
- K = 0..k_max, KP = 1..k_max: interdiction levels (k_max)

Parameters
- th, sg, al, be, ga, ap, bp, gp: demand/referral shares and transport/outsourcing costs (global_parameters)
- B (total_interdiction_budget); h1_k, h2_k, d1_k, d2_k with h_0 = d_0 = 0 (interdiction_parameters)
- z_i (customers.demands); c1_j (level1_facilities.capacity_type1); cs1_j, cs2_j (level2_facilities.capacity_type1, capacity_type2)
- l1_ij, l2_ij (customer_to_level1_facility, customer_to_level2_facility); lf_jf (level1_to_level2_facility for j < n1; Euclidean on level2_facilities coordinates for j >= n1)
- M = 2*max(ap + sg*gp, bp, gp)

Variables
- x_jk in {0,1} for all j in F, k in K
- u1_ij >= 0 (I x F), u2_ij >= 0 (I x S2), u3_jf >= 0 (F x S2), o1_i, o2_i >= 0 (I), o3_j >= 0 (F): primal flows/outsourcing
- lam_i <= ap + sg*gp, mu_i <= bp (I), nu_j <= gp (F) free below; -M <= pi_j <= 0 (S1); -M <= rho_j, tau_j <= 0 (S2): duals
- -M <= w1_jk <= 0 (S1 x KP), -M <= w2_jk, w3_jk <= 0 (S2 x KP): linearized x*pi, x*rho, x*tau

Objective
- max D = sum_{i in I} z_i*(th*lam_i + (1-th)*mu_i) + sum_{j in S1} c1_j*(pi_j - sum_{k in KP} d1_k*w1_jk) + sum_{j in S2} [cs1_j*(rho_j - sum_{k in KP} d2_k*w2_jk) + cs2_j*(tau_j - sum_{k in KP} d2_k*w3_jk)]

Constraints
- Leader: sum_{k in K} x_jk = 1 for all j in F; sum_{j in S1, k in K} h1_k*x_jk + sum_{j in S2, k in K} h2_k*x_{n1+j,k} <= B
- Duals: lam_i - sg*nu_j + pi_j <= al*l1_ij for all (i,j) in I x S1; lam_i - sg*nu_{n1+j} + rho_j <= be*l2_ij, mu_i + tau_j <= be*l2_ij for all (i,j) in I x S2; nu_j + tau_f <= ga*lf_jf for all (j,f) in F x S2
- McCormick (w1_jk = x_jk*pi_j on S1 x KP; w2_jk = x_{n1+j,k}*rho_j, w3_jk = x_{n1+j,k}*tau_j on S2 x KP): w - y - M*x >= -M, w - y + M*x <= M, w + M*x >= 0
- Balances: sum_{j in F} u1_ij + o1_i = th*z_i, sum_{j in S2} u2_ij + o2_i = (1-th)*z_i for all i in I; sg*sum_{i in I} u1_ij - sum_{f in S2} u3_jf - o3_j = 0 for all j in F
- Capacities: sum_{i in I} u1_ij + c1_j*sum_{k in KP} d1_k*x_jk <= c1_j for all j in S1; sum_{i in I} u1_{i,n1+j} + cs1_j*sum_{k in KP} d2_k*x_{n1+j,k} <= cs1_j, sum_{i in I} u2_ij + sum_{f in F} u3_fj + cs2_j*sum_{k in KP} d2_k*x_{n1+j,k} <= cs2_j for all j in S2
- Strong duality: sum_{i in I, j in S1} al*l1_ij*u1_ij + sum_{i in I, j in S2} be*l2_ij*(u1_{i,n1+j} + u2_ij) + sum_{j in F, f in S2} ga*lf_jf*u3_jf + sum_{i in I} ((ap + sg*gp)*o1_i + bp*o2_i) + sum_{j in F} gp*o3_j - D = 0
