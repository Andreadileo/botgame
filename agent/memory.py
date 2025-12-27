# memory.py
"""
Memory: Tracks reward statistics per village level.

Stores:
  - count: number of observations
  - sum: sum of rewards
  - sum_sq: sum of squared rewards (for variance calculation)

This allows calculation of:
  - mean: E[X]
  - variance: E[X^2] - E[X]^2
  - std_dev: sqrt(variance)
  - uncertainty: std_dev / sqrt(count) (standard error)

Uncertainty (rather than variance) is used in decision-making because
it represents how confident we are in the mean estimate.
"""

class Memory:
    def __init__(self):
        self.level_data = {}  # level -> {"count": int, "sum": float, "sum_sq": float}

    def record(self, level, reward):
        """
        Record a reward observation at a given village level.
        
        Args:
            level: village level (int >= 1)
            reward: amount gained (float)
        """
        if level not in self.level_data:
            self.level_data[level] = {"count": 0, "sum": 0.0, "sum_sq": 0.0}
        
        self.level_data[level]["count"] += 1
        self.level_data[level]["sum"] += reward
        self.level_data[level]["sum_sq"] += reward ** 2

    def mean_reward(self, level):
        """
        Return the empirical mean reward at a given level.
        If level has no observations, return 0.
        """
        if level not in self.level_data or self.level_data[level]["count"] == 0:
            return 0.0
        
        data = self.level_data[level]
        return data["sum"] / data["count"]

    def variance_reward(self, level):
        """
        Return the empirical variance of rewards at a given level.
        Variance = E[X^2] - E[X]^2
        """
        if level not in self.level_data or self.level_data[level]["count"] < 2:
            return 0.0
        
        data = self.level_data[level]
        n = data["count"]
        mean = data["sum"] / n
        mean_sq = data["sum_sq"] / n
        
        # Avoid numerical errors from subtraction
        var = mean_sq - mean ** 2
        return max(0.0, var)

    def std_dev_reward(self, level):
        """
        Return the empirical standard deviation of rewards at a given level.
        """
        return self.variance_reward(level) ** 0.5

    def uncertainty_reward(self, level):
        """
        Return the standard error of the mean estimate (uncertainty).
        
        Uncertainty = std_dev / sqrt(count)
        
        This decreases as we observe more samples, making our confidence
        in the mean estimate higher.
        """
        if level not in self.level_data or self.level_data[level]["count"] == 0:
            return 0.0
        
        data = self.level_data[level]
        std_dev = self.std_dev_reward(level)
        count = data["count"]
        
        if count == 1:
            return std_dev  # high uncertainty with only one sample
        
        return std_dev / (count ** 0.5)

    def sample_count(self, level):
        """
        Return the number of observations at a given level.
        """
        if level not in self.level_data:
            return 0
        return self.level_data[level]["count"]
