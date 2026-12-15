// "The whole story": one narrative from Unit 1 to Unit 5, with links into each unit's own sections.
// This is new text written for the site. It does not replace or change the unit guides, which stay word for word.
// Maths: $inline$ and $$display$$ in KaTeX syntax, rendered at build time.
// go: [unit, section id in that unit's guide, label]

export const STORY_INTRO = String.raw`Every method in this course answers the same two questions: <b>how good is the situation I am in</b>, and <b>what should I do next</b>. Each unit answers them again with less help than the unit before. Read this page from top to bottom once. It should take under an hour, and afterwards every unit will slot into a place you already know. Each stop links to the full section in your guide.`;

export const CHAPTERS = [
  {
    unit: 0, title: 'Prologue', sub: 'A robot, a battery and a score',
    stops: [
      {
        id: 'p-1', title: 'The one question',
        body: String.raw`<p>Picture the robot from your Unit 1 notes: it collects empty cans in an office. Its battery is either <i>high</i> or <i>low</i>. It can <i>search</i> for cans, <i>wait</i> for someone to bring one, or go and <i>recharge</i>. Nobody ever tells it the right move. All it gets is a number afterwards: +1 for each can, −3 if it runs flat and has to be rescued.</p>
<p>That is reinforcement learning: learning what to do from a score alone. The rest of the course keeps asking how the robot can work out which moves earn the most score over time, with less and less help each unit.</p>`,
        key: String.raw`Two questions, asked in every unit: <b>how good is this situation?</b> (a value) and <b>what should I do?</b> (a policy).`,
        go: [[1, 't0', 'Warm-up: what is Reinforcement Learning?'], [1, 't4c', 'The Recycling Robot']],
      },
    ],
  },
  {
    unit: 1, title: 'Unit 1 · The Reinforcement Learning Problem', sub: 'What the problem is, before anyone solves it',
    stops: [
      {
        id: 'u1-1', title: 'Only a score, never the answer',
        body: String.raw`<p>A teacher marking your answer sheet gives <b>instructive</b> feedback: "the right answer was B". The world gives the robot <b>evaluative</b> feedback: "that move was worth 2 points". It says how good the action was, not which action would have been best.</p>
<p>So the robot can only find good actions by trying them. That is why exploration shows up from the very first page: if it never tries something new, it can never find out whether something better exists.</p>`,
        key: String.raw`Evaluative = "how good was what you did?" Instructive = "here is what you should have done." RL only gets the first, so it must explore.`,
        go: [[1, 't1', '2.1 Evaluative feedback']],
      },
      {
        id: 'u1-2', title: 'Start with one situation',
        body: String.raw`<p>The simplest version of the problem has no situations at all: the same choice comes up again and again, like a row of slot machines. This is <b>non-associative</b> learning, because the best action does not depend on any situation; there is only one. This setting is called a <b>bandit</b>, and Unit 2 solves it.</p>
<p>When the best action does depend on the situation ("search if the battery is high, recharge if it is low"), the task is <b>associative</b>: the robot has to associate situations with actions.</p>`,
        key: String.raw`Non-associative = one situation (bandits). Associative = the best action depends on the state.`,
        go: [[1, 't2', '2.2 Non-associative learning']],
      },
      {
        id: 'u1-3', title: 'Adding up the future: the return',
        body: String.raw`<p>The robot does not want the biggest reward <i>now</i>; it wants the most reward <i>over time</i>. That total is the <b>return</b>. A <b>discount</b> $\gamma$ between 0 and 1 makes later rewards count a little less: with $\gamma = 0$ the robot only cares about the next reward, and close to 1 it plans far ahead. In a continuing task with no end, $\gamma < 1$ keeps the sum finite.</p>
$$G_t = R_{t+1} + \gamma R_{t+2} + \gamma^2 R_{t+3} + \cdots$$
<p>The trick worth remembering is that the return is today's reward plus the discounted return from tomorrow. Exam numericals on returns go fastest if you work <b>backwards</b> from the end with it.</p>`,
        key: String.raw`$G_t = R_{t+1} + \gamma\, G_{t+1}$, with $G_T = 0$ at the end of an episode.`,
        go: [[1, 't3', '2.3 Rewards and returns']],
      },
      {
        id: 'u1-4', title: 'Situations that change: the MDP',
        body: String.raw`<p>Now the robot's actions change its situation: searching on a low battery might drain it completely. A <b>Markov Decision Process</b> describes this world with states, actions, rewards, a discount, and the <b>dynamics</b> $p(s', r \mid s, a)$: the chance of landing in state $s'$ with reward $r$ after taking $a$ in $s$.</p>
<p>The <b>Markov property</b> is what makes this workable: the current state already holds everything about the past that matters. Knowing the full history would not predict the future any better.</p>`,
        key: String.raw`MDP = $(\mathcal{S}, \mathcal{A}, p, r, \gamma)$. Markov: the future depends only on the present state and action, not on how you got there.`,
        go: [[1, 't4b', 'What is an MDP?'], [1, 't4a', 'The Markov property'], [1, 't4c', 'Worked MDP: the Recycling Robot']],
      },
      {
        id: 'u1-5', title: 'How good is a state? Value functions',
        body: String.raw`<p>A <b>policy</b> $\pi(a \mid s)$ is the robot's habit: how likely it is to pick each action in each state. The <b>state value</b> $v_\pi(s)$ is the return it expects starting from $s$ and following that habit. The <b>action value</b> $q_\pi(s, a)$ is the same, but after first taking action $a$.</p>
<p>The <b>Bellman expectation equation</b> says a state is worth the average, over what you might do and where you might land, of the reward you get plus the discounted value of the next state. It ties every state to its neighbours, and every later unit builds on it.</p>
$$v_\pi(s) = \sum_a \pi(a \mid s) \sum_{s', r} p(s', r \mid s, a)\,\big[r + \gamma\, v_\pi(s')\big]$$`,
        key: String.raw`Value = average of (reward + $\gamma$ × value of where you land). That one sentence is the Bellman equation.`,
        go: [[1, 't5', '2.5 Value functions']],
      },
      {
        id: 'u1-6', title: 'The best possible, and why we settle for less',
        body: String.raw`<p>The best values, $v_*$ and $q_*$, come from the best policy. The <b>Bellman optimality equation</b> is the expectation equation with the average over actions swapped for a <b>max</b>: assume you will always pick the best action.</p>
$$v_*(s) = \max_a \sum_{s', r} p(s', r \mid s, a)\,\big[r + \gamma\, v_*(s')\big]$$
<p>Once you know $q_*$, acting well is easy: in each state, pick the action with the highest $q_*$. The catch is that solving these equations exactly needs the full model and a pass over every state. Real problems rarely allow that, so the rest of the course is about getting close enough.</p>`,
        key: String.raw`Optimality = expectation equation with "average over actions" → "max over actions". Greedy on $q_*$ is optimal.`,
        go: [[1, 't6', '2.6 Optimality and approximation']],
      },
    ],
  },
  {
    unit: 2, title: 'Unit 2 · Bandits and Dynamic Programming', sub: 'The two extremes: no situations at all, and a perfect model',
    stops: [
      {
        id: 'u2-1', title: 'Explore or exploit?',
        body: String.raw`<p>Back to one situation: $k$ slot machines, the <b>k-armed bandit</b>. On each pull, the robot can <b>exploit</b> (pull the arm that looks best so far) or <b>explore</b> (pull another arm to learn more about it). It cannot do both with the same pull. Exploiting earns now; exploring may find something better and earn more later. That tension is the <b>explore–exploit dilemma</b>.</p>`,
        key: String.raw`Exploit = use your current estimates. Explore = improve them. Every exploration scheme is a way of balancing the two.`,
        go: [[2, 't1', '2.1 The explore–exploit dilemma']],
      },
      {
        id: 'u2-2', title: 'Keeping score for each arm',
        body: String.raw`<p>The robot estimates each arm's value $Q(a)$ as the average reward it has paid out. It doesn't need to store every reward: it can nudge the old estimate towards each new reward.</p>
$$Q_{n+1} = Q_n + \tfrac{1}{n}\big[R_n - Q_n\big]$$
<p>Learn the shape, not just this formula: <b>new estimate = old estimate + step size × (target − old estimate)</b>. Every update rule in Units 3–5 has exactly this shape; only the <i>target</i> changes. With a constant step size $\alpha$ instead of $1/n$, recent rewards count more, which suits arms whose payouts drift over time (non-stationary). <b>Binary bandits</b> are the special case where each pull is just success or failure.</p>`,
        key: String.raw`NewEstimate = Old + StepSize × (Target − Old). Remember this shape: it comes back in every unit.`,
        go: [[2, 't2', '2.2 Action-value estimation'], [2, 't3', '2.3 Binary bandits']],
      },
      {
        id: 'u2-3', title: 'Four ways to explore',
        body: String.raw`<p><b>ε-greedy</b>: usually pick the best arm, but with probability $\varepsilon$ pick an arm at random. The greedy arm's total chance is $1 - \varepsilon + \varepsilon/k$.</p>
<p><b>UCB</b>: add a bonus to arms you have rarely tried, so uncertainty itself attracts you: pick $\arg\max_a \big[Q(a) + c\sqrt{\ln t / N(a)}\big]$.</p>
<p><b>Softmax</b>: pick arms with probability proportional to $e^{Q(a)/\tau}$. A high temperature $\tau$ is nearly random; a low one is nearly greedy.</p>
<p><b>Learning automata</b> skip value estimates and adjust the action probabilities directly. $L_{R-P}$ (reward–penalty) moves probabilities on both success and failure; $L_{R-I}$ (reward–inaction) only moves them on success.</p>`,
        key: String.raw`ε-greedy = random sometimes. UCB = bonus for the untried. Softmax = better arms more likely. Automata = update probabilities directly.`,
        go: [[2, 't4', '2.4 Exploration schemes'], [2, 't5', '2.5 Learning automata']],
      },
      {
        id: 'u2-4', title: 'Now the other extreme: a perfect model',
        body: String.raw`<p>Suppose the robot knows the full model $p(s', r \mid s, a)$. Then it doesn't have to try anything; it can <b>plan</b>. That is <b>Dynamic Programming</b>.</p>
<p><b>Policy evaluation</b> turns the Bellman expectation equation into an update: sweep through every state, replacing its value with "reward + $\gamma$ × value of the next states", until nothing changes. <b>Policy improvement</b> then makes the policy greedy with respect to those values. The <b>policy improvement theorem</b> guarantees the new policy is at least as good as the old one.</p>`,
        key: String.raw`Evaluation: make $v$ match the policy. Improvement: make the policy greedy on $v$. Neither step can make things worse.`,
        go: [[2, 't6', '2.6 DP basics and policy evaluation'], [2, 't7', '2.7 Policy improvement']],
      },
      {
        id: 'u2-5', title: 'Policy iteration and value iteration',
        body: String.raw`<p><b>Policy iteration</b> alternates the two: evaluate fully, improve, evaluate fully, improve, and stops when the policy no longer changes. It needs few rounds, but each one is expensive.</p>
<p><b>Value iteration</b> doesn't wait for a full evaluation. It applies the <i>optimality</i> equation as an update, one sweep at a time, and reads off the greedy policy at the end:</p>
$$v_{k+1}(s) = \max_a \sum_{s', r} p(s', r \mid s, a)\,\big[r + \gamma\, v_k(s')\big]$$`,
        key: String.raw`Policy iteration = full evaluation, then improve. Value iteration = one max-sweep at a time (evaluation cut to a single sweep).`,
        go: [[2, 't8', '2.8 Policy iteration'], [2, 't9', '2.9 Value iteration']],
      },
      {
        id: 'u2-6', title: 'GPI: the pattern behind everything',
        body: String.raw`<p><b>Asynchronous DP</b> updates states in any order, in place, without full sweeps. That points to the big idea of the unit: <b>Generalised Policy Iteration</b>. Evaluation and improvement push and pull on each other at any granularity, and they settle together only at the optimal policy. Every control method from here to Unit 5 is GPI in some form.</p>
<p>DP's weakness is that it needs the model and touches every state, which becomes impossible as the number of states explodes (the <b>curse of dimensionality</b>). Unit 3 removes the need for a model.</p>`,
        key: String.raw`GPI = evaluation and improvement interacting until they agree. DP needs a model and every state, so Unit 3 drops the model.`,
        go: [[2, 't10', '2.10 Asynchronous DP'], [2, 't11', '2.11 GPI'], [2, 't12', '2.12 Efficiency and convergence of DP']],
      },
    ],
  },
  {
    unit: 3, title: 'Unit 3 · Monte Carlo and TD Learning', sub: 'No model: learn from experience',
    stops: [
      {
        id: 'u3-1', title: 'Monte Carlo: play it out, then average',
        body: String.raw`<p>Without a model, the robot learns from experience. <b>Monte Carlo</b> plays a whole episode, writes down the return that actually followed each state, and averages those returns. <b>First-visit</b> MC counts only the first time a state appears in an episode; <b>every-visit</b> MC counts them all.</p>
<p>The estimate is unbiased, because these are real returns, but noisy (high variance). It only works for tasks that end, and it can only learn once the episode is over. <b>Rollouts</b> use the same idea at decision time: simulate many episodes from the current state and pick the move whose simulations score best.</p>`,
        key: String.raw`MC target = the real return $G_t$. Unbiased but high variance; waits for the episode to end.`,
        go: [[3, 't1', '2.1 Learning without a model'], [3, 't2', '2.2 Monte Carlo prediction'], [3, 't3', '2.3 Rollouts']],
      },
      {
        id: 'u3-2', title: 'Monte Carlo control: keep exploring',
        body: String.raw`<p>To choose actions without a model, you need <b>action values</b> $q(s, a)$, because you can't look ahead with $v$ alone. So MC control estimates $q$ from episodes, then makes the policy greedier (GPI again).</p>
<p>The danger is that a purely greedy policy stops trying some actions, so their values never improve. The fixes are <b>exploring starts</b>, or an <b>ε-soft</b> policy in which every action keeps a probability of at least $\varepsilon / |\mathcal{A}|$. On-policy means the policy being learned is the same one that is exploring.</p>`,
        key: String.raw`No model → learn $q$, not $v$. Keep every action possible (ε-soft) or the estimates for some actions stop improving.`,
        go: [[3, 't4', '2.4 Monte Carlo control and on-policy learning']],
      },
      {
        id: 'u3-3', title: 'Learning one policy while following another',
        body: String.raw`<p><b>Off-policy</b> learning follows a <b>behaviour policy</b> $b$ (which explores) and learns about a <b>target policy</b> $\pi$ (often greedy). Returns gathered under $b$ are reweighted by how much more or less likely $\pi$ was to take the same actions:</p>
$$\rho_{t:T-1} = \prod_{k=t}^{T-1} \frac{\pi(A_k \mid S_k)}{b(A_k \mid S_k)}$$
<p><b>Ordinary</b> importance sampling averages $\rho G$: unbiased but can be wildly high-variance. <b>Weighted</b> importance sampling divides by the sum of the ratios: slightly biased, much steadier. Coverage is required: $b$ must sometimes take every action that $\pi$ might take.</p>`,
        key: String.raw`Off-policy MC = reweight returns by $\rho$. Ordinary IS: unbiased, high variance. Weighted IS: biased, low variance.`,
        go: [[3, 't5', '2.5 Off-policy learning and importance sampling']],
      },
      {
        id: 'u3-4', title: "TD: don't wait for the end",
        body: String.raw`<p>On the drive home you don't wait until you arrive to update your arrival time; you revise it at every junction. <b>TD(0)</b> does the same: after a single step it updates towards the reward it just received plus its <i>own guess</i> for the next state.</p>
$$V(S_t) \leftarrow V(S_t) + \alpha\,\big[\underbrace{R_{t+1} + \gamma V(S_{t+1})}_{\text{TD target}} - V(S_t)\big]$$
<p>The bracket is the <b>TD error</b> $\delta_t$. Using a guess to improve a guess is called <b>bootstrapping</b>, which TD takes from DP; learning from real samples it takes from MC. TD learns online, works on tasks that never end, and has lower variance, at the price of some bias. On a fixed batch of data, TD converges to the answer for the most likely model (certainty equivalence), while MC converges to the best fit of the observed returns.</p>`,
        key: String.raw`$\delta_t = R_{t+1} + \gamma V(S_{t+1}) - V(S_t)$. TD = sample like MC + bootstrap like DP.`,
        go: [[3, 't6', '2.6 TD(0) and the TD error'], [3, 't7', '2.7 Optimality of TD(0)']],
      },
      {
        id: 'u3-5', title: 'SARSA vs Q-learning',
        body: String.raw`<p><b>SARSA</b> (named after $S, A, R, S', A'$) updates towards the action it will <i>actually</i> take next, so it is on-policy. <b>Q-learning</b> updates towards the <i>best</i> next action, whatever it actually does, so it is off-policy and learns the optimal policy directly.</p>
$$\text{SARSA: } R + \gamma\,Q(S', A') \qquad \text{Q-learning: } R + \gamma \max_a Q(S', a)$$
<p><b>Cliff walking</b> shows the difference. Q-learning learns the shortest path along the cliff edge (optimal, but it keeps falling off while exploring), while SARSA learns a safer path because it accounts for its own random moves. <b>Expected SARSA</b> averages over the next actions instead of sampling one, which lowers variance. <b>Double Q-learning</b> keeps two estimates to remove the bias that taking a max over noisy values introduces.</p>`,
        key: String.raw`SARSA = next action you take (on-policy, safe). Q-learning = best next action (off-policy, optimal). Cliff: Q-learning on the edge, SARSA away from it.`,
        go: [[3, 't8', '2.8 SARSA'], [3, 't9', '2.9 Q-learning'], [3, 't10', '2.10 Expected SARSA and Double Q']],
      },
      {
        id: 'u3-6', title: 'No ending, and games',
        body: String.raw`<p>For tasks that run forever without discounting, <b>R-learning</b> learns the <b>average reward</b> $\rho$ per step and judges actions by how much better than average they do; the target uses $R - \rho + \max_a Q(S', a)$.</p>
<p>In board games, value the <b>afterstate</b>: the position just after your move, before the opponent replies. Many different (position, move) pairs lead to the same afterstate, so learning one value covers all of them and learning is faster.</p>`,
        key: String.raw`R-learning = average-reward TD control (no discount). Afterstates = value the board after your move.`,
        go: [[3, 't11', '2.11 R-learning'], [3, 't12', '2.12 Games and afterstates'], [3, 't13', '2.13 Putting it together']],
      },
    ],
  },
  {
    unit: 4, title: 'Unit 4 · Eligibility Traces', sub: 'Everything between one step and the whole episode',
    stops: [
      {
        id: 'u4-1', title: 'Between one step and all of them',
        body: String.raw`<p>TD(0) uses one real reward, then a guess. MC uses every real reward and no guess. <b>n-step TD</b> sits in between: use $n$ real rewards, then guess.</p>
$$G_{t:t+n} = R_{t+1} + \gamma R_{t+2} + \cdots + \gamma^{n-1} R_{t+n} + \gamma^n V(S_{t+n})$$
<p>The update has to wait $n$ steps for those rewards to arrive. A middle value of $n$ often learns faster than either extreme.</p>`,
        key: String.raw`$n = 1$ is TD(0); $n = \infty$ (to the end) is Monte Carlo. A middle $n$ is often best.`,
        go: [[4, 't1', '2.1 Who gets the credit?'], [4, 't2', '2.2 n-step TD prediction']],
      },
      {
        id: 'u4-2', title: 'Average them all: the λ-return (forward view)',
        body: String.raw`<p>Why pick one $n$? The <b>λ-return</b> averages all the n-step returns, giving weight $(1-\lambda)\lambda^{n-1}$ to the n-step return. The weights shrink as $n$ grows and add up to 1.</p>
$$G^\lambda_t = (1 - \lambda) \sum_{n=1}^{\infty} \lambda^{n-1} G_{t:t+n}$$
<p>$\lambda = 0$ gives TD(0) and $\lambda = 1$ gives Monte Carlo. This is the <b>forward view</b>: from each state you look ahead at future rewards, so in its pure form you have to wait for the episode to end.</p>`,
        key: String.raw`λ-return = weighted average of all n-step returns. λ = 0 → TD(0), λ = 1 → MC. Forward view looks ahead.`,
        go: [[4, 't3', '2.3 TD(λ) and the role of λ'], [4, 't4', '2.4 The forward view: the λ-return']],
      },
      {
        id: 'u4-3', title: 'Look back instead: eligibility traces',
        body: String.raw`<p>The <b>backward view</b> gets the same effect one step at a time. Each state carries an <b>eligibility trace</b> $e(s)$, a short-term memory of how recently and how often it was visited. At every step all traces fade by $\gamma\lambda$, and the state just visited gets a bump. Then the latest TD error is shared out to <i>every</i> state in proportion to its trace:</p>
$$V(s) \leftarrow V(s) + \alpha\,\delta_t\,e_t(s) \quad \text{for all } s$$
<p>An <b>accumulating</b> trace adds 1 on each visit, so it can grow above 1 when a state repeats. A <b>replacing</b> trace resets to 1. Credit goes to states that were visited both recently and often. Updated offline, the backward view adds up to exactly the forward view's updates.</p>`,
        key: String.raw`Trace: decay by $\gamma\lambda$ every step, +1 on a visit (accumulating) or set to 1 (replacing). Every state learns from each $\delta$ in proportion to its trace.`,
        go: [[4, 't5', '2.5 The backward view'], [4, 't6', '2.6 Eligibility traces'], [4, 't9', '2.9 Replacing and accumulating traces']],
      },
      {
        id: 'u4-4', title: 'Control with traces',
        body: String.raw`<p><b>SARSA(λ)</b> keeps traces on (state, action) pairs. When the robot finally reaches a reward, the whole recent path learns from it at once, not just the last step: one-step SARSA would credit only the final action.</p>
<p><b>Watkins's Q(λ)</b> is off-policy, so it keeps traces only while the actions it takes are greedy. The moment it takes an exploratory action, it <b>cuts</b> all traces to zero, because the rewards that follow no longer describe the greedy policy it is learning.</p>
<p>Choosing λ is a bias–variance trade-off: small λ leans on guesses (more bias, less variance), and large λ leans on real returns (less bias, more variance). A middle value usually wins.</p>`,
        key: String.raw`SARSA(λ): the whole path learns from one reward. Watkins Q(λ): cut the traces after an exploratory action.`,
        go: [[4, 't8', '2.8 SARSA(λ)'], [4, 't7', "2.7 Watkins's Q(λ)"], [4, 't10', '2.10 Bias, variance and choosing n or λ']],
      },
    ],
  },
  {
    unit: 5, title: 'Unit 5 · Function Approximation and Policy Gradients', sub: 'Too many states for a table, then skipping values entirely',
    stops: [
      {
        id: 'u5-1', title: 'Too many states for a table',
        body: String.raw`<p>Units 1–4 kept one number per state, a table. Real problems have far too many states for that: the robot would almost never see exactly the same state twice. So replace the table with a formula $\hat v(s, \mathbf{w})$ that has a small number of adjustable <b>weights</b> $\mathbf{w}$.</p>
<p>Changing one weight changes the values of many states at once. That is <b>generalisation</b>: learning about one state teaches you about similar states. Each update now looks like a supervised-learning example: "for this state, the target was this value".</p>`,
        key: String.raw`Table → formula $\hat v(s, \mathbf{w})$ with far fewer weights than states. Learning one state generalises to similar ones.`,
        go: [[5, 't1', '2.1 Why we need function approximation']],
      },
      {
        id: 'u5-2', title: 'Learning the weights: gradient descent',
        body: String.raw`<p>The goal is to make the squared error between the true and the estimated values small, weighted by how often each state is visited, $\mu(s)$. <b>Stochastic gradient descent</b> moves the weights a little downhill after each sample. It is the same shape as Unit 2, now applied to weights:</p>
$$\mathbf{w} \leftarrow \mathbf{w} + \alpha\,\big[U_t - \hat v(S_t, \mathbf{w})\big]\,\nabla \hat v(S_t, \mathbf{w})$$
<p>With the MC target $U_t = G_t$ this is true gradient descent (<b>gradient MC</b>). With the TD target $U_t = R + \gamma \hat v(S', \mathbf{w})$, the target itself depends on $\mathbf{w}$ but we ignore that, so it is only <b>semi-gradient</b> TD. It is still fast and usually converges in the linear case.</p>`,
        key: String.raw`$\mathbf{w} \mathrel{+}= \alpha\,[\text{target} - \hat v]\,\nabla\hat v$. MC target: true gradient. TD target: semi-gradient.`,
        go: [[5, 't2', '2.2 The objective and gradient descent'], [5, 't3', '2.3 Gradient MC, TD(0), TD(λ)']],
      },
      {
        id: 'u5-3', title: 'Linear features',
        body: String.raw`<p>The simplest formula is linear: describe a state by a feature vector $\mathbf{x}(s)$, and let $\hat v(s, \mathbf{w}) = \mathbf{w}^\top \mathbf{x}(s)$. Then the gradient is just $\mathbf{x}(s)$, which keeps updates cheap.</p>
<p>The art is in the features: polynomials, Fourier terms, coarse coding, and <b>tile coding</b> (several overlapping grids, each offset slightly; in each grid exactly one tile is active, so the number of active features equals the number of tilings). Linear semi-gradient TD converges to the <b>TD fixed point</b>, and <b>LSTD</b> solves for that point directly from data.</p>`,
        key: String.raw`Linear: $\hat v = \mathbf{w}^\top \mathbf{x}(s)$, gradient $= \mathbf{x}(s)$. Tile coding: active features = number of tilings.`,
        go: [[5, 't4', '2.4 Linear function approximation and features']],
      },
      {
        id: 'u5-4', title: 'Control, the deadly triad, and DQN',
        body: String.raw`<p>For control, approximate action values $\hat q(s, a, \mathbf{w})$ and act ε-greedily: <b>semi-gradient SARSA</b>, as on Mountain Car. But combining <b>function approximation + bootstrapping + off-policy</b> learning, the <b>deadly triad</b>, can make the weights blow up instead of settling.</p>
<p><b>Batch methods</b> squeeze more out of the data: least squares, <b>experience replay</b> (store past transitions and train on random samples to break correlations), and <b>DQN</b>, which is a deep network with experience replay plus a frozen <b>target network</b> for the bootstrap target. Double DQN reduces over-estimation, and <b>fitted Q iteration</b> repeatedly fits $Q$ to a fixed batch.</p>`,
        key: String.raw`Deadly triad = approximation + bootstrapping + off-policy → may diverge. DQN = replay + target network.`,
        go: [[5, 't5', '2.5 Control with function approximation'], [5, 't6', '2.6 Batch methods, replay, DQN, fitted Q']],
      },
      {
        id: 'u5-5', title: 'Skip the values: tune the behaviour',
        body: String.raw`<p>Everything so far learned values, then acted greedily on them. <b>Policy gradient</b> methods learn the policy itself, $\pi(a \mid s, \boldsymbol\theta)$, often a softmax over action preferences. They can learn genuinely random policies, handle continuous actions, and change smoothly.</p>
<p>The simplest case is the <b>gradient bandit</b> (non-associative): raise an action's preference when its reward beats the running average, and lower it otherwise. The <b>policy gradient theorem</b> gives the direction in which to improve without needing to know how the policy changes which states get visited:</p>
$$\nabla J(\boldsymbol\theta) \propto \sum_s \mu(s) \sum_a q_\pi(s, a)\, \nabla \pi(a \mid s, \boldsymbol\theta)$$`,
        key: String.raw`Value methods: learn values, then act. Policy gradient: adjust $\boldsymbol\theta$ so that good actions become more likely.`,
        go: [[5, 't7', '2.7 The gradient bandit'], [5, 't8', '2.8 The policy gradient theorem']],
      },
      {
        id: 'u5-6', title: 'REINFORCE and actor–critic',
        body: String.raw`<p><b>REINFORCE</b> estimates that gradient with Monte Carlo: after an episode, push up the log-probability of each action taken, in proportion to the return that followed. It is unbiased but noisy. Subtracting a <b>baseline</b> $b(S_t)$, often $\hat v(S_t)$, cuts the noise without adding bias.</p>
$$\boldsymbol\theta \leftarrow \boldsymbol\theta + \alpha\,\big(G_t - b(S_t)\big)\,\nabla \ln \pi(A_t \mid S_t, \boldsymbol\theta)$$
<p><b>Actor–critic</b> brings back TD. A <b>critic</b> learns $\hat v$ and supplies the TD error $\delta = R + \gamma \hat v(S') - \hat v(S)$. The <b>actor</b> then updates the policy with $\delta$ in place of the full return, every step, without waiting for the episode to end. Values and policies end up working together, which is GPI one last time.</p>`,
        key: String.raw`REINFORCE: $(G_t - b)\,\nabla\ln\pi$. Actor–critic: critic gives $\delta$, actor uses $\delta\,\nabla\ln\pi$.`,
        go: [[5, 't9', '2.9 REINFORCE and baselines'], [5, 't10', '2.10 Actor–critic methods'], [5, 't11', '2.11 Which method when']],
      },
    ],
  },
];

