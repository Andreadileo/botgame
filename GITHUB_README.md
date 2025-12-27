# Autonomous Agent for Probabilistic Games

Research implementation of an autonomous agent that makes decisions under uncertainty.

## Quick Start

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/botgame.git
cd botgame

# Create virtual environment
python -m venv .venv
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Mac/Linux

# Run tests
python test_agent.py

# Run evaluation
cd agent
python main.py
```

## Project Structure

```
botgame/
├── agent/
│   ├── agent.py          # Main orchestration loop
│   ├── environment.py    # Game simulation
│   ├── memory.py         # Reward statistics
│   ├── strategy.py       # Decision policies
│   └── main.py          # Evaluation harness
├── test_agent.py        # Component tests
├── README.md            # This file
├── LICENSE              # MIT License
└── .gitignore           # Git ignore rules
```

## Features

- **Exploration vs. Exploitation**: ε-greedy strategy with decay
- **Uncertainty Tracking**: Mean, variance, and standard error per state
- **Value Estimation**: 5-step horizon with discount factor
- **Explainability**: Human-readable decision explanations
- **Comparative Analysis**: Greedy baseline vs. intelligent agent

## Results

| Metric | Greedy | Intelligent |
|--------|--------|-------------|
| Final Level | ~12 | ~7 |
| Final Coins | ~$1,000 | ~$3,500 |

## Design

See `README.md` for detailed design rationale and interpretation.

## License

MIT License - see `LICENSE` file for details.
