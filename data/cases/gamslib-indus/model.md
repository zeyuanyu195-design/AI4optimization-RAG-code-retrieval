Sets
- G (polygons: poly, grp): F, S, U, D; C (crops: crop, grp): CF, CR, CI, CC, CS; A (activities: act, crop), AS, AI⊂A
- L (animals: bullock o, cattle k), Q (products), U=CC∪Q; M (months); S={0,1}; T (deviations: year)

Parameters
- fc..rs (parameters: value); pr..dr (crops, products); y0..wr (activities); Lₐₘ, Bₐₘ, Hₐₘ, Tₐₘ, Wₐₘ (monthly: land..wat); dvₐₜ (deviations: dev); bm..lb (animals)
- Derived costs, wedges, LES, feeds, caps, hydrology, weights (months, polygons, weather, hydro)

Variables (≥0; g∈G omitted)
- y,v∈ℝ; xₐ(A), bᵤ(U), hₗ(L), pₛ(S), r, dₜ,nₜ(T), eₘ≤Eₘ(M); w,tₘ(F); u,j(S)

Objective
- max Σ_G (0.001 y + rk Σₜ(dₜ + nₜ) + [S]cdw(u + j))

Constraints (∀g∈G)
- y + Σₐ naₐ xₐ + Σₗ nlₗ hₗ + Σᵤ wdᵤ bᵤ + Σₘ wageₘ eₘ + pr Σₛ pₛ + ri r + [F](wi w + wo Σₘ tₘ) = 0
- v - y + Σᵤ sᵤ wdᵤ bᵤ = 0; Σ_AS xₐ ≤ sr/1000; hₒ ≤ rp hₖ
- Σₐ dvₐₜ xₐ - dₜ + nₜ = 0 ∀t∈T; Σᵢ syᵤᵢ qᵢ + bᵤ - bcᵤ v ≥ αᵤ ∀u∈U
- Σₗ tnₗ hₗ ≤ Σₐ ntₐₛ₀ xₐ, Σₗ prₗ hₗ - pₛ ≤ Σₐ ntₐₛ₁ xₐ, gr Σₗ tnₗ hₗ ≤ Σₐ ntₐₛ₂ xₐ ∀s∈S
- Σₐ Bₐₘ xₐ ≤ bpₘ hₒ, Σₐ Tₐₘ xₐ - rc r ≤ tr/1000, Σₐ Hₐₘ xₐ + Σₗ lbₗ hₗ - eₘ ≤ Fₘ ∀m∈M
- Σₐ Lₐₘ xₐ ≤ al/1000, Σₐ wnₐₘ xₐ - [F]teₘ tₘ ≤ wrₘ, tₘ - wc w ≤ tw/1000 (F) ∀m∈M
- Σₐ(rs[a∈AI] - Σₘ efₘ Lₐₘ)xₐ + [F]Σₘ tsₘ tₘ - [S](u - j) = gr₀