// The closing map: one update shape, one changing target.
export const EPILOGUE = {
  title: 'The whole map on one screen',
  lead: String.raw`Almost every update in this course is <b>new = old + step × (target − old)</b>. The units differ only in what they use as the target and how much help they need.`,
  rows: [
    ['Bandits (U2)', 'the reward just received', 'nothing', 'one situation only'],
    ['DP (U2)', String.raw`$\sum p\,[r + \gamma v(s')]$`, 'the full model', 'sweeps over every state'],
    ['Monte Carlo (U3)', String.raw`$G_t$, the real return`, 'complete episodes', 'unbiased, high variance'],
    ['TD(0), SARSA, Q (U3)', String.raw`$R + \gamma V(S')$`, 'one step', 'bootstraps, low variance'],
    ['n-step, TD(λ) (U4)', String.raw`$G_{t:t+n}$ or $G^\lambda_t$`, 'n steps, or traces', 'λ slides from TD to MC'],
    ['Function approx. (U5)', 'any of the above', 'features or a network', String.raw`update $\mathbf{w}$ along $\nabla\hat v$`],
    ['Policy gradient (U5)', String.raw`$G_t - b$ or $\delta$`, 'a parameterised policy', String.raw`update $\boldsymbol\theta$ along $\nabla\ln\pi$`],
  ],
};
