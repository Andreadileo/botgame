# Autonomous Agent for Probabilistic Game Environments

An autonomous agent that makes decisions under uncertainty by combining exploration, uncertainty tracking, long-horizon planning, and explainability. The goal is to analyze how agents balance exploration against exploitation, and how this trade-off manifests differently depending on the underlying reward structure.

## Features

The agent implements five key mechanisms:

1. **Exploration vs. Exploitation** (ε-greedy with decay)  
   Explores with probability ε(t) = max(0.05, 0.5 × 0.98^t), transitioning from broad learning to focused exploitation.

2. **Reward Estimation with Uncertainty**  
   Tracks mean, variance, and standard error for each state, enabling confidence-aware decisions.

3. **Long-Term Value Estimation**  
   Plans over a 5-step horizon with discount factor 0.9, including a UCB exploration bonus for uncertain states.

4. **Explainability**  
   Every decision includes a human-readable explanation of the reasoning and value estimates.

5. **Comparative Evaluation**  
   Includes both a greedy baseline (myopic exploitation) and an intelligent agent (exploration + planning).

## Experimental Design

The game environment uses a monotonic reward structure: `reward = base_value × village_level`. This is intentional. It creates a setting where exploration has a clear cost but no hidden benefit—exposing whether the agent can recognize when exploration is wasteful.

## Results

| Agent | Final Level | Final Coins |
|-------|------------|------------|
| Greedy | ~12 | ~$1,000 |
| Intelligent | ~7 | ~$3,500 |

**Interpretation:**  
In this monotonic environment, the greedy agent reaches higher levels faster. The intelligent agent accumulates more wealth by being more cautious about upgrades. The exploration mechanism adds variance without discovering additional value—revealing the cost of learning when the underlying structure is straightforward.

## Quick Start

```bash
# Validate all components
python test_agent.py

# Run comparative evaluation
cd agent
python main.py
```

## Project Structure

```
botgame/
├── agent/
│   ├── agent.py          # Main orchestration loop
│   ├── environment.py    # Game simulation
│   ├── memory.py         # Reward statistics with uncertainty
│   ├── strategy.py       # Greedy and intelligent policies
│   ├── main.py          # Comparative evaluation
│   └── __init__.py
├── test_agent.py        # Component validation
├── README.md            # This file
├── LICENSE              # MIT License
└── .gitignore
```

## Design Notes

**Uncertainty Tracking**  
Standard error = σ / √n indicates confidence in the mean estimate. High variance or few samples → favor exploration.

**Value Estimation**  
V(s) = Σ(γ^t × (μ(s) + UCB)) plans ahead while acknowledging uncertainty.

**Epsilon Decay**  
Moves from 50% to 5% exploration over 60 turns, balancing early learning with later exploitation.

**Baseline Comparison**  
Greedy maximizes immediate reward. Intelligent estimates future value. In monotonic environments, this trade-off is unfavorable for the intelligent agent. In complex environments, it would not be.

## Requirements

- Python 3.7+
- No external dependencies (plain Python)

## License

MIT License - see [LICENSE](LICENSE) file
