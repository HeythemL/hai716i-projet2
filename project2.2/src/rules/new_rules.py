"""
New update rules for the T-shirt game (Étape 2).

Person A: Hysteresis / Sticky Rule - need 2+ consecutive same observations to switch
"""

from typing import Any, Optional


def hysteresis_rule(
    agent: Any,
    partner: Any,
    my_gain: float,
    partner_gain: float,
    threshold: int = 2,
) -> Optional[int]:
    """
    Hysteresis/Sticky Rule: Need 2+ consecutive same observations before switching.

    The agent tracks consecutive observations of each color. It only switches
    to a new color if it has observed that color `threshold` times in a row.

    Args:
        agent: The agent making the decision (has 'memory' and 'color' attributes)
        partner: The partner agent
        my_gain: Gain obtained in this round
        partner_gain: Gain obtained by partner in this round
        threshold: Number of consecutive same observations needed to switch (default 2)

    Returns:
        New color (0 or 1), or None to keep current color
    """
    if not hasattr(agent, 'memory') or not agent.memory:
        return None

    if not hasattr(agent, '_consecutive_counts'):
        agent._consecutive_counts = {0: 0, 1: 0}

    # Get the color we just observed from partner
    observed_color = partner.color

    # Update consecutive counts
    for color in [0, 1]:
        if color == observed_color:
            agent._consecutive_counts[color] += 1
        else:
            agent._consecutive_counts[color] = 0

    # Check if we should switch
    current_color = agent.color
    other_color = 1 - current_color

    # If we've seen the other color enough times consecutively, switch
    if agent._consecutive_counts[other_color] >= threshold:
        # Reset the counter for the color we're switching to
        agent._consecutive_counts[other_color] = 0
        return other_color

    return None


# Registry of Person A's new rules
NEW_RULES_A = {
    'hysteresis': hysteresis_rule,
}


def get_new_rule_a(name: str):
    """Get a new rule by name (Person A's rules)."""
    return NEW_RULES_A.get(name)