"""Reproducible sales funnel analysis.

Run from this directory with: python analyze_funnel.py
Generated files are written to the outputs directory.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent
OUTPUTS = ROOT / "outputs"


def load_data():
    users = pd.read_csv(ROOT / "user_table.csv", parse_dates=["date"])
    stage_files = {
        "visited_home": "home_page_table.csv",
        "visited_search": "search_page_table.csv",
        "visited_payment": "payment_page_table.csv",
        "completed_purchase": "payment_confirmation_table.csv",
    }
    stage_frames = {
        flag: pd.read_csv(ROOT / filename)
        for flag, filename in stage_files.items()
    }
    stages = {flag: set(frame["user_id"]) for flag, frame in stage_frames.items()}
    stage_ids_unique = {flag: frame["user_id"].is_unique for flag, frame in stage_frames.items()}
    return users, stages, stage_ids_unique


def build_user_funnel(users, stages):
    funnel = users.copy()
    for flag, user_ids in stages.items():
        funnel[flag] = funnel["user_id"].isin(user_ids)
    funnel["month"] = funnel["date"].dt.to_period("M").astype(str)
    funnel["quarter"] = "Q" + funnel["date"].dt.quarter.astype(str)
    return funnel


def validate_data(users, stages, stage_ids_unique, funnel):
    checks = {
        "user_ids_unique": users["user_id"].is_unique,
        "home_count_matches_users": len(stages["visited_home"]) == len(users),
        "stage_ids_unique": all(stage_ids_unique.values()),
        "dates_valid": funnel["date"].notna().all(),
    }
    if not all(checks.values()):
        raise ValueError(f"Data validation failed: {checks}")
    return checks


def funnel_summary(funnel):
    stages = [
        ("Home", "visited_home"),
        ("Search", "visited_search"),
        ("Payment", "visited_payment"),
        ("Confirmation", "completed_purchase"),
    ]
    rows = []
    previous_users = None
    home_users = int(funnel["visited_home"].sum())
    for name, flag in stages:
        users = int(funnel[flag].sum())
        rows.append({
            "stage": name,
            "users": users,
            "conversion_from_previous_pct": 100 * users / previous_users if previous_users else 100.0,
            "drop_off_from_previous_pct": 100 * (1 - users / previous_users) if previous_users else 0.0,
            "conversion_from_home_pct": 100 * users / home_users,
        })
        previous_users = users
    return pd.DataFrame(rows)


def grouped_conversion(funnel, group):
    result = funnel.groupby(group)[
        ["visited_home", "visited_search", "visited_payment", "completed_purchase"]
    ].mean() * 100
    return result.rename(columns={
        "visited_home": "home_pct",
        "visited_search": "search_pct",
        "visited_payment": "payment_pct",
        "completed_purchase": "confirmation_pct",
    }).reset_index()


def save_charts(funnel, summary):
    OUTPUTS.mkdir(exist_ok=True)
    colors = ["#1f4e79", "#2f75b5", "#ed7d31", "#c00000"]

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar(summary["stage"], summary["users"], color=colors)
    for i, value in enumerate(summary["users"]):
        ax.text(i, value + summary["users"].max() * 0.02, f"{value:,}", ha="center")
    ax.set_title("Sales Funnel: User Volume by Stage")
    ax.set_ylabel("Unique users")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUTPUTS / "funnel_overview.png", dpi=160)
    plt.close(fig)

    device = grouped_conversion(funnel, "device")
    fig, ax = plt.subplots(figsize=(9, 5))
    x = range(len(device))
    width = 0.22
    for offset, column, label, color in [
        (-width, "search_pct", "Search", "#2f75b5"),
        (0, "payment_pct", "Payment", "#ed7d31"),
        (width, "confirmation_pct", "Confirmation", "#70ad47"),
    ]:
        ax.bar([i + offset for i in x], device[column], width, label=label, color=color)
    ax.set_xticks(list(x), device["device"])
    ax.set_ylim(0, max(60, device[["search_pct", "payment_pct", "confirmation_pct"]].max().max() + 8))
    ax.set_title("Funnel Reach by Device")
    ax.set_ylabel("Percent of users")
    ax.legend(frameon=False, ncols=3)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUTPUTS / "device_conversion.png", dpi=160)
    plt.close(fig)

    monthly = grouped_conversion(funnel, "month")
    fig, ax = plt.subplots(figsize=(9, 5))
    for column, label, color in [
        ("search_pct", "Search", "#2f75b5"),
        ("payment_pct", "Payment", "#ed7d31"),
        ("confirmation_pct", "Confirmation", "#70ad47"),
    ]:
        ax.plot(monthly["month"], monthly[column], marker="o", label=label, color=color)
    ax.set_title("Funnel Reach Over Time")
    ax.set_ylabel("Percent of users")
    ax.legend(frameon=False, ncols=3)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUTPUTS / "monthly_conversion.png", dpi=160)
    plt.close(fig)


def main():
    users, stages, stage_ids_unique = load_data()
    funnel = build_user_funnel(users, stages)
    checks = validate_data(users, stages, stage_ids_unique, funnel)
    summary = funnel_summary(funnel)

    OUTPUTS.mkdir(exist_ok=True)
    funnel.to_csv(OUTPUTS / "user_funnel.csv", index=False)
    summary.to_csv(OUTPUTS / "funnel_summary.csv", index=False)
    grouped_conversion(funnel, "device").to_csv(OUTPUTS / "device_summary.csv", index=False)
    grouped_conversion(funnel, "sex").to_csv(OUTPUTS / "sex_summary.csv", index=False)
    grouped_conversion(funnel, "month").to_csv(OUTPUTS / "monthly_summary.csv", index=False)
    save_charts(funnel, summary)

    print("Validation:", checks)
    print(summary.to_string(index=False))
    print("\nDevice conversion (% of all users in segment):")
    print(grouped_conversion(funnel, "device").to_string(index=False))
    print("\nOutputs written to", OUTPUTS)


if __name__ == "__main__":
    main()
