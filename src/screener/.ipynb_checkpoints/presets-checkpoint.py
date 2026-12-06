"""Predefined screener presets.

This module provides reusable screening configurations
for common investment strategies.
"""

from engine import load_financial_ratios, load_config, apply_filters


def run_preset(name):
    """Run a predefined stock screener preset."""

    df = load_financial_ratios()

    config = load_config()

    if name not in config:

        raise ValueError(f"{name} not found.")

    result = apply_filters(df, config[name])

    print("\n===================================")
    print(f"Preset : {name}")
    print("===================================\n")

    print(result.head())

    print()

    print("Companies Found:")

    print(len(result))

    return result


if __name__ == "__main__":

    presets = [
        "quality_compounder",
        "value_pick",
        "growth_accelerator",
        "dividend_champion",
        "debt_free_blue_chip",
        "turnaround_watch",
    ]

    for preset in presets:

        run_preset(preset)
