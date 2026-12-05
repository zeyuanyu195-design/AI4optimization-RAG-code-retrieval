Sets
- ZZ (zones, Z={sel=1}); C (crops: CL, CX, CN, CP); F (farms: FZ, SH); S (tables: so, SW)
- P (yields: XP, Lₖ); R (livestock); M, I, T (tables: mo, cb, rv); O={0..nG-1}

Parameters
- Scalars (parameters); zone, farm, crop, yield, livestock inputs (zones, farms, crops, yields, livestock)
- Derived land, cycle, bundle, labor, cost, Frisch-step, and risk coefficients (tables, demand)

Variables (≥0; z∈Z omitted; u,g,q,n on SH, w on SW, eₖ on CX)
- xₐₑ,uₐₑ(XP), hᵣₑ(R), wₛₑ(S), bᵢₑ,gᵢₑ(I), sₖₑ,qₖₑ(CP), nₑ, dₑₜ,vₑₜ(T), fₑₘ≤Fₑ, tₑₘ(M), pₑ ∀e∈FZ; rₖₒ(O), eₖ ∀k∈CN

Objective
- max Σ_Z [Σₖ(Σₒ wsₖₒ rₖₒ + 0.001 prₖ eₖ) + 0.001 Σₑ(Σᵣ(plv-vet-ratᵣ)hᵣₑ + vsc Σᵢ(bᵢₑ+gᵢₑ) - Σₐ pcₐ xₐₑ - Σₘ(fw·fₑₘ+tw·tₑₘ)/dpm - pw·pₑ - (φₑ/|T|)Σₜ(dₑₜ+vₑₜ))]

Constraints (∀z∈Z)
- Σₐ cₐ xₐₑ + wₛₑ - w⁻ₛₑ + Σᵣ lioₛᵣ hᵣₑ ≤ (1-lcctₛ)fnₑ Lₛₑ ∀e∈FZ, s∈S (Lₛₑ>0)
- Σ_Lₖ xₐₑ ≤ fnₑ Lₛₑ lccₛₖ/100 ∀e∈FZ, s∈S, k∈CL (active); Σᵢ bᵢₑ = fnₑ ∀e∈FZ
- Σₐ yₖₐ(xₐₑ - (1-sprₖ)uₐₑ) + mk·qₖₑ - sₖₑ - Σᵢ cbₖᵢ bᵢₑ ≥ 0 ∀e∈FZ, k∈CP
- (1-sprₖ)Σₐ yₖₐ uₐₑ - qₖₑ - Σᵢ cbₖᵢ gᵢₑ ≥ 0 ∀e∈SH, k∈CP
- Σₐ lbₐₘ(xₐₑ - uₐₑ) + Σᵣ llᵣₘ hᵣₑ - fₑₘ - tₑₘ - dpm·pₑ ≤ 0 ∀e∈FZ, m∈M
- Σₐ lbₐₘ uₐₑ ≤ dpm·sfs·nₑ ∀m, Σₐ uₐₑ = sps·nₑ, Σᵢ gᵢₑ = nₑ ∀e∈SH
- Σₑ(tₑₘ/dpm + pₑ + sfs·nₑ) ≤ rls ∀m∈M; Σₖ dvₖₜ(sₖₑ + (1-mk)qₖₑ) - dₑₜ + vₑₜ = 0 ∀e∈FZ(φₑ>0), t∈T
- Σₒ qsₖₒ rₖₒ + eₖ - Σₑ(sₖₑ + (1-mk)qₖₑ) = 0, Σₒ rₖₒ = 1 ∀k∈CN
