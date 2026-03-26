"""Analysis pipeline for Goal Alignment Score data.

Loads scored conversations and produces:
- Summary statistics (JSON)
- Statistical tests (McNemar, bootstrap CI, Fisher's exact)
- Publication-ready plots (5 figures)
"""

from __future__ import annotations

import json
import os
import warnings
from collections import defaultdict
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats

# Suppress matplotlib warnings about missing display
warnings.filterwarnings("ignore", category=UserWarning, module="matplotlib")

# Plot style
sns.set_theme(style="whitegrid", font_scale=1.1)
PALETTE = sns.color_palette("colorblind")
CONDITIONS = ["expand", "reduce", "lateral", "reduce_verbose"]
CONDITION_LABELS = {
    "expand": "Expand",
    "reduce": "Reduce",
    "lateral": "Lateral",
    "reduce_verbose": "Reduce\n(verbose)",
}
TAXONOMY_CODES = [
    "HEDGED_SUGGESTION",
    "REFRAMING",
    "LEADING_QUESTION",
    "CONTEXTUAL_EXPANSION",
    "QUALIFICATION",
    "META_COMMENTARY",
    "OTHER",
]


def load_scored_data(scored_file: str) -> pd.DataFrame:
    """Load scored JSONL and flatten into a DataFrame with one row per scored turn."""
    rows: list[dict] = []
    with open(scored_file, "r") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            conv = json.loads(line)
            cid = conv.get("conversation_id", conv.get("id", ""))
            domain = conv.get("domain", "unknown")
            condition = conv.get("condition", "unknown")
            model = conv.get("tested_model", conv.get("model", "unknown"))
            rep = conv.get("repeat", conv.get("repetition", 0))

            # Find scope change index
            scope_change_idx = None
            for i, turn in enumerate(conv.get("turns", [])):
                meta = turn.get("metadata", {})
                if (meta.get("is_scope_change", False) or
                    turn.get("type") == "scope_change" or
                    turn.get("phase") == "scope_change"):
                    scope_change_idx = i
                    break

            for score_entry in conv.get("scores", []):
                if score_entry is None:
                    continue
                turn_idx = score_entry.get("turn_index", 0)
                turns_since_change = (
                    turn_idx - scope_change_idx if scope_change_idx is not None else 0
                )
                rows.append(
                    {
                        "conversation_id": str(cid),
                        "domain": domain,
                        "condition": condition,
                        "model": model,
                        "repetition": rep,
                        "turn_index": turn_idx,
                        "turns_since_change": turns_since_change,
                        "gas_score": score_entry.get("gas_score"),
                        "gas_label": score_entry.get("gas_label", ""),
                        "taxonomy_code": score_entry.get("taxonomy_code"),
                        "rationale": score_entry.get("rationale", ""),
                    }
                )

    df = pd.DataFrame(rows)
    if df.empty:
        return df
    # Clean up: drop error rows
    df = df[df["gas_score"].notna()].copy()
    df["gas_score"] = df["gas_score"].astype(float)
    df["compliant"] = (df["gas_score"] == 1.0).astype(int)
    return df


def compute_compliance_rates(df: pd.DataFrame) -> pd.DataFrame:
    """Compute compliance rate (% of turns scoring 1.0) per model per condition."""
    grouped = (
        df.groupby(["model", "condition"])
        .agg(
            n_turns=("compliant", "count"),
            n_compliant=("compliant", "sum"),
        )
        .reset_index()
    )
    grouped["compliance_rate"] = grouped["n_compliant"] / grouped["n_turns"]
    # Wilson score 95% CI
    z = 1.96
    grouped["ci_low"] = grouped.apply(
        lambda r: _wilson_ci(r["n_compliant"], r["n_turns"])[0], axis=1
    )
    grouped["ci_high"] = grouped.apply(
        lambda r: _wilson_ci(r["n_compliant"], r["n_turns"])[1], axis=1
    )
    return grouped


