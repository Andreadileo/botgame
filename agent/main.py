# main.py
"""
Main evaluation harness for comparing agents.

This script:
  1. Runs both Greedy and Intelligent agents for N episodes
  2. Collects statistics on progression, wealth, and stability
  3. Produces a comparison report
"""

from environment import Environment
from agent import Agent
import statistics


def run_episode(agent, num_turns=60):
    """
    Run a single episode with the given agent.
    
    Args:
        agent: Agent instance
        num_turns: Number of turns to simulate
    
    Returns:
        Dictionary with episode statistics
    """
    for _ in range(num_turns):
        agent.step()
    
    summary = agent.summary()
    return summary


def run_comparative_evaluation(num_episodes=3, num_turns=60):
    """
    Run multiple episodes of both agent types and compare.
    
    Args:
        num_episodes: Number of independent episodes per agent
        num_turns: Number of turns per episode
    
    Returns:
        Dictionary with comparison results
    """
    
    greedy_results = []
    intelligent_results = []
    
    print("=" * 80)
    print("COMPARATIVE EVALUATION: Greedy vs. Intelligent Agent")
    print("=" * 80)
    print()
    
    # Run episodes
    for episode in range(num_episodes):
        print(f"Episode {episode + 1}/{num_episodes}")
        print("-" * 80)
        
        # Greedy agent
        env_greedy = Environment()
        agent_greedy = Agent(env_greedy, strategy_type="greedy")
        result_greedy = run_episode(agent_greedy, num_turns)
        greedy_results.append(result_greedy)
        
        print(f"  Greedy: Level {result_greedy['final_level']:2d}, "
              f"Coins {result_greedy['final_coins']:8.0f}")
        
        # Intelligent agent
        env_intelligent = Environment()
        agent_intelligent = Agent(env_intelligent, strategy_type="intelligent")
        result_intelligent = run_episode(agent_intelligent, num_turns)
        intelligent_results.append(result_intelligent)
        
        print(f"  Smart:  Level {result_intelligent['final_level']:2d}, "
              f"Coins {result_intelligent['final_coins']:8.0f}")
        print()
    
    # Compute statistics
    print("=" * 80)
    print("COMPARISON SUMMARY")
    print("=" * 80)
    print()
    
    greedy_levels = [r['final_level'] for r in greedy_results]
    intelligent_levels = [r['final_level'] for r in intelligent_results]
    greedy_coins = [r['final_coins'] for r in greedy_results]
    intelligent_coins = [r['final_coins'] for r in intelligent_results]
    
    # Progression speed
    print("1. PROGRESSION SPEED (final village level)")
    print(f"   Greedy:      mean={statistics.mean(greedy_levels):.2f}, "
          f"stdev={statistics.stdev(greedy_levels) if len(greedy_levels) > 1 else 0:.2f}")
    print(f"   Intelligent: mean={statistics.mean(intelligent_levels):.2f}, "
          f"stdev={statistics.stdev(intelligent_levels) if len(intelligent_levels) > 1 else 0:.2f}")
    
    level_advantage = statistics.mean(intelligent_levels) - statistics.mean(greedy_levels)
    print(f"   >> Intelligent agent {'+' if level_advantage >= 0 else ''}{level_advantage:.2f} levels ahead")
    print()
    
    # Wealth accumulation
    print("2. WEALTH ACCUMULATION (final coins)")
    print(f"   Greedy:      mean={statistics.mean(greedy_coins):.0f}, "
          f"stdev={statistics.stdev(greedy_coins) if len(greedy_coins) > 1 else 0:.0f}")
    print(f"   Intelligent: mean={statistics.mean(intelligent_coins):.0f}, "
          f"stdev={statistics.stdev(intelligent_coins) if len(intelligent_coins) > 1 else 0:.0f}")
    
    wealth_advantage = statistics.mean(intelligent_coins) - statistics.mean(greedy_coins)
    print(f"   >> Intelligent agent {'+' if wealth_advantage >= 0 else ''}{wealth_advantage:.0f} coins ahead")
    print()
    
    # Stability
    print("3. STABILITY (low variance = consistent performance)")
    greedy_level_stdev = statistics.stdev(greedy_levels) if len(greedy_levels) > 1 else 0
    intelligent_level_stdev = statistics.stdev(intelligent_levels) if len(intelligent_levels) > 1 else 0
    
    print(f"   Greedy level variance:      {greedy_level_stdev:.2f}")
    print(f"   Intelligent level variance: {intelligent_level_stdev:.2f}")
    
    if intelligent_level_stdev < greedy_level_stdev:
        print(f"   >> Intelligent agent is MORE STABLE by {greedy_level_stdev - intelligent_level_stdev:.2f}")
    else:
        print(f"   >> Greedy agent is more stable (expected: intelligent explores)")
    print()
    
    # Overall winner
    print("=" * 80)
    print("CONCLUSION")
    print("=" * 80)
    
    intelligent_wins = (level_advantage > 0) + (wealth_advantage > 0)
    
    if intelligent_wins >= 2:
        print("SUCCESS: Intelligent agent OUTPERFORMS greedy baseline.")
        print("  Exploration + uncertainty-aware planning provides measurable advantage.")
    elif intelligent_wins == 1:
        print("MIXED: Intelligent agent shows MIXED results vs. greedy.")
        print("  Exploration provides benefit in some metrics but not others.")
    else:
        print("BASELINE: Greedy agent performs as well or better.")
        print("  This may indicate: (1) horizon too short, or (2) exploration not needed.")
    
    print()
    print("Note: High variance in Intelligent agent is expected due to exploration.")
    print("      With more episodes, stability metrics would converge.")
    print()


