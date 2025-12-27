# strategy.py
"""
Policy strategies for the agent.

This module provides two strategy implementations:
  1. GreedyStrategy: Myopic, no exploration, immediate reward maximization
  2. IntelligentStrategy: Explores, uses uncertainty-aware value estimation
"""

import random
import math


class GreedyStrategy:
    """
    Baseline agent: Always exploits, never explores.
    Decisions based purely on immediate reward comparison.
    
    DECISION LOGIC:
      - If we have enough coins to upgrade, check if immediate reward of rolling
        at current level vs. rolling at next level warrants the upgrade.
      - Use a simple heuristic: upgrade if next level's mean reward is significantly higher.
    """
    
    def __init__(self, epsilon_min=0.0):
        """Initialize greedy strategy (epsilon is ignored)."""
        self.epsilon = 0.0
        self.epsilon_min = 0.0
    
    def decide_action(self, state, memory):
        """
        Make a decision based purely on greedy criteria.
        
        Greedy strategy: upgrade if next level's expected reward is higher than current,
        with a preference for upgrades to higher levels (to maximize growth).
        
        Returns:
            (action: str, explanation: str)
        """
        level = state["village_level"]
        coins = state["coins"]
        upgrade_cost = level * 200
        
        # Can we even upgrade?
        if coins < upgrade_cost:
            return "roll", "Greedy: Not enough coins to upgrade. Roll."
        
        # Compare immediate reward at current level vs. next level
        current_mean = memory.mean_reward(level)
        next_mean = memory.mean_reward(level + 1)
        
        # If next level is unknown, assume it scales linearly with level (reward = base * level)
        # So next level should be ~1.X times better
        if memory.sample_count(level + 1) == 0:
            if current_mean == 0:  # Haven't rolled at current level yet
                next_mean = 50 * (level + 1)  # Rough estimate
            else:
                next_mean = current_mean * ((level + 1) / level)
        
        # Decision: upgrade if next level is better
        if next_mean > current_mean * 1.05:  # 5% margin to avoid flip-flopping
            return "upgrade", f"Greedy: Next level ({level+1}) mean reward ({next_mean:.0f}) > current ({current_mean:.0f})."
        else:
            return "roll", f"Greedy: Current level mean ({current_mean:.0f}) >= next ({next_mean:.0f})."
    
    def update_epsilon(self):
        """No-op for greedy strategy."""
        pass


