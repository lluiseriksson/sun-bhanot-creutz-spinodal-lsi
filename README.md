# Spinodal Universality Dichotomy and Sharp 8-Dimensional Spectral-Gap vs. Log-Sobolev Separation for Higher-Rank $\mathrm{SU}(N)$ Bhanot–Creutz Lattice Yang–Mills Plaquette Measures

**Author:** Lluis Eriksson (Independent Researcher, Östersund, Sweden; `editor@airr.science`)  
**License:** MIT (code, Lean 4.36.0 proofs, tests) / CC-BY-4.0 (manuscript)

---

## Main Results

We establish the higher-rank spinodal universality classification for the $\mathrm{SU}(N)$ ($N \ge 2$) mixed fundamental–adjoint (Bhanot–Creutz) single-plaquette Gibbs measure $\mathrm{d}\mu_{\beta_F, \beta_A}^{(N)}(g) \propto \exp(\beta_F \operatorname{Re}\mathrm{Tr}(g) + \beta_A |\mathrm{Tr}(g)|^2)\,\mathrm{d}\mathrm{Haar}_{\mathrm{SU}(N)}(g)$ and prove sharp two-sided 8-dimensional scaling across the super-spinodal, spinodal, and metastable regimes of $\mathrm{SU}(3)$:

1. **All-$N$ Critical-Point Theorem, Local $A_3$/$A_2$ Dichotomy, & Sharp $N \le 3$ Unimodality Threshold (Theorem 1.1):**
   - Every critical point of $V_{\beta_F, \beta_A}^{(N)}$ either satisfies $2\beta_A \mathrm{Tr}(g) + \beta_F = 0$ or has at most two distinct eigenvalues.
   - At each center element $\zeta_k I = e^{2\pi i k/N} I$, $\mathrm{Hess}_K V(\zeta_k I) = (2N\beta_A + \beta_F \cos\frac{2\pi k}{N}) g_K$, defining exact center-spinodal lines $\alpha_c(N, k) = -\frac{2N}{\cos(2\pi k/N)}$ ($\cos\frac{2\pi k}{N} < 0$).
   - **Real antipode (local $A_3$ quartic, even $N \ge 2$, $\beta_F = 2N\beta_A$):** $\mathrm{Tr}(H^3)$ vanishes and $\mathrm{Tr}(H^4)$ cancels identically across all $N$, leaving $-\frac{\beta_A}{4}(\mathrm{Tr}\,H^2)^2$ (radial-bump lower bounds $C_{\mathrm{P}} \ge c_1(N)\beta_A^{-1/2}$, $C_{\mathrm{LS}} \ge c_2(N)\beta_A^{+1/2}$).
   - **Complex center (local $A_2$ cubic, $N \ge 3$, $\sin\frac{2\pi k}{N} \neq 0$, starting at $\mathrm{SU}(3)$ $\beta_F = 12\beta_A$):** $\frac{N}{3}\tan(\frac{2\pi k}{N})\beta_A \mathrm{Tr}(H^3)$ survives (radial-bump lower bounds $C_{\mathrm{P}} \ge c_1(N, k)\beta_A^{-2/3}$, $C_{\mathrm{LS}} \ge c_2(N, k)\beta_A^{+1/3}$).
   - **Sharp rank threshold ($N \le 3$ vs. $N \ge 4$):** For every $N \ge 4$, $\cos\frac{2\pi}{N} \ge 0$ preserves $\zeta_1 I, \zeta_{N-1} I$ as strict metastable local minima across all $\beta_F, \beta_A > 0$, forcing exponential growth of $C_{\mathrm{P}}, C_{\mathrm{LS}}$ along every first-quadrant ray (so the polynomial bump lower bounds are strictly non-sharp for $N \ge 4$); only $N = 2$ ($A_3$ quartic) and $N = 3$ ($A_2$ cubic) admit a strictly unimodal spinodal critical line.
   - **Unconditional 2D open-box transfer:** $C_{\mathrm{P}}^{\mathrm{inv}}(\Lambda_L) \ge \frac{1}{4} C_{\mathrm{P}}^{\mathrm{class}}(\mu^{(N)})$ and $C_{\mathrm{LS}}^{\mathrm{inv}}(\Lambda_L) \ge \frac{1}{4} C_{\mathrm{LS}}^{\mathrm{class}}(\mu^{(N)})$ for every $L \ge 1$.
2. **Universal Compact-Manifold Defective-LSI-to-Rothaus & Zero-Cross-Term Lyapunov Bounds (Theorem 1.2):**
   - On $\mathrm{SU}(N)$, $C_{\mathrm{LS}}(\mu_V) \le \frac{2}{N} + (1 + \frac{1}{2}\mathrm{osc}(V) + \frac{1}{N}\max(\Delta_K V - \frac{1}{2}|\nabla_K V|^2)) C_{\mathrm{P}}(\mu_V)$.
   - For $W = \exp(\frac{1}{2}V - \psi)$, $\mathcal{L}W / W = \frac{1}{4}|\nabla_K V|^2 - \frac{1}{2}\Delta_K V + \Delta_K\psi - |\nabla_K\psi|^2$ has zero cross terms.
