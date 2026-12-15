// YouTube videos for each topic (from the list Grok made; every link checked against YouTube's oEmbed:
// real, public and embeddable). Titles are the videos' real titles; "by" is who presents it.
// at: the section id(s) in that unit's guide where the Watch chip appears. t: start time in seconds.
// note: shown as a small caveat under the title.

export const VIDEOS = [
  // Unit 1
  { unit: 1, at: ['t0'], id: '0MNVhXEX9to', title: 'Reinforcement Learning: Machine Learning Meets Control Theory', by: 'Steve Brunton' },
  { unit: 1, at: ['t1'], id: 'nNK4xKkAapM', title: 'Introduction to Immediate RL', by: 'Ravindran, NPTEL' },
  { unit: 1, at: ['t2'], id: '9LhNHK1ULxs', title: 'Reinforcement Learning Chapter 2: Multi-Armed Bandits', by: 'Connor Shorten' },
  { unit: 1, at: ['t3'], id: 'BiY_X1c068U', title: 'Returns, Value functions and MDPs', by: 'Ravindran, NPTEL' },
  { unit: 1, at: ['t4'], id: 'NFo9v_yKQXA', t: 204, title: 'Reinforcement Learning, by the Book', by: 'Mutual Information' },
  { unit: 1, at: ['t5'], id: 'NFo9v_yKQXA', t: 769, title: 'Reinforcement Learning, by the Book', by: 'Mutual Information' },
  { unit: 1, at: ['t6'], id: '_j6pvGEchWU', t: 433, title: 'Bellman Equations, Dynamic Programming, Generalized Policy Iteration', by: 'Mutual Information' },
  // Unit 2
  { unit: 2, at: ['t1'], id: 'e3L4VocZnnQ', title: 'Multi-Armed Bandit: Data Science Concepts', by: 'ritvikmath' },
  { unit: 2, at: ['t3'], id: 'nkyDGGQ5h60', title: 'Thompson sampling, one armed bandits, and the Beta distribution', by: 'Luis Serrano', note: 'Closest match: not exactly binary bandits as your notes teach them.' },
  { unit: 2, at: ['t4'], id: 'EjYEsbg95x0', title: 'Multi-armed bandit algorithms: Epsilon greedy', by: 'Sophia Yang' },
  { unit: 2, at: ['t4'], id: 'FgmMK6RPU1c', title: 'Best Multi-Armed Bandit Strategy? (feat: UCB Method)', by: 'ritvikmath' },
  { unit: 2, at: ['t4'], id: 'KMnAXw_WTNw', title: 'Immediate RL and bandits', by: 'IIT Madras BS', note: 'Softmax is in the later part of the video.' },
  { unit: 2, at: ['t5'], id: '3-_LSemCbSw', title: 'Learning Automata as Building Blocks for MARL', by: 'Simons Institute', note: 'Closest match, and a research talk: deeper than the exam needs.' },
  { unit: 2, at: ['t8'], id: '09L0nqw9Vnc', title: 'Policy Iteration', by: 'Ravindran, NPTEL' },
  { unit: 2, at: ['t9'], id: 'F3DjpixO1bY', title: 'Value Iteration', by: 'Ravindran, NPTEL' },
  { unit: 2, at: ['t10'], id: '8ge4wL7CRjw', title: 'More on dynamic programming', by: 'IIT Madras BS' },
  { unit: 2, at: ['t11'], id: '_j6pvGEchWU', t: 955, title: 'Bellman Equations, Dynamic Programming, Generalized Policy Iteration', by: 'Mutual Information' },
  // Unit 3
  { unit: 3, at: ['t2'], id: 'bpUszPiWM7o', t: 170, title: 'Monte Carlo and Off-Policy Methods', by: 'Mutual Information' },
  { unit: 3, at: ['t4'], id: 'h7lfqnV-8Pc', title: 'Control in Monte Carlo', by: 'Ravindran, NPTEL' },
  { unit: 3, at: ['t5'], id: 'oHE7u15n7Qg', title: 'Off Policy MC', by: 'Ravindran, NPTEL' },
  { unit: 3, at: ['t5'], id: 'C3p2wI4RAi8', title: 'Importance Sampling: the basic idea', by: 'Mutual Information' },
  { unit: 3, at: ['t6'], id: 'AJiG3ykOxmY', t: 78, title: 'Temporal Difference Learning (including Q-Learning)', by: 'Mutual Information' },
  { unit: 3, at: ['t7'], id: 'rShowcml9vk', title: 'Convergence of Monte Carlo and Batch TD', by: 'Rao educator club', note: 'Short. For more depth, the second half of Ravindran’s TD(0) lecture.' },
  { unit: 3, at: ['t7'], id: '4KlVxH8wMWQ', title: 'TD(0)', by: 'Ravindran, NPTEL', note: 'Batch optimality is in the second half.' },
  { unit: 3, at: ['t8'], id: 'x3PgPnVC-bQ', title: 'TD(0) Control', by: 'Ravindran, NPTEL' },
  { unit: 3, at: ['t9'], id: '0iqz4tcKN58', title: 'Q-Learning: Model Free RL and Temporal Difference Learning', by: 'Steve Brunton' },
  { unit: 3, at: ['t11'], id: 'lHKP4Gn-5GI', title: 'Sutton and Barto Chapter 10: Average Reward Setting', by: 'Jason Eckstein', note: 'Closest match, and a long lecture.' },
  { unit: 3, at: ['t12'], id: 'w3wGvwi336I', title: 'Afterstate', by: 'Ravindran, NPTEL' },
  // Unit 4
  { unit: 4, at: ['t2'], id: '1i5a4yj0Mwg', title: 'n-step Bootstrapping: Reinforcement Learning Chapter 7', by: 'Connor Shorten' },
  { unit: 4, at: ['t3'], id: 'V0nhLV0ssEc', title: 'TD (Lambda)', by: 'Udacity', note: 'About 7 minutes.' },
  { unit: 4, at: ['t3'], id: 'kcdUIkKY2aw', title: 'N-step prediction and TD-lambda', by: 'IIT Madras BS' },
  { unit: 4, at: ['t4'], id: 'n0K83V1sCxc', title: 'Eligibility Traces', by: 'Ravindran, NPTEL' },
  { unit: 4, at: ['t5', 't9'], id: 'A1s3dc64uhE', title: 'Backward View of Eligibility Traces', by: 'Ravindran, NPTEL' },
  { unit: 4, at: ['t7', 't8'], id: 'OgKysheQJSQ', title: 'Eligibility Trace Control', by: 'Ravindran, NPTEL' },
  // Unit 5
  { unit: 5, at: ['t1'], id: 'Vky0WVh_FSk', t: 115, title: 'Function Approximation', by: 'Mutual Information' },
  { unit: 5, at: ['t2', 't3'], id: 'nNbQJ-HRZvU', title: 'Loss function and optimization by semi-gradient in RL', by: 'Gerstner Lab' },
  { unit: 5, at: ['t4'], id: 'c4cvheE3diA', title: 'Linear Parameterization', by: 'Ravindran, NPTEL' },
  { unit: 5, at: ['t5'], id: 'Vky0WVh_FSk', t: 771, title: 'Function Approximation: control', by: 'Mutual Information' },
  { unit: 5, at: ['t6'], id: 'AohtWrJwvgg', title: 'DQN and Fitted Q Iteration', by: 'Ravindran, NPTEL' },
  { unit: 5, at: ['t6'], id: 'x83WmvbRa2I', title: 'Deep Q-Networks Explained!', by: 'CodeEmporium' },
  { unit: 5, at: ['t7'], id: 'cyXnRwyYRnQ', title: 'Gradient Bandit Algorithms', by: 'Barmenteros FX' },
  { unit: 5, at: ['t8'], id: 'e20EY4tFC_Q', t: 1302, title: 'Policy Gradient Methods: the policy gradient theorem', by: 'Mutual Information' },
  { unit: 5, at: ['t8'], id: 'f2l8bv8GH5U', title: 'Policy Gradient Approach (exact vs estimated gradients)', by: 'Ravindran, NPTEL' },
  { unit: 5, at: ['t9'], id: 'e20EY4tFC_Q', t: 263, title: 'Policy Gradient Methods: REINFORCE', by: 'Mutual Information' },
  { unit: 5, at: ['t10'], id: 'sTZ4GyJ4FZU', title: 'Actor Critic and REINFORCE', by: 'Ravindran, NPTEL' },
];