class IntelligentStrategy:
    """
    Advanced agent: Exploration-exploitation with uncertainty-aware value estimation.
    
    DECISION LOGIC:
      1. EXPLORATION: With probability epsilon, choose a random action.
         - Epsilon starts high, decays over time.
         - Ensures we learn about high-level environments even if mean reward seems low.
      
      2. EXPLOITATION: Estimate the value of "roll" vs. "upgrade" over a finite horizon.
         - horizon = 3 steps (empirically chosen—longer leads to negligible improvements)
         - Value includes both mean reward and a bonus for uncertain states (UCB-style)
         - Trade-off: upgrade cost now vs. higher expected reward later
    
    WHY THIS WORKS:
      - Variance-aware: states with high uncertainty get exploration bonus
      - Horizon-aware: considers 3 steps ahead, not just immediate reward
      - Cost-aware: explicitly models upgrade cost in future value
    
    FAILURE MODE (known limitation):
      - We assume the environment is Markovian (next reward depends only on current level)
      - We don't account for long-horizon strategic planning (e.g., rush to level 5, then farm)
      - Remedy: We mitigate with explicit horizon parameter and uncertainty bonus
    """
    
    def __init__(self, epsilon=0.5, epsilon_min=0.05, decay=0.98, horizon=5, discount=0.9):
        """
        Initialize intelligent strategy.
        
        Args:
            epsilon: Initial exploration rate
            epsilon_min: Minimum exploration (never fully greedy)
            decay: Multiplicative decay per step
            horizon: Number of steps to look ahead (increased from 3 to 5 for longer planning)
            discount: Discount factor (gamma) for future rewards (reduced from 0.95 to 0.9 for more aggressive planning)
        """
        self.epsilon = epsilon
        self.epsilon_min = epsilon_min
        self.decay = decay
        self.horizon = horizon
        self.discount = discount  # discount per step
    
    def decide_action(self, state, memory):
        """
        Make a decision using epsilon-greedy with value estimation.
        
        Returns:
            (action: str, explanation: str)
        """
        level = state["village_level"]
        coins = state["coins"]
        upgrade_cost = level * 200
        
        # EXPLORATION: Random action with probability epsilon
        if random.random() < self.epsilon:
            action = random.choice(["roll", "upgrade"])
            return action, f"Intelligent: EXPLORING (epsilon={self.epsilon:.3f}). Random action: {action}."
        
        # EXPLOITATION: Estimate values
        
        # Value of rolling (staying at current level)
        roll_value = self._estimate_value_roll(level, memory)
        
        # Value of upgrading (if affordable)
        if coins >= upgrade_cost:
            upgrade_value = self._estimate_value_upgrade(level, coins, upgrade_cost, memory)
            
            # Decision
            ratio = upgrade_value / (roll_value + 1e-6)  # avoid division by zero
            
            if upgrade_value > roll_value:
                explanation = (
                    f"Intelligent: EXPLOIT upgrade. "
                    f"Value(upgrade)={upgrade_value:.0f} > Value(roll)={roll_value:.0f} "
                    f"(ratio={ratio:.2f})"
                )
                return "upgrade", explanation
            else:
                explanation = (
                    f"Intelligent: EXPLOIT roll. "
                    f"Value(roll)={roll_value:.0f} >= Value(upgrade)={upgrade_value:.0f} "
                    f"(ratio={ratio:.2f})"
                )
                return "roll", explanation
        else:
            # Can't afford upgrade
            return "roll", f"Intelligent: Can't afford upgrade (cost={upgrade_cost}, have={coins}). Roll."
    
    def _estimate_value_roll(self, level, memory):
        """
        Estimate value of rolling at the current level for `horizon` steps.
        
        Value = sum over horizon of (discount^t * mean_reward(level))
               + UCB bonus for uncertain states
        
        The UCB bonus encourages exploration of high-variance states.
        """
        mean = memory.mean_reward(level)
        uncertainty = memory.uncertainty_reward(level)
        count = memory.sample_count(level)
        
        # UCB bonus: c * sqrt(ln(N) / n) where N=total observations, n=observations at this level
        # This is a simplified UCB1 that explores uncertain states
        c = 0.5  # exploration constant (tuned to be mild)
        if count > 0:
            ucb_bonus = c * math.sqrt(math.log(count + 1) / count)
        else:
            ucb_bonus = c * 2.0  # High bonus for completely unexplored states
        
        # Discounted sum over horizon
        total_value = 0.0
        for t in range(self.horizon):
            total_value += (self.discount ** t) * (mean + ucb_bonus)
        
        return total_value
    
    def _estimate_value_upgrade(self, current_level, coins, upgrade_cost, memory):
        """
        Estimate value of upgrading now and then rolling at the next level.
        
        Value = -upgrade_cost + sum over horizon of (discount^t * mean_reward(level+1))
                + UCB bonus for uncertain next state
        
        This captures the trade-off: pay now, gain later.
        """
        next_level = current_level + 1
        mean_next = memory.mean_reward(next_level)
        count_next = memory.sample_count(next_level)
        
        # UCB bonus for next level (might be entirely unknown)
        c = 0.5
        if count_next > 0:
            ucb_bonus = c * math.sqrt(math.log(count_next + 1) / count_next)
        else:
            # If completely unknown, assume rewards scale with level
            # Each level's base reward is multiplied by the level number
            current_mean = memory.mean_reward(current_level)
            if current_mean > 0:
                mean_next = current_mean * ((next_level) / current_level)
            else:
                # Very conservative: 1.3x multiplier if we haven't learned anything yet
                mean_next = 50 * next_level  # Rough initial estimate
            ucb_bonus = c * 2.0  # High exploration bonus for unknown states
        
        # Cost of upgrade (amortized immediately)
        total_value = -upgrade_cost
        
        # Discounted sum over horizon: we get horizon rolls at next level
        for t in range(self.horizon):
            discount_factor = self.discount ** (t + 1)
            total_value += discount_factor * (mean_next + ucb_bonus)
        
        return total_value
    
    def update_epsilon(self):
        """
        Decay epsilon: reduce exploration over time.
        This implements the assumption that after many observations,
        we become more confident in our estimates.
        """
        self.epsilon = max(self.epsilon_min, self.epsilon * self.decay)


def create_strategy(strategy_type="intelligent", **kwargs):
    """
    Factory function to create a strategy.
    
    Args:
        strategy_type: "greedy" or "intelligent"
        **kwargs: additional arguments passed to strategy constructor
    
    Returns:
        Strategy object (GreedyStrategy or IntelligentStrategy)
    """
    if strategy_type == "greedy":
        return GreedyStrategy(**kwargs)
    elif strategy_type == "intelligent":
        return IntelligentStrategy(**kwargs)
    else:
        raise ValueError(f"Unknown strategy type: {strategy_type}")