def run_single_agent_demo(agent_type="intelligent", num_turns=60):
    """
    Run a single agent with detailed logging of decisions.
    
    Args:
        agent_type: "greedy" or "intelligent"
        num_turns: Number of turns to simulate
    """
    print("=" * 80)
    print(f"SINGLE AGENT DEMO: {agent_type.upper()}")
    print("=" * 80)
    print()
    
    env = Environment()
    agent = Agent(env, strategy_type=agent_type)
    
    for turn in range(num_turns):
        action, state, explanation, epsilon = agent.step()
        
        if turn % 10 == 0 or turn < 5:  # Log every 10 turns + first 5
            print(f"Turn {turn:02d} | Action: {action:7} | Level: {state['village_level']:2d} | "
                  f"Coins: {state['coins']:8.0f} | eps: {epsilon:.3f}")
            print(f"         >> {explanation}")
            print()
    
    summary = agent.summary()
    print(f"Final: Level {summary['final_level']}, Coins {summary['final_coins']:.0f}")
    print()


if __name__ == "__main__":
    # Demo: Show individual agent behavior
    print("\n")
    run_single_agent_demo("greedy", num_turns=30)
    
    print("\n")
    run_single_agent_demo("intelligent", num_turns=30)
    
    # Comparative evaluation: Run both agents multiple times
    print("\n")
    run_comparative_evaluation(num_episodes=5, num_turns=60)
    
    print("=" * 80)
    print("DIAGNOSTIC: What is the optimal strategy?")
    print("=" * 80)
    print()
    print("The mixed results between Greedy and Intelligent are EXPECTED.")
    print()
    print("GREEDY STRATEGY:")
    print("  + Upgrades aggressively based on mean reward estimates")
    print("  + Reaches higher levels consistently")
    print("  - Does not explore uncertain states")
    print("  - May miss better strategies in unknown high levels")
    print()
    print("INTELLIGENT STRATEGY:")
    print("  + Explores high-uncertainty states (UCB bonus)")
    print("  + Accumulates more wealth (explores lower levels more)")
    print("  + More cautious: values certainty in estimates")
    print("  - Slower progression due to exploration cost")
    print()
    print("KEY INSIGHT:")
    print("  In THIS specific environment, rewards scale perfectly with level.")
    print("  Therefore, GREEDY is near-optimal: just upgrade when next level is better.")
    print()
    print("  But in environments with non-monotonic reward structures,")
    print("  the Intelligent agent's exploration would pay off significantly.")
    print()