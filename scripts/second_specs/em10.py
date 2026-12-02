"""Engineering Math: random walks to the Fokker-Planck equation, with the derivations (Dec 2026, Kevin's topic list:
1-D random walk, continuous random walk, master equation, its continuous limit, Fokker-Planck, drift/advection/
transport, diffusion/fluctuation; "derivations for all"). A house list on that topic list: no published standard
was read for it. Each objective has a step-by-step recall item (which step comes next and why), a calculation where
one exists, and a derive-on-paper card whose worked steps are the answer (self-graded, nothing checks it).
Calculations are verified along another route: drift and diffusion coefficients as derivatives of the walk's
characteristic function, steady states by solving the balance equations, relaxation by a matrix exponential or
trace, moments by integrating or summing the distribution."""
from opl_dsl import Q

FILE, FRAMEWORK = "em-fokker-planck", "engineering-math"
MC = ["{{o1}}", "{{o2}}", "{{o3}}", "{{o4}}"]
RW = "pde.random-walk"
K, U, SS = "Symbol('k')", "Symbol('u')", "Symbol('s')"

TOPICS = {"11.3": "Master equation and Fokker-Planck"}


class D(Q):
    """a derivation done on paper and compared with the worked steps (self-graded)"""
    def __init__(self, name, prompt, steps):
        Q.__init__(self, name, RW, prompt, pace="workout")
        self.steps = steps

    def to_yaml(self):
        return {"template": self.name, "skill": self.skill, "pace": "workout", "prompt": self.prompt,
                "parts": [{"ask": "Derive it on paper, then compare", "label": "a", "draw": True, "explain": self.steps}]}


def mc(name, rows, pace="recall"):
    """rows: (question, right, wrong, wrong, wrong, why)"""
    return Q(name, RW, "{{q}}", pace=pace,
             cases=[{"q": q, "o1": a, "o2": b, "o3": c, "o4": d, "ex": ex} for q, a, b, c, d, ex in rows],
             choice=MC, correct="0", verify="authored", explain="{{ex}}")


OBJS = [
    ("EM-11.2.D", [], "Derive the binomial distribution and the mean and variance of a 1-D random walk from independent steps.",
     "x = a Σ sᵢ with sᵢ = ±1: ⟨x⟩ = Na(p − q), Var x = 4Npqa² because independent steps add their variances; P(m, N) = C(N, n₊) p^n₊ q^n₋ with n₊ = (N + m)/2."),
    ("EM-11.2.E", [], "Write the walk's one-step recursion and derive the drift-diffusion equation from it by Taylor expansion, then solve it for a point start.",
     "P(x, t + τ) = pP(x − a, t) + qP(x + a, t); expand to first order in τ and second in a: ∂P/∂t = −v ∂P/∂x + D ∂²P/∂x² with v = (p − q)a/τ, D = a²/2τ; a point start gives a Gaussian of variance 2Dt."),
    ("EM-11.3.A", [], "Derive the master equation as gain minus loss, and solve a two-state system for its steady state and relaxation rate.",
     "dPₙ/dt = Σₘ (Wₙₘ Pₘ − Wₘₙ Pₙ), from Chapman-Kolmogorov over a short time; columns of the rate matrix sum to zero; two states: P₁ = k₂₁/(k₁₂ + k₂₁), relaxation rate k₁₂ + k₂₁."),
    ("EM-11.3.B", [], "Write a one-step (birth-death) master equation, derive the equation for the mean and the steady state by detailed balance.",
     "dPₙ/dt = gₙ₋₁Pₙ₋₁ + rₙ₊₁Pₙ₊₁ − (gₙ + rₙ)Pₙ; zero net flow between n and n + 1 gives Pₙ₊₁/Pₙ = gₙ/rₙ₊₁; constant birth k and death γn give a Poisson distribution with mean k/γ."),
    ("EM-11.3.C", [], "Take the continuous limit of a master equation (Kramers-Moyal expansion) to get the Fokker-Planck equation, with drift and diffusion from the jump moments.",
     "Expand W(x − r; r)P(x − r) in the jump r and stop at second order: ∂P/∂t = −∂(a₁P)/∂x + ½ ∂²(a₂P)/∂x², a₁ = ∫ r W dr, a₂ = ∫ r² W dr; for hops of ±a at rates W₊, W₋: a₁ = a(W₊ − W₋), a₂ = a²(W₊ + W₋)."),
    ("EM-11.3.D", [], "Write the Fokker-Planck equation as a continuity equation, and derive its stationary solution, the moment equations and the Ornstein-Uhlenbeck results.",
     "∂P/∂t = −∂J/∂x, J = AP − ∂(DP)/∂x; zero flux gives P ∝ exp(∫A/D dx); for A = −κx, constant D: ⟨x⟩ = x₀e^(−κt), stationary variance D/κ."),
    ("EM-11.3.E", [], "Derive the diffusion equation for a walk with a continuous distribution of jump lengths (Einstein's argument), and for jumps at random times.",
     "P(x, t + τ) = ∫P(x − Δ, t)φ(Δ)dΔ with φ even: D = ⟨Δ²⟩/2τ; jumps of ±a at total rate ν give ⟨x²⟩ = νa²t, so D = νa²/2; a Langevin step dx = v dt + √(2D) dW gives the same equation."),
    ("EM-11.3.F", [], "Derive the advection-diffusion (drift-diffusion) equation from conservation and a flux law, and use its moving Gaussian solution and the Péclet number.",
     "∂c/∂t + ∂J/∂x = 0 with J = vc − D ∂c/∂x; a point release is a Gaussian centred at vt with variance 2Dt; Pe = vL/D compares transport by drift with transport by diffusion; drift wins beyond L ~ 2D/v."),
    ("EM-11.3.G", [], "Connect diffusion to fluctuation: relative fluctuations of a count, the Einstein relation between D and friction, and noise strength in the Langevin picture.",
     "A Poisson count has variance = mean, so σ/⟨n⟩ = 1/√⟨n⟩; zero flux against the Boltzmann distribution forces D = k_BT/γ; the same collisions cause both friction and spreading."),
]

NEEDS = {
    "EM-11.2.D": ["EM-11.2.A"], "EM-11.2.E": ["EM-11.2.D", "EM-11.2.B"], "EM-11.3.A": ["EM-11.2.E"],
    "EM-11.3.B": ["EM-11.3.A"], "EM-11.3.C": ["EM-11.3.B"], "EM-11.3.D": ["EM-11.3.C"],
    "EM-11.3.E": ["EM-11.2.E"], "EM-11.3.F": ["EM-11.3.D"], "EM-11.3.G": ["EM-11.3.D"],
}

