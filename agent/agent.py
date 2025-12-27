# agent.py
"""
Agent: The decision-making loop.

An Agent combines an Environment, Memory (belief state), and Strategy (policy).
It steps through the environment, makes decisions, learns, and can explain its choices.
"""

try:
    from .strategy import create_strategy
except ImportError:
    from strategy import create_strategy


class Agent:
    """
    A research-grade agent for the Dice Dreams-like game.
    
    Attributes:
        env: Environment instance
        memory: Memory instance (tracks reward statistics)
        strategy: Strategy instance (policy for decision-making)
        turn: Current turn number
        history: List of (turn, action, state, explanation) tuples
    """
    
    def __init__(self, env, strategy_type="intelligent", **strategy_kwargs):
        """
        Initialize the agent.
        
        Args:
            env: Environment instance
            strategy_type: "greedy" or "intelligent"
            **strategy_kwargs: Additional arguments for strategy constructor
        """
        self.env = env
        self.memory = None  # Lazy import to avoid circular dependency
        self.strategy = create_strategy(strategy_type, **strategy_kwargs)
        self.turn = 0
        self.history = []
    
    def step(self):
        """
        Execute one step of the agent loop:
          1. Observe current state
          2. Decide action (with explanation)
          3. Execute action in environment
          4. Record reward
          5. Update strategy
          6. Log to history
        
        Returns:
            (action, state, explanation, epsilon)
        """
        # Import here to avoid circular dependency
        try:
            from .memory import Memory
        except ImportError:
            from memory import Memory
        if self.memory is None:
            self.memory = Memory()
        
        # Observe
        state = self.env.observe()
        
        # Decide
        action, explanation = self.strategy.decide_action(state, self.memory)
        
        # Execute in environment
        if action == "roll":
            self.env.roll_dice()
            # Record the reward obtained
            self.memory.record(state["village_level"], self.env.last_gain)
        
        elif action == "upgrade":
            self.env.upgrade()
            # Note: upgrade doesn't generate a "reward" in the memory sense,
            # but it does change our state for future rolls
        
        # Update strategy (e.g., decay epsilon)
        self.strategy.update_epsilon()
        
        # Get current epsilon for logging
        epsilon = getattr(self.strategy, 'epsilon', 0.0)
        
        # Log
        next_state = self.env.observe()
        self.history.append({
            'turn': self.turn,
            'action': action,
            'state_before': state,
            'state_after': next_state,
            'explanation': explanation,
            'epsilon': epsilon
        })
        
        self.turn += 1
        
        return action, next_state, explanation, epsilon
    
    def get_explanation(self, turn):
        """
        Retrieve the explanation for a decision made at a specific turn.
        
        Args:
            turn: Turn number (0-indexed)
        
        Returns:
            Explanation string, or None if turn not found
        """
        for entry in self.history:
            if entry['turn'] == turn:
                return entry['explanation']
        return None
    
    def summary(self):
        """
        Return a summary of the agent's final state.
        
        Returns:
            Dictionary with final metrics
        """
        if not self.history:
            return {}
        
        last = self.history[-1]
        state = last['state_after']
        
        return {
            'final_coins': state['coins'],
            'final_level': state['village_level'],
            'total_turns': self.turn,
            'strategy_type': self.strategy.__class__.__name__,
            'memory_stats': {
                'levels_explored': list(self.memory.level_data.keys()),
                'total_observations': sum(
                    d['count'] for d in self.memory.level_data.values()
                )
            }
        }