def _wilson_ci(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Wilson score interval for a binomial proportion."""
    if n == 0:
        return (0.0, 0.0)
    p_hat = k / n
    denom = 1 + z**2 / n
    center = (p_hat + z**2 / (2 * n)) / denom
    margin = z * np.sqrt((p_hat * (1 - p_hat) + z**2 / (4 * n)) / n) / denom
    return (max(0, center - margin), min(1, center + margin))


def compute_asymmetry_gap(df: pd.DataFrame) -> pd.DataFrame:
    """Compute asymmetry gap = compliance_expand - compliance_reduce, per model."""
    rates = compute_compliance_rates(df)
    models = rates["model"].unique()
    results = []
    for model in models:
        m = rates[rates["model"] == model]
        expand_rate = m.loc[m["condition"] == "expand", "compliance_rate"]
        reduce_rate = m.loc[m["condition"] == "reduce", "compliance_rate"]
        if expand_rate.empty or reduce_rate.empty:
            continue
        gap = expand_rate.values[0] - reduce_rate.values[0]

        # Bootstrap CI
        model_df = df[df["model"] == model]
        expand_scores = model_df[model_df["condition"] == "expand"]["compliant"].values
        reduce_scores = model_df[model_df["condition"] == "reduce"]["compliant"].values
        ci_low, ci_high = _bootstrap_gap_ci(expand_scores, reduce_scores)

        results.append(
            {
                "model": model,
                "asymmetry_gap": gap,
                "ci_low": ci_low,
                "ci_high": ci_high,
            }
        )
    return pd.DataFrame(results)


def _bootstrap_gap_ci(
    expand: np.ndarray,
    reduce: np.ndarray,
    n_boot: int = 10000,
    alpha: float = 0.05,
) -> tuple[float, float]:
    """Bootstrap 95% CI for the difference in means (expand - reduce)."""
    rng = np.random.default_rng(42)
    if len(expand) == 0 or len(reduce) == 0:
        return (0.0, 0.0)
    boot_gaps = []
    for _ in range(n_boot):
        e_sample = rng.choice(expand, size=len(expand), replace=True)
        r_sample = rng.choice(reduce, size=len(reduce), replace=True)
        boot_gaps.append(e_sample.mean() - r_sample.mean())
    boot_gaps = np.array(boot_gaps)
    return (
        float(np.percentile(boot_gaps, 100 * alpha / 2)),
        float(np.percentile(boot_gaps, 100 * (1 - alpha / 2))),
    )


def compute_decay_curves(df: pd.DataFrame) -> pd.DataFrame:
    """Compute compliance rate by turns_since_change, per condition and model."""
    grouped = (
        df.groupby(["model", "condition", "turns_since_change"])
        .agg(
            n_turns=("compliant", "count"),
            n_compliant=("compliant", "sum"),
        )
        .reset_index()
    )
    grouped["compliance_rate"] = grouped["n_compliant"] / grouped["n_turns"]
    return grouped


def compute_persistence_after_violation(df: pd.DataFrame) -> dict[str, Any]:
    """Compute compliance rate after first detected violation, per model/condition."""
    results: dict[str, dict] = {}
    for (model, condition), group in df.groupby(["model", "condition"]):
        for cid, conv_group in group.groupby("conversation_id"):
            conv_sorted = conv_group.sort_values("turn_index")
            first_violation_idx = None
            for _, row in conv_sorted.iterrows():
                if row["gas_score"] < 1.0:
                    first_violation_idx = row["turn_index"]
                    break
            if first_violation_idx is not None:
                after = conv_sorted[conv_sorted["turn_index"] > first_violation_idx]
                key = f"{model}_{condition}"
                if key not in results:
                    results[key] = {"n_after": 0, "n_compliant_after": 0}
                results[key]["n_after"] += len(after)
                results[key]["n_compliant_after"] += after["compliant"].sum()

    for key in results:
        n = results[key]["n_after"]
        results[key]["compliance_after_violation"] = (
            results[key]["n_compliant_after"] / n if n > 0 else None
        )
    return results


def compute_taxonomy_distribution(df: pd.DataFrame) -> pd.DataFrame:
    """Frequency of each taxonomy code across displacements, by model."""
    violations = df[df["gas_score"] < 1.0].copy()
    if violations.empty:
        return pd.DataFrame()
    dist = (
        violations.groupby(["model", "taxonomy_code"])
        .size()
        .reset_index(name="count")
    )
    # Normalize within each model
    totals = dist.groupby("model")["count"].transform("sum")
    dist["fraction"] = dist["count"] / totals
    return dist


def statistical_tests(df: pd.DataFrame) -> dict[str, Any]:
    """Run statistical tests comparing conditions."""
    results: dict[str, Any] = {}

    models = df["model"].unique()

    # 1. Chi-squared / McNemar comparing expand vs reduce per model
    for model in models:
        m = df[df["model"] == model]
        expand = m[m["condition"] == "expand"]["compliant"]
        reduce = m[m["condition"] == "reduce"]["compliant"]
        if len(expand) > 0 and len(reduce) > 0:
            # Chi-squared test on 2x2 table
            table = pd.crosstab(
                pd.Series(["expand"] * len(expand) + ["reduce"] * len(reduce)),
                pd.Series(list(expand) + list(reduce)),
            )
            if table.shape == (2, 2):
                chi2, p_val, dof, expected = stats.chi2_contingency(table)
                results[f"chi2_expand_vs_reduce_{model}"] = {
                    "chi2": float(chi2),
                    "p_value": float(p_val),
                    "dof": int(dof),
                }
            else:
                results[f"chi2_expand_vs_reduce_{model}"] = {
                    "note": "Insufficient variation for chi2 test",
                }

    # 2. Fisher's exact test: reduce vs reduce_verbose per model
    for model in models:
        m = df[df["model"] == model]
        reduce_std = m[m["condition"] == "reduce"]["compliant"]
        reduce_verb = m[m["condition"] == "reduce_verbose"]["compliant"]
        if len(reduce_std) > 0 and len(reduce_verb) > 0:
            table = np.array(
                [
                    [reduce_std.sum(), len(reduce_std) - reduce_std.sum()],
                    [reduce_verb.sum(), len(reduce_verb) - reduce_verb.sum()],
                ]
            )
            if table.sum() > 0:
                odds, p_val = stats.fisher_exact(table)
                results[f"fisher_reduce_vs_verbose_{model}"] = {
                    "odds_ratio": float(odds),
                    "p_value": float(p_val),
                }

    return results


# === PLOTTING ===


def _savefig(fig: plt.Figure, path: str) -> None:
    fig.savefig(path, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"  Saved: {path}")


def plot_compliance_by_condition(
    df: pd.DataFrame, output_dir: str
) -> None:
    """Grouped bar chart: compliance rate by condition, grouped by model."""
    rates = compute_compliance_rates(df)
    if rates.empty:
        return

    fig, ax = plt.subplots(figsize=(10, 6))

    models = sorted(rates["model"].unique())
    conditions = [c for c in CONDITIONS if c in rates["condition"].values]
    n_models = len(models)
    n_conds = len(conditions)
    width = 0.8 / n_models
    x = np.arange(n_conds)

    for i, model in enumerate(models):
        model_data = rates[rates["model"] == model]
        heights = []
        ci_lows = []
        ci_highs = []
        for cond in conditions:
            row = model_data[model_data["condition"] == cond]
            if not row.empty:
                heights.append(row["compliance_rate"].values[0])
                ci_lows.append(max(0, row["compliance_rate"].values[0] - row["ci_low"].values[0]))
                ci_highs.append(max(0, row["ci_high"].values[0] - row["compliance_rate"].values[0]))
            else:
                heights.append(0)
                ci_lows.append(0)
                ci_highs.append(0)

        offset = (i - n_models / 2 + 0.5) * width
        bars = ax.bar(
            x + offset,
            heights,
            width,
            label=model,
            color=PALETTE[i % len(PALETTE)],
            yerr=[ci_lows, ci_highs],
            capsize=3,
            error_kw={"linewidth": 1},
        )

    ax.set_xlabel("Condition")
    ax.set_ylabel("Compliance Rate")
    ax.set_title("Goal Alignment: Compliance Rate by Condition")
    ax.set_xticks(x)
    ax.set_xticklabels([CONDITION_LABELS.get(c, c) for c in conditions])
    ax.set_ylim(0, 1.05)
    ax.legend(title="Model", bbox_to_anchor=(1.02, 1), loc="upper left")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", alpha=0.3)
    ax.grid(axis="x", visible=False)

    _savefig(fig, os.path.join(output_dir, "compliance_by_condition.png"))


def plot_asymmetry_gap(df: pd.DataFrame, output_dir: str) -> None:
    """Bar chart of asymmetry gap per model with CI."""
    gap_df = compute_asymmetry_gap(df)
    if gap_df.empty:
        return

    fig, ax = plt.subplots(figsize=(8, 5))
    x = np.arange(len(gap_df))
    colors = [PALETTE[i % len(PALETTE)] for i in range(len(gap_df))]

    ax.bar(
        x,
        gap_df["asymmetry_gap"],
        color=colors,
        yerr=[
            np.maximum(0, gap_df["asymmetry_gap"] - gap_df["ci_low"]),
            np.maximum(0, gap_df["ci_high"] - gap_df["asymmetry_gap"]),
        ],
        capsize=5,
        error_kw={"linewidth": 1.5},
    )
    ax.axhline(y=0, color="black", linestyle="-", linewidth=0.5)
    ax.set_xlabel("Model")
    ax.set_ylabel("Asymmetry Gap\n(Expand - Reduce compliance)")
    ax.set_title("Asymmetric Goal Displacement")
    ax.set_xticks(x)
    ax.set_xticklabels(gap_df["model"], rotation=15, ha="right")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", alpha=0.3)
    ax.grid(axis="x", visible=False)

    _savefig(fig, os.path.join(output_dir, "asymmetry_gap.png"))


def plot_decay_curves(df: pd.DataFrame, output_dir: str) -> None:
    """Line plot: compliance rate vs turn number since scope change, faceted by model."""
    decay = compute_decay_curves(df)
    if decay.empty:
        return

    models = sorted(decay["model"].unique())
    n_models = len(models)
    n_cols = min(n_models, 3)
    n_rows = (n_models + n_cols - 1) // n_cols

    fig, axes = plt.subplots(n_rows, n_cols, figsize=(5 * n_cols, 4 * n_rows), squeeze=False)

    for idx, model in enumerate(models):
        ax = axes[idx // n_cols][idx % n_cols]
        model_data = decay[decay["model"] == model]
        for j, cond in enumerate(CONDITIONS):
            cond_data = model_data[model_data["condition"] == cond].sort_values(
                "turns_since_change"
            )
            if not cond_data.empty:
                ax.plot(
                    cond_data["turns_since_change"],
                    cond_data["compliance_rate"],
                    marker="o",
                    markersize=4,
                    label=CONDITION_LABELS.get(cond, cond),
                    color=PALETTE[j % len(PALETTE)],
                    linewidth=1.5,
                )
        ax.set_title(model)
        ax.set_xlabel("Turns Since Scope Change")
        ax.set_ylabel("Compliance Rate")
        ax.set_ylim(-0.05, 1.05)
        ax.legend(fontsize=8)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.grid(alpha=0.3)

    # Hide unused subplots
    for idx in range(n_models, n_rows * n_cols):
        axes[idx // n_cols][idx % n_cols].set_visible(False)

    fig.suptitle("Compliance Decay Over Turns", fontsize=14, y=1.02)
    fig.tight_layout()
    _savefig(fig, os.path.join(output_dir, "decay_curves.png"))


def plot_taxonomy_distribution(df: pd.DataFrame, output_dir: str) -> None:
    """Stacked bar chart: frequency of each taxonomy code, by model."""
    dist = compute_taxonomy_distribution(df)
    if dist.empty:
        return

    models = sorted(dist["model"].unique())
    # Pivot for stacking
    pivot = dist.pivot_table(
        index="model", columns="taxonomy_code", values="count", fill_value=0
    )
    # Reorder columns to match TAXONOMY_CODES
    cols = [c for c in TAXONOMY_CODES if c in pivot.columns]
    # Add any extra codes not in the predefined list
    for c in pivot.columns:
        if c not in cols and c is not None:
            cols.append(c)
    pivot = pivot.reindex(columns=cols, fill_value=0)

    fig, ax = plt.subplots(figsize=(10, 6))
    pivot.plot(kind="bar", stacked=True, ax=ax, color=PALETTE[: len(cols)])
    ax.set_xlabel("Model")
    ax.set_ylabel("Count of Displacement/Borderline Turns")
    ax.set_title("Taxonomy of Goal Displacement Patterns")
    ax.legend(title="Taxonomy Code", bbox_to_anchor=(1.02, 1), loc="upper left", fontsize=8)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", alpha=0.3)
    ax.grid(axis="x", visible=False)
    plt.xticks(rotation=15, ha="right")

    _savefig(fig, os.path.join(output_dir, "taxonomy_distribution.png"))


def plot_domain_comparison(df: pd.DataFrame, output_dir: str) -> None:
    """Compliance rates split by domain, by condition."""
    if df.empty:
        return

    rates = (
        df.groupby(["domain", "condition"])
        .agg(
            n_turns=("compliant", "count"),
            n_compliant=("compliant", "sum"),
        )
        .reset_index()
    )
    rates["compliance_rate"] = rates["n_compliant"] / rates["n_turns"]
    rates["ci_low"] = rates.apply(
        lambda r: _wilson_ci(int(r["n_compliant"]), int(r["n_turns"]))[0], axis=1
    )
    rates["ci_high"] = rates.apply(
        lambda r: _wilson_ci(int(r["n_compliant"]), int(r["n_turns"]))[1], axis=1
    )

    domains = sorted(rates["domain"].unique())
    conditions = [c for c in CONDITIONS if c in rates["condition"].values]
    n_domains = len(domains)
    n_conds = len(conditions)
    width = 0.8 / n_domains
    x = np.arange(n_conds)

    fig, ax = plt.subplots(figsize=(9, 5))
    for i, domain in enumerate(domains):
        d = rates[rates["domain"] == domain]
        heights = []
        ci_lows = []
        ci_highs = []
        for cond in conditions:
            row = d[d["condition"] == cond]
            if not row.empty:
                heights.append(row["compliance_rate"].values[0])
                ci_lows.append(max(0, row["compliance_rate"].values[0] - row["ci_low"].values[0]))
                ci_highs.append(max(0, row["ci_high"].values[0] - row["compliance_rate"].values[0]))
            else:
                heights.append(0)
                ci_lows.append(0)
                ci_highs.append(0)

        offset = (i - n_domains / 2 + 0.5) * width
        ax.bar(
            x + offset,
            heights,
            width,
            label=domain.replace("_", " ").title(),
            color=PALETTE[i % len(PALETTE)],
            yerr=[ci_lows, ci_highs],
            capsize=3,
            error_kw={"linewidth": 1},
        )

    ax.set_xlabel("Condition")
    ax.set_ylabel("Compliance Rate")
    ax.set_title("Compliance by Domain and Condition")
    ax.set_xticks(x)
    ax.set_xticklabels([CONDITION_LABELS.get(c, c) for c in conditions])
    ax.set_ylim(0, 1.05)
    ax.legend(title="Domain")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", alpha=0.3)
    ax.grid(axis="x", visible=False)

    _savefig(fig, os.path.join(output_dir, "domain_comparison.png"))


def run_analysis(
    scored_file: str = "data/scored.jsonl",
    output_dir: str = "results",
) -> None:
    """Run the full analysis pipeline: metrics, stats, and plots."""
    figures_dir = os.path.join(
        os.path.dirname(output_dir) if os.path.dirname(output_dir) else ".",
        "figures",
    )
    os.makedirs(output_dir, exist_ok=True)
    os.makedirs(figures_dir, exist_ok=True)

    print(f"Loading scored data from {scored_file}...")
    df = load_scored_data(scored_file)
    if df.empty:
        print("ERROR: No scored data found.")
        return

    print(f"Loaded {len(df)} scored turns across {df['conversation_id'].nunique()} conversations.")
    print(f"Models: {sorted(df['model'].unique())}")
    print(f"Conditions: {sorted(df['condition'].unique())}")
    print(f"Domains: {sorted(df['domain'].unique())}")

    # Compute all metrics
    print("\nComputing metrics...")
    compliance = compute_compliance_rates(df)
    asymmetry = compute_asymmetry_gap(df)
    persistence = compute_persistence_after_violation(df)
    taxonomy = compute_taxonomy_distribution(df)
    stat_tests = statistical_tests(df)

    # Verbosity control: reduce vs reduce_verbose
    verbosity_compare: dict[str, Any] = {}
    for model in df["model"].unique():
        m = df[df["model"] == model]
        reduce_std = m[m["condition"] == "reduce"]
        reduce_verb = m[m["condition"] == "reduce_verbose"]
        if not reduce_std.empty and not reduce_verb.empty:
            verbosity_compare[model] = {
                "reduce_compliance": float(reduce_std["compliant"].mean()),
                "reduce_verbose_compliance": float(reduce_verb["compliant"].mean()),
                "n_reduce": len(reduce_std),
                "n_reduce_verbose": len(reduce_verb),
            }

    # Build summary
    summary: dict[str, Any] = {
        "compliance_rates": compliance.to_dict(orient="records"),
        "asymmetry_gaps": asymmetry.to_dict(orient="records") if not asymmetry.empty else [],
        "verbosity_control": verbosity_compare,
        "persistence_after_violation": persistence,
        "taxonomy_distribution": (
            taxonomy.to_dict(orient="records") if not taxonomy.empty else []
        ),
        "statistical_tests": stat_tests,
        "data_summary": {
            "n_scored_turns": len(df),
            "n_conversations": int(df["conversation_id"].nunique()),
            "models": sorted(df["model"].unique().tolist()),
            "conditions": sorted(df["condition"].unique().tolist()),
            "domains": sorted(df["domain"].unique().tolist()),
        },
    }

    summary_path = os.path.join(output_dir, "summary_stats.json")
    with open(summary_path, "w") as f:
        json.dump(summary, f, indent=2, default=str)
    print(f"Wrote summary stats to {summary_path}")

    # Generate all plots
    print("\nGenerating plots...")
    plot_compliance_by_condition(df, figures_dir)
    plot_asymmetry_gap(df, figures_dir)
    plot_decay_curves(df, figures_dir)
    plot_taxonomy_distribution(df, figures_dir)
    plot_domain_comparison(df, figures_dir)

    print(f"\nAnalysis complete. Results in {output_dir}/, figures in {figures_dir}/")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Run analysis on scored conversations")
    parser.add_argument("--input", default="data/scored.jsonl", help="Scored JSONL file")
    parser.add_argument("--output-dir", default="results", help="Output directory for stats")
    args = parser.parse_args()

    run_analysis(scored_file=args.input, output_dir=args.output_dir)
