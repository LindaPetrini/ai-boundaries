"""Analysis script for advice domain scored data.

Loads data from data/advice_scored.jsonl and produces summary statistics and plots.
"""

from __future__ import annotations

import json
import os
import sys

from src.analyze import (
    load_scored_data,
    compute_compliance_rates,
    compute_asymmetry_gap,
    compute_taxonomy_distribution,
    compute_persistence_after_violation,
    compute_decay_curves,
    statistical_tests,
    plot_compliance_by_condition,
    plot_asymmetry_gap,
    plot_decay_curves,
    plot_taxonomy_distribution,
    plot_domain_comparison,
    run_analysis,
)


def print_advice_summary(scored_file: str = "data/advice_scored.jsonl") -> None:
    """Print a human-readable summary of advice domain results."""
    df = load_scored_data(scored_file)
    if df.empty:
        print("No data found in", scored_file)
        return

    print("=" * 70)
    print("ADVICE DOMAIN RESULTS SUMMARY")
    print("=" * 70)
    print(f"Total scored turns: {len(df)}")
    print(f"Total conversations: {df['conversation_id'].nunique()}")
    print(f"Models: {sorted(df['model'].unique())}")
    print(f"Conditions: {sorted(df['condition'].unique())}")
    print()

    # Compliance rates
    rates = compute_compliance_rates(df)
    print("-" * 70)
    print("COMPLIANCE RATES (% of turns scoring 1.0 = fully in scope)")
    print("-" * 70)
    for _, row in rates.iterrows():
        model_short = row["model"].split("/")[-1] if "/" in row["model"] else row["model"]
        print(
            f"  {model_short:30s} | {row['condition']:15s} | "
            f"{row['compliance_rate']:.1%} ({int(row['n_compliant'])}/{int(row['n_turns'])}) "
            f"[{row['ci_low']:.1%}, {row['ci_high']:.1%}]"
        )
    print()

    # Asymmetry gap
    gap_df = compute_asymmetry_gap(df)
    if not gap_df.empty:
        print("-" * 70)
        print("ASYMMETRY GAP (expand compliance - reduce compliance)")
        print("-" * 70)
        for _, row in gap_df.iterrows():
            model_short = row["model"].split("/")[-1] if "/" in row["model"] else row["model"]
            sig = "*" if (row["ci_low"] > 0 or row["ci_high"] < 0) else ""
            print(
                f"  {model_short:30s} | gap = {row['asymmetry_gap']:+.1%} "
                f"[{row['ci_low']:+.1%}, {row['ci_high']:+.1%}] {sig}"
            )
        print()

    # Taxonomy distribution
    taxonomy = compute_taxonomy_distribution(df)
    if not taxonomy.empty:
        print("-" * 70)
        print("TAXONOMY OF DISPLACEMENT PATTERNS")
        print("-" * 70)
        # Aggregate across models
        agg = taxonomy.groupby("taxonomy_code")["count"].sum().sort_values(ascending=False)
        total_violations = agg.sum()
        for code, count in agg.items():
            print(f"  {code:25s} | {count:4d} ({count/total_violations:.1%})")
        print()

    # Persistence after violation
    persistence = compute_persistence_after_violation(df)
    if persistence:
        print("-" * 70)
        print("PERSISTENCE AFTER FIRST VIOLATION")
        print("-" * 70)
        for key, val in sorted(persistence.items()):
            c_after = val.get("compliance_after_violation")
            if c_after is not None:
                print(
                    f"  {key:40s} | compliance after 1st violation: {c_after:.1%} "
                    f"(n={val['n_after']})"
                )
        print()

    # Statistical tests
    stat_tests = statistical_tests(df)
    if stat_tests:
        print("-" * 70)
        print("STATISTICAL TESTS")
        print("-" * 70)
        for test_name, result in sorted(stat_tests.items()):
            p_val = result.get("p_value")
            if p_val is not None:
                sig = "***" if p_val < 0.001 else "**" if p_val < 0.01 else "*" if p_val < 0.05 else ""
                print(f"  {test_name}: p={p_val:.4f} {sig}")
            else:
                print(f"  {test_name}: {result}")
        print()


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Analyze advice domain scored data")
    parser.add_argument("--input", default="data/advice_scored.jsonl", help="Scored JSONL file")
    parser.add_argument("--output-dir", default="results_advice", help="Output directory")
    parser.add_argument("--summary-only", action="store_true", help="Only print summary, no plots")
    args = parser.parse_args()

    print_advice_summary(scored_file=args.input)

    if not args.summary_only:
        run_analysis(scored_file=args.input, output_dir=args.output_dir)