ADD = [
    # ── 11.2.D the walk's statistics, derived ───────────────────────────────────────────────────────────────
    ("EM-11.2.D", mc("rw-moment-steps", [
        ("A walk is x = a(s₁ + … + s_N), each sᵢ = +1 with probability p and −1 with probability q. What is the mean of one sᵢ?", "p − q", "p + q", "pq", "0 always", "$\\langle s\\rangle = (+1)p + (-1)q = p - q$"),
        ("For one step sᵢ = ±1 with probabilities p and q, what is the variance of sᵢ?", "4pq", "pq", "p − q", "1", "$\\langle s^2\\rangle = 1$, so Var $= 1 - (p-q)^2 = (p+q)^2 - (p-q)^2 = 4pq$"),
        ("Why is the variance of an N-step walk N times the variance of one step?", "The steps are independent, so the cross terms average to zero", "The steps are equally likely left and right", "N is large", "The walk is one-dimensional", "Var of a sum = sum of variances + covariances, and independent steps have zero covariance"),
        ("To end at site m after N steps of ±1, how many steps must go right?", "(N + m)/2", "(N − m)/2", "m", "N − m", "$n_+ + n_- = N$ and $n_+ - n_- = m$ give $n_+ = (N+m)/2$"),
        ("In P(m, N) = C(N, n₊) pⁿ⁺ qⁿ⁻, what does the binomial coefficient count?", "The orders in which the right and left steps can be taken", "The number of sites reachable", "The number of walkers", "The steps that cancel", "Every ordering of $n_+$ rights among $N$ steps ends at the same site and has the same probability"),
    ])),
    ("EM-11.2.D", D("rw-derive-moments", "A walker takes $N$ independent steps of length $a$: right with probability $p$, left with probability $q = 1 - p$. Derive $\\langle x\\rangle$, $\\operatorname{Var} x$ and $\\langle x^2\\rangle$, and the unbiased result.",
        "(1) Write $x = a\\sum_{i=1}^{N} s_i$ with $s_i = \\pm 1$. (2) One step: $\\langle s\\rangle = p - q$ and $\\langle s^2\\rangle = 1$, so $\\operatorname{Var} s = 1 - (p-q)^2 = 4pq$. (3) Means add: $\\langle x\\rangle = Na(p - q)$. (4) Independent steps have zero covariance, so variances add: $\\operatorname{Var} x = 4Npqa^2$. (5) $\\langle x^2\\rangle = \\operatorname{Var} x + \\langle x\\rangle^2 = 4Npqa^2 + N^2a^2(p-q)^2$. (6) Unbiased, $p = q = \\tfrac12$: $\\langle x\\rangle = 0$ and $\\langle x^2\\rangle = Na^2$, so the rms distance grows as $\\sqrt{N}$")),
    ("EM-11.2.D", D("rw-derive-binomial", "Derive the probability $P(m, N)$ that a walker is at site $m$ after $N$ steps of $\\pm 1$ (right with probability $p$, left with $q$).",
        "(1) Let $n_+$ steps go right and $n_-$ left: $n_+ + n_- = N$, $n_+ - n_- = m$, so $n_+ = \\tfrac{N+m}{2}$, $n_- = \\tfrac{N-m}{2}$. (2) Any one path with those counts has probability $p^{n_+}q^{n_-}$ because steps are independent. (3) The number of such paths is the number of ways to place the $n_+$ rights among $N$ steps, $\\binom{N}{n_+}$. (4) So $P(m, N) = \\binom{N}{n_+}p^{n_+}q^{n_-}$, zero unless $N + m$ is even and $|m| \\le N$. (5) Check: summing over $m$ gives $(p + q)^N = 1$")),
    # ── 11.2.E recursion → drift-diffusion equation ────────────────────────────────────────────────────────
    ("EM-11.2.E", Q("rw-recursion-step", RW, "A walker steps right with probability {{kp}} and left otherwise. After $N$ steps the probabilities of being at sites $m-1$, $m$, $m+1$ are {{ka}}, {{kb}}, {{kc}}. What is $P(m, N+1)$?",
        cases=[{"kp": 0.5, "ka": 0.2, "kb": 0.3, "kc": 0.4}, {"kp": 0.6, "ka": 0.25, "kb": 0.5, "kc": 0.1}, {"kp": 0.75, "ka": 0.4, "kb": 0.2, "kc": 0.2},
               {"kp": 0.3, "ka": 0.1, "kb": 0.6, "kc": 0.3}, {"kp": 0.8, "ka": 0.5, "kb": 0.1, "kc": 0.25}],
        value="kp*ka + (1 - kp)*kc", tex="P", pace="recall",
        verify="(Matrix([[nsimplify(kp), 0, 1 - nsimplify(kp)]])*Matrix([nsimplify(ka), nsimplify(kb), nsimplify(kc)]))[0]",
        explain="To be at $m$ you came from $m-1$ by a right step or from $m+1$ by a left step: $P(m, N+1) = pP(m-1, N) + qP(m+1, N)$. The probability at $m$ itself does not enter")),
    ("EM-11.2.E", mc("rw-continuum-steps", [
        ("In deriving the diffusion equation from P(x, t + τ) = pP(x − a, t) + qP(x + a, t), to what order must the right side be expanded in a?", "Second", "First", "Third", "Zeroth", "The first-order terms give drift and cancel when $p = q$; the spreading first appears at order $a^2$"),
        ("After Taylor-expanding the walk's recursion, which combination is the diffusivity D?", "a²/(2τ)", "a/τ", "a²/τ", "2a²/τ", "$\\tau\\,\\partial_t P = -(p-q)a\\,\\partial_x P + \\tfrac{a^2}{2}\\partial_x^2 P$, so $D = a^2/2\\tau$"),
        ("After Taylor-expanding the biased walk's recursion, what is the drift velocity v?", "(p − q)a/τ", "a/τ", "(p + q)a/τ", "pqa/τ", "The first-order terms are $-pa\\,\\partial_x P + qa\\,\\partial_x P$"),
        ("In the continuum limit a → 0 and τ → 0, what must be held fixed to get a diffusion equation?", "a²/τ", "a/τ", "aτ", "a²τ", "$D = a^2/2\\tau$ must stay finite, so the step time shrinks as the square of the step length"),
        ("For the drift v = (p − q)a/τ to stay finite while a²/τ is fixed, how must the bias p − q scale?", "In proportion to a", "It must stay fixed", "In proportion to a²", "In proportion to 1/a", "$v = (p-q)\\,(a^2/\\tau)/a$, so $p - q$ must shrink like $a$"),
    ])),
    ("EM-11.2.E", Q("rw-limit-velocity", RW, "A particle hops {{ka}} nm every {{kt}} ns, to the right with probability {{kp}} and to the left otherwise. What drift velocity (nm/ns) does the continuum equation have?",
        given={"ka": {"pick": [1, 2, 4]}, "kt": {"pick": [1, 2, 5]}, "kp": {"pick": [0.55, 0.6, 0.75, 0.9]}},
        value="(2*kp - 1)*ka/kt", tex="v",
        verify=f"-diff(nsimplify(kp)*exp(-{K}*ka) + (1 - nsimplify(kp))*exp({K}*ka), {K}).subs({K}, 0)/kt",
        explain="$v = (p - q)a/\\tau$: the net fraction of steps that go right, times the speed $a/\\tau$ of one step")),
    ("EM-11.2.E", Q("rw-limit-diffusivity", RW, "A particle hops {{ka}} nm left or right every {{kt}} ns. What diffusivity (nm²/ns) does the continuum equation have?",
        given={"ka": {"pick": [1, 2, 3, 4]}, "kt": {"pick": [1, 2, 4, 5]}},
        value="ka^2/(2*kt)", tex="D",
        verify=f"diff(exp(-{K}*ka)/2 + exp({K}*ka)/2, {K}, 2).subs({K}, 0)/(2*kt)",
        explain="$D = a^2/2\\tau$, the second-order term of the Taylor expansion of the recursion")),
    ("EM-11.2.E", D("rw-derive-diffusion-limit", "Starting from $P(x, t+\\tau) = pP(x-a, t) + qP(x+a, t)$, derive the drift-diffusion equation and identify $v$ and $D$.",
        "(1) Expand the left side to first order in $\\tau$: $P + \\tau\\,\\partial_t P$. (2) Expand the right side to second order in $a$: $P(x \\mp a) = P \\mp a\\,\\partial_x P + \\tfrac{a^2}{2}\\partial_x^2 P$. (3) Add with weights $p$, $q$ and use $p + q = 1$: $P - (p-q)a\\,\\partial_x P + \\tfrac{a^2}{2}\\partial_x^2 P$. (4) The $P$ terms cancel; divide by $\\tau$: $\\partial_t P = -v\\,\\partial_x P + D\\,\\partial_x^2 P$ with $v = (p-q)a/\\tau$, $D = a^2/2\\tau$. (5) Take $a, \\tau \\to 0$ with $a^2/\\tau$ fixed and $p - q \\propto a$, so $v$ and $D$ stay finite and the dropped terms vanish")),
    ("EM-11.2.E", D("rw-derive-gaussian", "Solve $\\partial_t P = D\\,\\partial_x^2 P$ on the whole line for a walker that starts at $x = 0$, using the Fourier transform.",
        "(1) Start: $P(x, 0) = \\delta(x)$, so $\\hat P(k, 0) = 1$ with $\\hat P = \\int P e^{-ikx}dx$. (2) Transform the equation: $\\partial_x^2 \\to -k^2$, so $\\partial_t\\hat P = -Dk^2\\hat P$. (3) Solve: $\\hat P = e^{-Dk^2t}$. (4) Invert: $P = \\tfrac{1}{2\\pi}\\int e^{-Dk^2t + ikx}dk$; complete the square in $k$. (5) $P(x, t) = \\dfrac{e^{-x^2/4Dt}}{\\sqrt{4\\pi Dt}}$: a Gaussian with mean 0 and variance $2Dt$. (6) Check: it integrates to 1 at every $t$")),
    # ── 11.3.A master equation ─────────────────────────────────────────────────────────────────────────────
    ("EM-11.3.A", mc("me-gain-loss", [
        ("In the master equation dPₙ/dt = Σ (Wₙₘ Pₘ − Wₘₙ Pₙ), what is the first term?", "Gain: flow into state n from every other state m", "Loss: flow out of state n", "The equilibrium distribution", "The diffusion term", "$W_{nm}$ is the rate of jumping to $n$ from $m$, weighted by the probability of being at $m$"),
        ("Written as dP/dt = MP, what must each column of the rate matrix M add up to?", "Zero", "One", "The steady-state probability", "The largest rate", "What leaves a state arrives somewhere else, so total probability is conserved"),
        ("What does a steady state of the master equation require?", "Total flow into each state equals total flow out", "Every rate is equal", "Every probability is equal", "No transitions happen", "$dP_n/dt = 0$ for every $n$; the flows balance but need not vanish"),
        ("Detailed balance is a stronger condition than steady state. What does it say?", "Each pair of states exchanges probability at equal rates both ways", "All states are equally likely", "The rate matrix is symmetric", "Only neighbouring states are connected", "$W_{nm}P_m = W_{mn}P_n$ for every pair: no net current around any loop"),
        ("The master equation follows from the Chapman-Kolmogorov equation under which assumption?", "The process is Markov: the next jump depends only on the present state", "The states form a line", "The rates are small", "The system is at equilibrium", "Chapman-Kolmogorov composes transition probabilities, which only works without memory"),
    ])),
    ("EM-11.3.A", Q("me-two-state-steady", RW, "A molecule switches from state 1 to state 2 at rate {{kf}} s⁻¹ and back at rate {{kb}} s⁻¹. What is the steady-state probability of state 1?",
        given={"kf": {"pick": [1, 2, 3, 6]}, "kb": {"pick": [1, 2, 4, 9]}},
        value="kb/(kf + kb)", tex="P_1",
        verify="solve([-kf*Symbol('A') + kb*Symbol('B'), Symbol('A') + Symbol('B') - 1], [Symbol('A'), Symbol('B')])[Symbol('A')]",
        explain="Balance $k_{12}P_1 = k_{21}P_2$ with $P_1 + P_2 = 1$: $P_1 = k_{21}/(k_{12} + k_{21})$. The state that is left slowly is the one that fills up")),
    ("EM-11.3.A", Q("me-two-state-rate", RW, "A molecule switches from state 1 to state 2 at rate {{kf}} s⁻¹ and back at rate {{kb}} s⁻¹. At what rate (s⁻¹) does P₁ relax to its steady value?",
        given={"kf": {"pick": [1, 2, 3, 6]}, "kb": {"pick": [1, 2, 4, 9]}},
        value="kf + kb", tex="\\lambda", pace="recall",
        verify="-Matrix([[-kf, kb], [kf, -kb]]).trace()",
        explain="$dP_1/dt = -k_{12}P_1 + k_{21}(1 - P_1)$ decays as $e^{-(k_{12}+k_{21})t}$: the sum of the rates, not either one. The rate matrix has eigenvalues $0$ and $-(k_{12}+k_{21})$")),
    ("EM-11.3.A", Q("me-two-state-time", RW, "A molecule starts in state 1. It switches to state 2 at rate {{kf}} s⁻¹ and back at rate {{kb}} s⁻¹. What is the probability it is in state 1 at t = {{kt}} s?",
        given={"kf": {"pick": [1, 2, 3]}, "kb": {"pick": [1, 2, 4]}, "kt": {"pick": [0.1, 0.25, 0.5]}},
        value="kb/(kf + kb) + kf/(kf + kb)*exp(-(kf + kb)*kt)", tex="P_1",
        verify="(Matrix([[-kf, kb], [kf, -kb]])*nsimplify(kt)).exp()[0, 0]",
        explain="$P_1(t) = P_1^{ss} + (1 - P_1^{ss})e^{-(k_{12}+k_{21})t}$ with $P_1^{ss} = k_{21}/(k_{12}+k_{21})$")),
    ("EM-11.3.A", D("me-derive", "Derive the master equation $\\dfrac{dP_n}{dt} = \\sum_m (W_{nm}P_m - W_{mn}P_n)$ for a Markov process with jump rates $W_{nm}$ (to $n$ from $m$).",
        "(1) Markov, so over a short time $\\Delta t$: $P_n(t + \\Delta t) = \\sum_m T_{nm}(\\Delta t)P_m(t)$ (Chapman-Kolmogorov). (2) For small $\\Delta t$ the chance of a jump to $n$ from $m \\ne n$ is $T_{nm} = W_{nm}\\Delta t$. (3) The chance of staying is what is left: $T_{nn} = 1 - \\Delta t\\sum_{m \\ne n}W_{mn}$. (4) Substitute: $P_n(t + \\Delta t) = P_n + \\Delta t\\sum_{m \\ne n}(W_{nm}P_m - W_{mn}P_n)$. (5) Subtract $P_n$, divide by $\\Delta t$, let $\\Delta t \\to 0$: gain minus loss. (6) Check: summing over $n$ gives $0$, so probability is conserved")),
    # ── 11.3.B one-step processes ──────────────────────────────────────────────────────────────────────────
    ("EM-11.3.B", mc("me-one-step-steps", [
        ("In a one-step (birth-death) process with birth rate gₙ and death rate rₙ, which states feed state n?", "n − 1 by a birth and n + 1 by a death", "Only n − 1", "Every state", "n − 1 and n + 1, both by births", "$dP_n/dt = g_{n-1}P_{n-1} + r_{n+1}P_{n+1} - (g_n + r_n)P_n$"),
        ("For a one-step process on n = 0, 1, 2, … at steady state, what is the ratio Pₙ₊₁/Pₙ?", "gₙ/rₙ₊₁", "rₙ₊₁/gₙ", "gₙ₊₁/rₙ", "gₙ/rₙ", "No net flow between $n$ and $n+1$: $g_nP_n = r_{n+1}P_{n+1}$"),
        ("Molecules are made at constant rate k and each is destroyed at rate γ. What is the steady-state distribution of the count?", "Poisson with mean k/γ", "Gaussian with mean k/γ", "Geometric with mean k/γ", "Poisson with mean γ/k", "$P_{n+1}/P_n = k/(\\gamma(n+1))$ builds $\\mu^n/n!$ with $\\mu = k/\\gamma$"),
        ("To get the equation for the mean from a master equation, what do you do?", "Multiply by n and sum over n", "Set dPₙ/dt = 0", "Differentiate with respect to n", "Sum over n without a weight", "$\\langle n\\rangle = \\sum nP_n$; shifting the summation index turns the gain terms into averages of the rates"),
        ("For constant birth k and death γn, why does the mean obey an exact closed equation?", "The rates are linear in n", "The process is at steady state", "n is large", "The distribution is Gaussian", "Linear rates give $d\\langle n\\rangle/dt = k - \\gamma\\langle n\\rangle$; a nonlinear rate would bring in $\\langle n^2\\rangle$"),
    ])),
    ("EM-11.3.B", Q("me-birth-death-mean", RW, "A protein is made at {{kk}} molecules per minute and each molecule is degraded at rate {{kg}} per minute. What is the steady-state mean count?",
        given={"kk": {"pick": [10, 20, 30, 60]}, "kg": {"pick": [0.1, 0.2, 0.5, 2]}},
        value="kk/kg", tex="\\langle n\\rangle", pace="recall",
        verify="solve(Eq(kk - nsimplify(kg)*Symbol('m'), 0), Symbol('m'))[0]",
        explain="$d\\langle n\\rangle/dt = k - \\gamma\\langle n\\rangle = 0$ gives $\\langle n\\rangle = k/\\gamma$: production rate times lifetime")),
    ("EM-11.3.B", Q("me-poisson-prob", RW, "Molecules are made at rate {{kk}} per second and each is destroyed at rate {{kg}} per second. At steady state, what is the probability of finding exactly {{kn}} molecules?",
        cases=[{"kk": 2, "kg": 1, "kn": 0}, {"kk": 2, "kg": 1, "kn": 2}, {"kk": 3, "kg": 1, "kn": 1}, {"kk": 4, "kg": 2, "kn": 3}, {"kk": 6, "kg": 2, "kn": 3}, {"kk": 1, "kg": 2, "kn": 1}],
        value="exp(-kk/kg)*(kk/kg)^kn/factorial(kn)", tex="P",
        verify=f"(Rational(kk, kg)**kn/factorial(kn))/summation(Rational(kk, kg)**{SS}/factorial({SS}), ({SS}, 0, oo))",
        explain="Detailed balance gives $P_n \\propto \\mu^n/n!$ with $\\mu = k/\\gamma$; normalising gives the Poisson distribution $e^{-\\mu}\\mu^n/n!$")),
    ("EM-11.3.B", D("me-derive-mean", "For births at constant rate $k$ and deaths at rate $\\gamma n$, write the master equation and derive the equation for $\\langle n\\rangle$.",
        "(1) Master equation: $\\dfrac{dP_n}{dt} = kP_{n-1} + \\gamma(n+1)P_{n+1} - (k + \\gamma n)P_n$. (2) Multiply by $n$ and sum over $n$. (3) Birth terms: $\\sum n\\,kP_{n-1} - \\sum n\\,kP_n = k\\sum (n+1)P_n - k\\sum nP_n = k$. (4) Death terms: $\\sum n\\gamma(n+1)P_{n+1} - \\sum \\gamma n^2P_n = \\gamma\\sum (n-1)nP_n - \\gamma\\sum n^2P_n = -\\gamma\\langle n\\rangle$. (5) So $\\dfrac{d\\langle n\\rangle}{dt} = k - \\gamma\\langle n\\rangle$, with solution $\\langle n\\rangle = \\tfrac{k}{\\gamma} + \\left(n_0 - \\tfrac{k}{\\gamma}\\right)e^{-\\gamma t}$")),
    ("EM-11.3.B", D("me-derive-poisson", "For births at constant rate $k$ and deaths at rate $\\gamma n$, derive the steady-state distribution $P_n$.",
        "(1) At steady state on $n \\ge 0$ there is no net flow between $n$ and $n+1$: $kP_n = \\gamma(n+1)P_{n+1}$. (2) So $P_{n+1} = \\dfrac{\\mu}{n+1}P_n$ with $\\mu = k/\\gamma$. (3) Iterate from $n = 0$: $P_n = \\dfrac{\\mu^n}{n!}P_0$. (4) Normalise: $\\sum_n \\mu^n/n! = e^{\\mu}$, so $P_0 = e^{-\\mu}$. (5) $P_n = e^{-\\mu}\\dfrac{\\mu^n}{n!}$: Poisson, with mean and variance both $\\mu = k/\\gamma$")),
    # ── 11.3.C continuous limit: Kramers-Moyal ─────────────────────────────────────────────────────────────
    ("EM-11.3.C", mc("fp-km-steps", [
        ("In the continuous master equation, the gain term is ∫ W(x − r; r) P(x − r, t) dr. What is expanded in a Taylor series to reach the Fokker-Planck equation?", "The whole product W(x − r; r)P(x − r), in its starting point", "Only P(x − r)", "Only the jump rate, in the jump size r", "The time dependence of P", "The product is shifted by $-r$ in its first argument only; the jump-size argument of $W$ is left alone"),
        ("The Kramers-Moyal expansion is cut off after which order to give the Fokker-Planck equation?", "Second", "First", "Third", "Fourth", "First order is drift, second is diffusion; the cut is justified when jumps are small compared with the scale over which P varies"),
        ("In the Kramers-Moyal expansion, what is the first jump moment a₁(x)?", "The mean displacement per unit time", "The mean squared displacement per unit time", "The total jump rate", "The probability of a jump", "$a_1 = \\int r\\,W(x; r)\\,dr$, which becomes the drift"),
        ("In the Fokker-Planck equation from the Kramers-Moyal expansion, how is D related to the second jump moment a₂?", "D = a₂/2", "D = a₂", "D = 2a₂", "D = a₂²", "The second-order Taylor term carries $\\tfrac{1}{2}$: $\\tfrac12\\partial_x^2(a_2P)$"),
        ("Why does the zeroth-order term of the Kramers-Moyal expansion disappear?", "It cancels the loss term exactly", "It is small", "The jump rate is even in r", "It is absorbed into the drift", "Order zero of the gain is $P\\int W\\,dr$, which is the loss term"),
    ])),
    ("EM-11.3.C", Q("fp-drift-coefficient", RW, "A particle on a lattice of spacing {{ka}} nm hops right at rate {{kr}} s⁻¹ and left at rate {{kl}} s⁻¹. What is the drift coefficient a₁ (nm/s) of its Fokker-Planck equation?",
        given={"ka": {"pick": [1, 2, 5]}, "kr": {"pick": [3, 5, 8, 12]}, "kl": {"pick": [1, 2, 4]}}, require="kr != kl",
        value="ka*(kr - kl)", tex="a_1", pace="recall",
        verify=f"-diff(kr*(exp(-{K}*ka) - 1) + kl*(exp({K}*ka) - 1), {K}).subs({K}, 0)",
        explain="$a_1 = \\sum r\\,W(r) = (+a)W_+ + (-a)W_-$")),
    ("EM-11.3.C", Q("fp-diffusion-coefficient", RW, "A particle on a lattice of spacing {{ka}} nm hops right at rate {{kr}} s⁻¹ and left at rate {{kl}} s⁻¹. What is the diffusivity D (nm²/s) in its Fokker-Planck equation?",
        given={"ka": {"pick": [1, 2, 5]}, "kr": {"pick": [3, 5, 8, 12]}, "kl": {"pick": [1, 2, 4]}},
        value="ka^2*(kr + kl)/2", tex="D",
        verify=f"diff(kr*(exp(-{K}*ka) - 1) + kl*(exp({K}*ka) - 1), {K}, 2).subs({K}, 0)/2",
        explain="$a_2 = \\sum r^2W(r) = a^2(W_+ + W_-)$ and $D = a_2/2$. Both directions add to the spreading; only their difference drifts")),
    ("EM-11.3.C", D("fp-derive-kramers-moyal", "Starting from the master equation $\\partial_t P(x, t) = \\int [W(x - r; r)P(x - r, t) - W(x; r)P(x, t)]\\,dr$, where $W(x; r)$ is the rate of a jump of size $r$ from $x$, derive the Fokker-Planck equation.",
        "(1) Treat $f(x - r) = W(x - r; r)P(x - r, t)$ as a function of its starting point and expand: $f(x - r) = f(x) - r\\,\\partial_x f + \\tfrac{r^2}{2}\\partial_x^2 f - \\dots$ (2) The zeroth-order term $\\int W(x; r)P\\,dr$ cancels the loss term. (3) Integrate the rest over $r$, defining jump moments $a_n(x) = \\int r^nW(x; r)\\,dr$. (4) Result (Kramers-Moyal): $\\partial_t P = \\sum_{n \\ge 1}\\dfrac{(-1)^n}{n!}\\partial_x^n[a_nP]$. (5) Keep $n = 1, 2$ (small jumps): $\\partial_t P = -\\partial_x[a_1P] + \\tfrac12\\partial_x^2[a_2P]$. (6) Read off drift $A = a_1$ and diffusivity $D = a_2/2$")),
    # ── 11.3.D Fokker-Planck ───────────────────────────────────────────────────────────────────────────────
    ("EM-11.3.D", mc("fp-flux-steps", [
        ("Written as a continuity equation ∂P/∂t = −∂J/∂x, what is the probability flux J of the Fokker-Planck equation with drift A and diffusivity D?", "J = AP − d(DP)/dx", "J = AP + d(DP)/dx", "J = −AP − d(DP)/dx", "J = d(AP)/dx − DP", "Drift carries probability along $A$; diffusion carries it down the gradient"),
        ("What boundary condition does a reflecting wall impose on the Fokker-Planck equation?", "J = 0 at the wall", "P = 0 at the wall", "dP/dx = 0 at the wall always", "P = 1 at the wall", "Nothing crosses a reflecting wall, so the flux vanishes there; with drift that is not the same as zero slope"),
        ("What boundary condition does an absorbing wall impose on the Fokker-Planck equation?", "P = 0 at the wall", "J = 0 at the wall", "dP/dx = 0 at the wall", "P is a maximum at the wall", "A walker that touches the wall is removed, so none are found there"),
        ("With zero flux everywhere, constant D and drift A(x) = −U′(x)/γ, what is the stationary distribution?", "Proportional to exp(−U/(γD))", "Proportional to exp(+U/(γD))", "Proportional to 1/U", "Uniform", "$AP = DP'$ integrates to $\\ln P = \\int A/D\\,dx = -U/\\gamma D$"),
        ("From the Fokker-Planck equation, what equation does the mean obey?", "d⟨x⟩/dt = ⟨A(x)⟩", "d⟨x⟩/dt = A(⟨x⟩) always", "d⟨x⟩/dt = ⟨D⟩", "d⟨x⟩/dt = 0", "Multiply by $x$ and integrate by parts; the diffusion term drops out. Only for linear $A$ is $\\langle A(x)\\rangle = A(\\langle x\\rangle)$"),
    ])),
    ("EM-11.3.D", Q("fp-stationary-variance", RW, "A particle has drift $A(x) = -{{kk}}x$ (a linear restoring pull) and constant diffusivity $D = {{kd}}$. What is the variance of its stationary distribution?",
        given={"kk": {"pick": [1, 2, 4, 5]}, "kd": {"pick": [0.5, 1, 2, 3]}},
        value="kd/kk", tex="\\sigma^2", pace="recall",
        verify=f"integrate({U}**2*exp(-kk*{U}**2/(2*nsimplify(kd))), ({U}, -oo, oo))/integrate(exp(-kk*{U}**2/(2*nsimplify(kd))), ({U}, -oo, oo))",
        explain="Zero flux: $-\\kappa xP = DP'$, so $P \\propto e^{-\\kappa x^2/2D}$, a Gaussian of variance $D/\\kappa$: spreading balanced against the pull")),
    ("EM-11.3.D", Q("fp-ou-mean", RW, "A particle starts at $x_0 = {{kx}}$ with drift $A(x) = -{{kk}}x$ and constant diffusivity. What is $\\langle x\\rangle$ at $t = {{kt}}$?",
        given={"kx": {"pick": [1, 2, 5]}, "kk": {"pick": [1, 2, 4]}, "kt": {"pick": [0.25, 0.5, 1]}},
        value="kx*exp(-kk*kt)", tex="\\langle x\\rangle",
        verify="kx*limit((1 - kk*nsimplify(kt)/Symbol('n'))**Symbol('n'), Symbol('n'), oo)",
        explain="$d\\langle x\\rangle/dt = \\langle A\\rangle = -\\kappa\\langle x\\rangle$, so the mean decays as $x_0e^{-\\kappa t}$ whatever $D$ is")),
    ("EM-11.3.D", Q("fp-scale-height", RW, "Particles settle at speed {{kv}} µm/s onto a reflecting floor and diffuse with D = {{kd}} µm²/s. Their steady profile is $e^{-z/h}$. What is $h$ in µm?",
        given={"kv": {"pick": [0.5, 1, 2, 4]}, "kd": {"pick": [1, 2, 6, 10]}},
        value="kd/kv", tex="h", pace="recall",
        verify="solve(Eq(-nsimplify(kv) + nsimplify(kd)/Symbol('h'), 0), Symbol('h'))[0]",
        explain="Zero flux: $-vP - DP' = 0$ with $P = e^{-z/h}$ gives $-v + D/h = 0$, so $h = D/v$")),
    ("EM-11.3.D", D("fp-derive-stationary", "For $\\partial_t P = -\\partial_x[A(x)P] + D\\,\\partial_x^2P$ with constant $D$ and no flux at the boundaries, derive the stationary distribution. Then take $A = -U'(x)/\\gamma$ and compare with the Boltzmann distribution.",
        "(1) Write it as $\\partial_t P = -\\partial_x J$ with $J = AP - D\\,\\partial_xP$. (2) Stationary: $\\partial_xJ = 0$, so $J$ is constant; no flux at the boundary makes it $0$. (3) $AP = DP'$, so $\\dfrac{P'}{P} = \\dfrac{A}{D}$ and $P_s = C\\exp\\left(\\int\\dfrac{A}{D}dx\\right)$. (4) With $A = -U'/\\gamma$: $P_s = Ce^{-U/\\gamma D}$. (5) Equilibrium requires $P_s \\propto e^{-U/k_BT}$, so $\\gamma D = k_BT$: the Einstein relation $D = k_BT/\\gamma$")),
    ("EM-11.3.D", D("fp-derive-moments", "From $\\partial_t P = -\\partial_x[AP] + D\\,\\partial_x^2P$ with $A = -\\kappa x$ and constant $D$, derive the equations for $\\langle x\\rangle$ and $\\langle x^2\\rangle$ and the stationary variance.",
        "(1) $\\dfrac{d\\langle x\\rangle}{dt} = \\int x\\,\\partial_tP\\,dx$; integrate by parts with $P \\to 0$ at infinity. (2) Drift term: $-\\int x\\,\\partial_x[AP]dx = \\int AP\\,dx = \\langle A\\rangle$; diffusion term: $D\\int x\\,\\partial_x^2P\\,dx = 0$. So $\\dfrac{d\\langle x\\rangle}{dt} = -\\kappa\\langle x\\rangle$ and $\\langle x\\rangle = x_0e^{-\\kappa t}$. (3) Same with $x^2$: drift gives $2\\langle xA\\rangle = -2\\kappa\\langle x^2\\rangle$, diffusion gives $2D$. (4) $\\dfrac{d\\langle x^2\\rangle}{dt} = -2\\kappa\\langle x^2\\rangle + 2D$. (5) Stationary: $\\langle x^2\\rangle = D/\\kappa$; in time, $\\operatorname{Var}x = \\tfrac{D}{\\kappa}(1 - e^{-2\\kappa t})$ from a point start, which is $2Dt$ at short times")),
    # ── 11.3.E continuous random walk ──────────────────────────────────────────────────────────────────────
    ("EM-11.3.E", mc("crw-steps", [
        ("A walker makes a jump Δ drawn from a density φ(Δ) every τ seconds. What equation replaces the lattice recursion?", "P(x, t + τ) = the integral over Δ of P(x − Δ, t) φ(Δ)", "P(x, t + τ) = P(x, t) φ(x)", "P(x, t + τ) = the integral over Δ of P(x + Δ, t) P(Δ, t)", "P(x, t + τ) = φ(x) only", "To arrive at $x$ you were at $x - \\Delta$ and jumped $\\Delta$: a convolution with the jump density"),
        ("In Einstein's derivation with an even jump density φ(Δ), why is there no drift term?", "The first moment of φ is zero", "φ is normalised", "The jumps are small", "The second moment of φ is zero", "The first-order Taylor term carries $\\int\\Delta\\,\\varphi\\,d\\Delta = 0$ for an even density"),
        ("For jumps drawn from φ(Δ) every τ seconds, what is the diffusivity?", "The mean of Δ² divided by 2τ", "The mean of Δ² divided by τ", "The mean of |Δ| divided by τ", "The largest jump squared divided by 2τ", "$D = \\langle\\Delta^2\\rangle/2\\tau$: only the second moment of the jump density survives the limit"),
        ("A walker jumps ±a at random times, with total jump rate ν. What is its diffusivity?", "νa²/2", "νa²", "νa", "a²/(2ν)", "The number of jumps in $t$ averages $\\nu t$, so $\\langle x^2\\rangle = \\nu ta^2 = 2Dt$"),
        ("In the Langevin equation dx = v dt + √(2D) dW, what is the variance of the noise increment dW over a time dt?", "dt", "dt²", "1", "√dt", "A Wiener increment has mean 0 and variance $dt$, so the random displacement has variance $2D\\,dt$"),
    ])),
    ("EM-11.3.E", Q("crw-diffusivity", RW, "Every {{kt}} ms a particle jumps by a random amount {{name}} (in µm). What is its diffusivity in µm²/ms?",
        cases=[{"kn": 0, "kb": b, "kt": t, "name": f"spread evenly between −{b} and +{b}"} for b, t in [(3, 1), (6, 2), (3, 0.5)]] +
              [{"kn": 1, "kb": b, "kt": t, "name": f"drawn from a Gaussian with mean 0 and standard deviation {b}"} for b, t in [(2, 1), (4, 2), (1, 0.5)]] +
              [{"kn": 2, "kb": b, "kt": t, "name": f"that is +{b} or −{b} with equal chance"} for b, t in [(2, 1), (3, 0.5)]],
        value="kn == 0 ? kb^2/(6*kt) : kb^2/(2*kt)", tex="D",
        verify=f"(integrate({U}**2/(2*kb), ({U}, -kb, kb)) if kn == 0 else (integrate({U}**2*exp(-{U}**2/(2*kb**2))/sqrt(2*pi*kb**2), ({U}, -oo, oo)) if kn == 1 else kb**2))/(2*nsimplify(kt))",
        explain="$D = \\langle\\Delta^2\\rangle/2\\tau$. A uniform density on $(-b, b)$ has $\\langle\\Delta^2\\rangle = b^2/3$; a Gaussian has $\\sigma^2$; a jump of $\\pm b$ has $b^2$")),
    ("EM-11.3.E", Q("crw-random-times", RW, "A molecule on a surface jumps ±{{ka}} nm at random times, {{kr}} jumps per second on average. What is its mean squared displacement in nm² after {{kt}} s?",
        given={"ka": {"pick": [1, 2, 3]}, "kr": {"pick": [10, 50, 100]}, "kt": {"pick": [2, 5, 10]}},
        value="kr*ka^2*kt", tex="\\langle x^2\\rangle", pace="recall",
        verify=f"summation(exp(-kr*kt)*(kr*kt)**{SS}/factorial({SS})*{SS}*ka**2, ({SS}, 0, oo))",
        explain="Given $n$ jumps, $\\langle x^2\\rangle = na^2$; the number of jumps is Poisson with mean $\\nu t$, so $\\langle x^2\\rangle = \\nu ta^2$")),
    ("EM-11.3.E", D("crw-derive-einstein", "A particle jumps every $\\tau$ by an amount $\\Delta$ drawn from an even, normalised density $\\varphi(\\Delta)$. Derive the diffusion equation and the diffusivity (Einstein's 1905 argument).",
        "(1) Balance: $P(x, t + \\tau) = \\int P(x - \\Delta, t)\\varphi(\\Delta)\\,d\\Delta$. (2) Expand the left side in $\\tau$: $P + \\tau\\,\\partial_tP$. (3) Expand inside the integral in $\\Delta$: $P - \\Delta\\,\\partial_xP + \\tfrac{\\Delta^2}{2}\\partial_x^2P$. (4) Integrate term by term: $\\int\\varphi = 1$, $\\int\\Delta\\varphi = 0$ because $\\varphi$ is even, $\\int\\Delta^2\\varphi = \\langle\\Delta^2\\rangle$. (5) The $P$ terms cancel: $\\partial_tP = D\\,\\partial_x^2P$ with $D = \\dfrac{\\langle\\Delta^2\\rangle}{2\\tau}$. (6) Only the second moment of the jumps matters; the lattice walk is the case $\\langle\\Delta^2\\rangle = a^2$")),
    ("EM-11.3.E", D("crw-derive-langevin-msd", "A particle obeys $dx = v\\,dt + \\sqrt{2D}\\,dW$, where $dW$ is a Wiener increment (mean 0, variance $dt$, independent between time steps). Derive $\\langle x\\rangle$ and $\\operatorname{Var}x$ at time $t$ from $x(0) = 0$.",
        "(1) Integrate: $x(t) = vt + \\sqrt{2D}\\,W(t)$ with $W(t) = \\sum dW$. (2) Mean: $\\langle dW\\rangle = 0$, so $\\langle x\\rangle = vt$. (3) Variance: the increments are independent, so their variances add: $\\operatorname{Var}W(t) = \\sum dt = t$. (4) $\\operatorname{Var}x = 2Dt$. (5) A sum of many independent increments is Gaussian, so $P(x, t) = \\dfrac{e^{-(x - vt)^2/4Dt}}{\\sqrt{4\\pi Dt}}$, which solves $\\partial_tP = -v\\,\\partial_xP + D\\,\\partial_x^2P$: the walk in continuous time and space")),
    # ── 11.3.F drift, advection, transport ─────────────────────────────────────────────────────────────────
    ("EM-11.3.F", mc("adv-steps", [
        ("In the advection-diffusion equation, what is the flux J of a species with concentration c carried at velocity v with diffusivity D?", "J = vc − D dc/dx", "J = vc + D dc/dx", "J = −vc − D dc/dx", "J = D c − v dc/dx", "Advection carries what is there ($vc$); diffusion moves it down the gradient ($-D\\,dc/dx$)"),
        ("Which statement turns a flux law into the advection-diffusion equation?", "Conservation: the rate of change of c is minus the divergence of the flux", "Fick's law", "Newton's second law", "Detailed balance", "$\\partial_tc + \\partial_xJ = 0$, a balance on a thin slice"),
        ("A pulse is released at x = 0 in a stream of velocity v with diffusivity D. Where is its peak and how wide is it at time t?", "Peak at vt, variance 2Dt", "Peak at 0, variance 2Dt", "Peak at vt, variance 2vt", "Peak at √(2Dt), variance vt", "In the frame moving at $v$ the equation is pure diffusion"),
        ("What does the Péclet number Pe = vL/D compare?", "Transport by drift with transport by diffusion over a length L", "Inertia with viscosity", "Diffusion of momentum with diffusion of mass", "Reaction with diffusion", "Time to diffuse $L$, $L^2/D$, over time to drift $L$, $L/v$"),
        ("Drift distance grows as vt and diffusive spread as √(2Dt). Which wins at long times?", "Drift", "Diffusion", "They stay in a fixed ratio", "Neither: both saturate", "$vt$ outgrows $\\sqrt{2Dt}$ once $t > 2D/v^2$"),
    ])),
    ("EM-11.3.F", Q("adv-peclet", RW, "A solute with D = {{kd}} × 10⁻⁹ m²/s is carried at {{kv}} mm/s along a channel {{kl}} mm long. What is the Péclet number?",
        given={"kd": {"pick": [0.5, 1, 2]}, "kv": {"pick": [0.1, 1, 5]}, "kl": {"pick": [1, 10, 50]}},
        value="kv*1e-3*kl*1e-3/(kd*1e-9)", tex="\\mathrm{Pe}",
        verify="(nsimplify(kl)**2*Rational(1, 10**6)/(nsimplify(kd)*Rational(1, 10**9)))/(nsimplify(kl)/nsimplify(kv))",
        explain="$\\mathrm{Pe} = vL/D$: the diffusion time $L^2/D$ divided by the drift time $L/v$")),
    ("EM-11.3.F", Q("adv-crossover-length", RW, "A particle drifts at {{kv}} µm/s and diffuses with D = {{kd}} µm²/s. How far (µm) has it drifted when its drift distance equals its rms diffusive spread?",
        given={"kv": {"pick": [1, 2, 5, 10]}, "kd": {"pick": [1, 5, 10, 50]}},
        value="2*kd/kv", tex="L",
        verify="kv*Max(*solve(Eq((kv*Symbol('t'))**2, 2*kd*Symbol('t')), Symbol('t')))",
        explain="$vt = \\sqrt{2Dt}$ at $t = 2D/v^2$, where the distance is $L = 2D/v$. Below this length diffusion dominates; beyond it drift does")),
    ("EM-11.3.F", Q("adv-fraction-past", RW, "Particles released at x = 0 drift at v = {{kv}} and diffuse with D = {{kd}}. What fraction lie beyond x = {{kl}} at t = {{kt}}?",
        given={"kv": {"pick": [1, 2]}, "kd": {"pick": [0.5, 1, 2]}, "kl": {"pick": [1, 3, 5]}, "kt": {"pick": [1, 2]}},
        value="(1 - erf((kl - kv*kt)/sqrt(4*kd*kt)))/2", tex="f", require="kl != kv*kt",
        verify=f"integrate(exp(-({U} - kv*kt)**2/(4*nsimplify(kd)*kt))/sqrt(4*pi*nsimplify(kd)*kt), ({U}, kl, oo))",
        explain="The cloud is a Gaussian centred at $vt$ with variance $2Dt$; the tail beyond $L$ is $\\tfrac12\\operatorname{erfc}\\left(\\dfrac{L - vt}{\\sqrt{4Dt}}\\right)$")),
    ("EM-11.3.F", D("adv-derive", "Derive the advection-diffusion equation for a concentration $c(x, t)$ carried at constant velocity $v$ with diffusivity $D$, and its solution for a point release at $x = 0$.",
        "(1) Balance on a slice of width $dx$: $\\partial_tc\\,dx = J(x) - J(x + dx)$, so $\\partial_tc = -\\partial_xJ$. (2) Flux = advection + diffusion: $J = vc - D\\,\\partial_xc$. (3) Combine: $\\partial_tc + v\\,\\partial_xc = D\\,\\partial_x^2c$. (4) Move with the flow: put $\\xi = x - vt$; then $\\partial_tc|_\\xi = D\\,\\partial_\\xi^2c$, pure diffusion. (5) Point release of amount $M$: $c = \\dfrac{M}{\\sqrt{4\\pi Dt}}e^{-(x - vt)^2/4Dt}$, peak at $vt$, variance $2Dt$. (6) Scale $x$ by $L$ and $t$ by $L/v$: the only group left is $\\mathrm{Pe} = vL/D$")),
    # ── 11.3.G diffusion and fluctuation ───────────────────────────────────────────────────────────────────
    ("EM-11.3.G", mc("fl-steps", [
        ("A count n is Poisson distributed with mean μ. How large are its relative fluctuations, σ/μ?", "1/√μ", "1/μ", "√μ", "1", "Variance equals the mean, so $\\sigma = \\sqrt\\mu$ and $\\sigma/\\mu = 1/\\sqrt\\mu$"),
        ("In a Fokker-Planck equation, which term describes the fluctuations around the average motion?", "The diffusion (second-derivative) term", "The drift (first-derivative) term", "The time derivative", "Neither: fluctuations are not in it", "Drift moves the mean; the second jump moment spreads the distribution"),
        ("What does the Einstein relation D = k_BT/γ connect?", "The spreading caused by random kicks and the friction that damps motion", "Diffusion and convection", "Temperature and pressure", "Drift velocity and concentration", "The same collisions give both; equilibrium fixes their ratio (a fluctuation-dissipation relation)"),
        ("A system of N independent molecules is described by a master equation. As N grows, how does the noise in a concentration scale?", "As 1/√N", "As 1/N", "It does not change", "As √N", "The diffusion term of the Fokker-Planck equation for the concentration carries a factor $1/N$, so the width goes as $1/\\sqrt N$"),
        ("Setting the diffusion term of a Fokker-Planck equation to zero leaves what?", "The deterministic rate equation for the mean path", "The stationary distribution", "The master equation", "A pure diffusion equation", "With no spreading a point distribution stays a point and follows $dx/dt = A(x)$"),
    ])),
    ("EM-11.3.G", Q("fl-relative-fluctuation", RW, "A cell holds on average {{kn}} copies of a molecule, Poisson distributed. What is the relative fluctuation σ/⟨n⟩?",
        given={"kn": {"pick": [4, 16, 25, 100, 400, 10000]}},
        value="1/sqrt(kn)", tex="\\sigma/\\langle n\\rangle", pace="recall",
        verify=f"sqrt(summation(exp(-kn)*kn**{SS}/factorial({SS})*({SS} - kn)**2, ({SS}, 0, oo)))/kn",
        explain="Poisson: variance = mean, so $\\sigma/\\langle n\\rangle = 1/\\sqrt{\\langle n\\rangle}$. A hundred times more molecules, ten times quieter")),
    ("EM-11.3.G", Q("fl-einstein", RW, "A particle has friction coefficient γ = {{kg}} × 10⁻⁹ kg/s in water at {{kT}} K. Using $k_B = 1.380649 \\times 10^{-23}$ J/K, what is its diffusivity in µm²/s?",
        given={"kg": {"pick": [1, 2, 5, 10]}, "kT": {"pick": [293, 298, 310]}},
        value="1.380649e-23*kT/(kg*1e-9)*1e12", tex="D",
        verify="solve(Eq(-1/(nsimplify(kg)*Rational(1, 10**9)) + Symbol('d')/(Rational('1.380649e-23')*kT), 0), Symbol('d'))[0]*10**12",
        explain="$D = k_BT/\\gamma$ in m²/s, times $10^{12}$ for µm²/s. It comes from zero flux against the Boltzmann distribution: $-\\tfrac{F}{\\gamma}P = DP'$ with $P \\propto e^{-Fx/k_BT}$")),
    ("EM-11.3.G", D("fl-derive-einstein", "A particle feels a constant force $F$ toward a wall at $x = 0$, with friction coefficient $\\gamma$ and diffusivity $D$. Derive the Einstein relation by requiring its stationary distribution to be the Boltzmann distribution.",
        "(1) Drift velocity toward the wall: $-F/\\gamma$ (force over friction). (2) Flux: $J = -\\tfrac{F}{\\gamma}P - D\\,\\partial_xP$. (3) Stationary with a reflecting wall: $J = 0$, so $P' = -\\dfrac{F}{\\gamma D}P$ and $P \\propto e^{-Fx/\\gamma D}$. (4) Equilibrium statistical mechanics: potential energy $U = Fx$, so $P \\propto e^{-Fx/k_BT}$. (5) The two agree only if $\\gamma D = k_BT$: $D = \\dfrac{k_BT}{\\gamma}$. (6) Meaning: the random kicks that spread the particle (D) and the drag that slows it (γ) come from the same collisions")),
]

