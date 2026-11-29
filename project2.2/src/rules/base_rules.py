"""
Base update rules for the T-shirt game.

Person A: Majority Rule (strongest cumulative reward from course)
"""

from typing import Any, Optional
from collections import Counter


def majority_rule(
    agent: Any,
    partner: Any,
    my_gain: float,
    partner_gain: float,
) -> Optional[int]:
    """
    Majority Rule: Agent looks at own memory of partner colors, picks the majority.

    This is the rule with the strongest cumulative reward from the course.
    The agent examines its memory of past interactions and chooses the color
    that its partners have used most frequently.

    Args:
        agent: The agent making the decision (has 'memory' and 'color' attributes)
        partner: The partner agent (not used in this rule)
        my_gain: Gain obtained in this round
        partner_gain: Gain obtained by partner in this round

    Returns:
        New color (0 or 1), or None to keep current color
    """
    if not hasattr(agent, 'memory') or not agent.memory:
        return None  # No memory yet, keep current color

    # Count partner colors seen in memory (what the agent observed from others)
    color_counts = Counter()
    for entry in agent.memory:
        color_counts[entry['partner_color']] += 1

    if not color_counts:
        return None

    # Get majority color among observed partners
    majority_color = color_counts.most_common(1)[0][0]

    # If tie, keep current color
    if len(color_counts) > 1 and color_counts.most_common(2)[0][1] == color_counts.most_common(2)[1][1]:
        return None

    return majority_color


# Registry of Person A's base rules
BASE_RULES_A = {
    'majority': majority_rule,
}


def get_base_rule_a(name: str):
    """Get a base rule by name (Person A's rules)."""
    return BASE_RULES_A.get(name)