3. **Complete Sharp Two-Sided 8-Dimensional $\mathrm{SU}(3)$ Super-Spinodal & Cubic Spinodal Separation (Theorem 1.3):**
   - Via the exact Cayley–Hamilton isotropic cubic-gradient identity $|\nabla_K(\mathrm{Tr}\,H^3)|^2 = \frac{3}{2}(\mathrm{Tr}\,H^2)^2$ and the global cutoff-free rational Lyapunov function $\psi(g) = \varepsilon_0(\frac{Ms_1}{1+Ms_1} + \frac{Ms_2}{1+Ms_2})$ ($M = c_M \beta_A^{2/3}$), uniformly across $\beta_A \ge 1$, $d = \beta_F - 12\beta_A \ge 0$:
     $$C_{\mathrm{P}}(\mu_{\beta_F, \beta_A}^{(3)}) \asymp \frac{1}{\beta_A^{2/3} + d}, \qquad C_{\mathrm{LS}}(\mu_{\beta_F, \beta_A}^{(3)}) \asymp \frac{\beta_F}{\beta_A^{2/3} + d}.$$
   - Right along the strictly unimodal $\mathrm{SU}(3)$ spinodal line $\beta_F = 12\beta_A$, $C_{\mathrm{P}} \asymp \beta_A^{-2/3} \to 0$ simultaneously with $C_{\mathrm{LS}} \asymp \beta_A^{+1/3} \to +\infty$ ($C_{\mathrm{LS}}/C_{\mathrm{P}} \asymp \beta_A$ without metastability).
4. **Exact $\mathrm{SU}(3)$ Piecewise Arrhenius Depth & First-Order $\mathbb{CP}^2$ Saddle Switch (Theorem 1.4):**
   - Across $\beta_A > 0$, $\beta_F < 12\beta_A$, $\lim_{\lambda \to \infty} \frac{1}{\lambda}\log C_{\mathrm{P}} = \lim_{\lambda \to \infty} \frac{1}{\lambda}\log C_{\mathrm{LS}} = m(V)$ equals $\frac{(12\beta_A - \beta_F)^3}{216\beta_A^2}$ on $0 \le \beta_F < 12\beta_A$, switches at $\beta_F = 0$ ($V(c_\star) - V(\mathbb{CP}^2) = -\frac{\beta_F(\beta_F - 18\beta_A)^2}{216\beta_A^2}$), and equals $8\beta_A + \frac{|\beta_F|}{2}$ on the entire second quadrant $\beta_F < 0, \beta_A > 0$.

---

## Certified Numerical Highlights (`certificates/report.json`)

- **Lean 4.36.0 (`lean/SUNBhanotCreutzSpinodalLSI.lean`):** `15/15` constructive pure-`Init` cleared-denominator algebraic regroupings, factorizations, and rational-arithmetic checks (`[propext, Quot.sound]` only; `0 sorryAx`, `0 Classical.choice`, `0 Lean.ofReduceBool`).
- **3D Compact-Complement Interval Branch-and-Bound ($K \times [0, 1]$, $s_k \ge \frac{1}{8}$):** `149,542` boxes processed, `0` uncertified boxes, certifying $c_\star = \frac{1}{100}$ and $\eta_\star = \frac{1}{40}$.
- **$\mathrm{SU}(3)$ Cubic Spinodal Bump ($\beta_F = 12\beta_A$, $\rho = \frac{1}{4}\beta_A^{-2/3}$, zero external criteria):**
  - $\beta_A = 10$: $\beta_A^{2/3} C_{\mathrm{P}} \ge 0.000865$, $C_{\mathrm{LS}}/\beta_A^{1/3} \ge 0.022214$, $\mathrm{Ent}/(2\beta_A\mathrm{Var}) \ge 25.660809$
  - $\beta_A = 40$: $\beta_A^{2/3} C_{\mathrm{P}} \ge 0.000870$, $C_{\mathrm{LS}}/\beta_A^{1/3} \ge 0.023209$, $\mathrm{Ent}/(2\beta_A\mathrm{Var}) \ge 26.654136$
  - $\beta_A = 160$: $\beta_A^{2/3} C_{\mathrm{P}} \ge 0.000865$, $C_{\mathrm{LS}}/\beta_A^{1/3} \ge 0.023298$, $\mathrm{Ent}/(2\beta_A\mathrm{Var}) \ge 26.909172$
  - $\beta_A = 640$: $\beta_A^{2/3} C_{\mathrm{P}} \ge 0.000897$, $C_{\mathrm{LS}}/\beta_A^{1/3} \ge 0.024199$, $\mathrm{Ent}/(2\beta_A\mathrm{Var}) \ge 26.976033$
- **$\mathrm{SU}(3)$ Metastable & $\mathbb{CP}^2$-Saddle Switch ($\beta_A = 20$):** exact barriers `180`, `170`, `160`, `67.5`, `20`, `2.5` at $\beta_F \in \{-40, -20, 0, 60, 120, 180\}$, with certified $\log C_{\mathrm{P}} \ge 114.463597, 106.847230, 99.271161, 23.612354$ (and $\log C_{\mathrm{LS}} \ge 28.417857$ at $\beta_F = 60$).
- **Payload SHA-256:** `4149a335c9aaa69428c5c3228f419daf3d5b37c56f879ee8adf9551d9c357e47` (`AST_AUDIT = [0, 0, 0, 0]`, `7/7 pytest -v -W error`).

---

## Reproducing Locally

```bash
cd lean
lake build
lake env lean AuditAxioms.lean > audit_axioms_output_check.txt
diff -u audit_axioms_output.txt audit_axioms_output_check.txt
cd ..
python3 scripts/verify_zero_float.py
pytest -v -W error
```