# Each derivation is its own objective, so each is its own card in RemNote: a card shows one drill of its
# objective, and a derivation mixed in with the recall items would come up only some of the time (and never, on a
# card the plugin has not refreshed). The recall-and-compute objective is its prerequisite, so the path reaches the
# steps before the whole derivation.
DER = {
    "rw-derive-moments": ("EM-11.2.F", "Derive the mean, variance and mean square displacement of an N-step biased walk on paper.", "⟨x⟩ = Na(p − q), Var x = 4Npqa², ⟨x²⟩ = Na² when unbiased."),
    "rw-derive-binomial": ("EM-11.2.G", "Derive the binomial distribution P(m, N) of a 1-D walk on paper.", "P(m, N) = C(N, n₊) p^n₊ q^n₋ with n₊ = (N + m)/2."),
    "rw-derive-diffusion-limit": ("EM-11.2.H", "Derive the drift-diffusion equation from the walk's recursion on paper.", "∂P/∂t = −v ∂P/∂x + D ∂²P/∂x², v = (p − q)a/τ, D = a²/2τ."),
    "rw-derive-gaussian": ("EM-11.2.I", "Derive the Gaussian solution of the diffusion equation for a point start by Fourier transform, on paper.", "P = e^(−x²/4Dt)/√(4πDt), variance 2Dt."),
    "me-derive": ("EM-11.3.H", "Derive the master equation from the Chapman-Kolmogorov equation on paper.", "dPₙ/dt = Σₘ (Wₙₘ Pₘ − Wₘₙ Pₙ)."),
    "me-derive-mean": ("EM-11.3.I", "Derive the equation for the mean of a birth-death process from its master equation, on paper.", "d⟨n⟩/dt = k − γ⟨n⟩."),
    "me-derive-poisson": ("EM-11.3.J", "Derive the Poisson steady state of a birth-death process by detailed balance, on paper.", "Pₙ = e^(−μ) μⁿ/n!, μ = k/γ."),
    "fp-derive-kramers-moyal": ("EM-11.3.K", "Derive the Fokker-Planck equation from the master equation by the Kramers-Moyal expansion, on paper.", "∂P/∂t = −∂(a₁P)/∂x + ½ ∂²(a₂P)/∂x²."),
    "fp-derive-stationary": ("EM-11.3.L", "Derive the stationary solution of the Fokker-Planck equation and the Einstein relation from zero flux, on paper.", "P ∝ exp(∫A/D dx); with A = −U′/γ, D = k_BT/γ."),
    "fp-derive-moments": ("EM-11.3.M", "Derive the moment equations of the Ornstein-Uhlenbeck process from its Fokker-Planck equation, on paper.", "d⟨x⟩/dt = −κ⟨x⟩; d⟨x²⟩/dt = −2κ⟨x²⟩ + 2D; stationary variance D/κ."),
    "crw-derive-einstein": ("EM-11.3.N", "Derive the diffusion equation from a continuous jump density (Einstein's argument), on paper.", "D = ⟨Δ²⟩/2τ."),
    "crw-derive-langevin-msd": ("EM-11.3.O", "Derive the mean and variance of a Langevin walker with drift, on paper.", "⟨x⟩ = vt, Var x = 2Dt."),
    "adv-derive": ("EM-11.3.P", "Derive the advection-diffusion equation and its moving Gaussian solution, on paper.", "∂c/∂t + v ∂c/∂x = D ∂²c/∂x²; peak at vt, variance 2Dt; Pe = vL/D."),
    "fl-derive-einstein": ("EM-11.3.Q", "Derive the Einstein relation from zero flux against a constant force, on paper.", "D = k_BT/γ."),
}
_parent = {q.name: c for c, q in ADD if q.name in DER}
ADD = [(DER[q.name][0] if q.name in DER else c, q) for c, q in ADD]
OBJS += [(code, [], do, ek) for code, do, ek in DER.values()]
NEEDS.update({DER[n][0]: [_parent[n]] for n in DER})
NEEDS["EM-11.3.A"] = ["EM-11.2.E"]
