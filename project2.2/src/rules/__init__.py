"""
Rules module for T-shirt game simulation.

Person A:
- Base rule: MajorityRule (strongest cumulative reward)
- New rule: Hysteresis (need 2+ consecutive same obs to switch)

Person B:
- Base rule: ImitateBest (strongest cumulative reward)
- New rule: MinoritySeeker (switch if local minority)
"""