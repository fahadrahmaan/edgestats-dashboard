import pandas as pd


def safe_mean(series):
    return float(series.mean()) if not series.empty else 0.0


def calculate_streaks(result_series):
    """
    Calculate longest consecutive winning and losing streaks.
    Breakevens reset streaks.
    """
    longest_win_streak = 0
    longest_loss_streak = 0
    current_win_streak = 0
    current_loss_streak = 0

    for result in result_series:
        if result == "Win":
            current_win_streak += 1
            current_loss_streak = 0
        elif result == "Loss":
            current_loss_streak += 1
            current_win_streak = 0
        else:
            current_win_streak = 0
            current_loss_streak = 0

        longest_win_streak = max(longest_win_streak, current_win_streak)
        longest_loss_streak = max(longest_loss_streak, current_loss_streak)

    return longest_win_streak, longest_loss_streak


def calculate_metrics(df, starting_balance):
    """
    Calculate V3.1 trading metrics using:
    - r_multiple for edge/system metrics
    - pnl_amount for USD / account metrics
    """
    if df.empty:
        raise ValueError("Cannot calculate metrics on an empty dataset.")

    if starting_balance <= 0:
        raise ValueError("Starting balance must be greater than 0.")

    r_series = df["r_multiple"]
    usd_series = df["pnl_amount"]

    wins_df = df[df["r_multiple"] > 0]
    losses_df = df[df["r_multiple"] < 0]
    breakeven_df = df[df["r_multiple"] == 0]

    total_trades = len(df)
    wins = len(wins_df)
    losses = len(losses_df)
    breakevens = len(breakeven_df)

    win_rate = (wins / total_trades * 100) if total_trades > 0 else 0.0
    loss_rate = (losses / total_trades * 100) if total_trades > 0 else 0.0
    breakeven_rate = (breakevens / total_trades * 100) if total_trades > 0 else 0.0

    # R-based metrics
    gross_profit_r = float(wins_df["r_multiple"].sum())
    gross_loss_r = abs(float(losses_df["r_multiple"].sum()))
    avg_win_r = safe_mean(wins_df["r_multiple"])
    avg_loss_r = safe_mean(losses_df["r_multiple"])
    expectancy_r = float(r_series.sum() / total_trades) if total_trades > 0 else 0.0
    biggest_win_r = float(r_series.max())
    biggest_loss_r = float(r_series.min())

    profit_factor = (gross_profit_r / gross_loss_r) if gross_loss_r > 0 else 0.0

    # USD / % metrics
    net_pnl_usd = float(usd_series.sum())
    net_pnl_pct = (net_pnl_usd / starting_balance) * 100

    equity_df = df.copy()
    equity_df["cumulative_pnl_usd"] = equity_df["pnl_amount"].cumsum()
    equity_df["equity_balance"] = starting_balance + equity_df["cumulative_pnl_usd"]
    equity_df["equity_peak_balance"] = equity_df["equity_balance"].cummax()
    equity_df["drawdown_usd"] = equity_df["equity_balance"] - equity_df["equity_peak_balance"]
    equity_df["drawdown_pct"] = (
        (equity_df["drawdown_usd"] / equity_df["equity_peak_balance"]) * 100
    ).fillna(0)

    max_drawdown_usd = float(equity_df["drawdown_usd"].min()) if not equity_df.empty else 0.0
    max_drawdown_pct = float(equity_df["drawdown_pct"].min()) if not equity_df.empty else 0.0

    # Daily performance
    daily_df = (
        df.groupby("trade_date", as_index=False)
        .agg(
            pnl_amount=("pnl_amount", "sum"),
            trades=("pnl_amount", "count")
        )
        .sort_values("trade_date")
        .reset_index(drop=True)
    )

    if daily_df.empty:
        best_day_usd = 0.0
        worst_day_usd = 0.0
        profitable_days = 0
        losing_days = 0
        breakeven_days = 0
        avg_trades_per_day = 0.0
    else:
        best_day_usd = float(daily_df["pnl_amount"].max())
        worst_day_usd = float(daily_df["pnl_amount"].min())
        profitable_days = int((daily_df["pnl_amount"] > 0).sum())
        losing_days = int((daily_df["pnl_amount"] < 0).sum())
        breakeven_days = int((daily_df["pnl_amount"] == 0).sum())
        avg_trades_per_day = float(daily_df["trades"].mean())

    days_traded = int(df["trade_date"].nunique())

    # Streaks
    longest_win_streak, longest_loss_streak = calculate_streaks(df["result"])

    return {
        # Counts
        "total_trades": total_trades,
        "wins": wins,
        "losses": losses,
        "breakevens": breakevens,
        "days_traded": days_traded,
        "profitable_days": profitable_days,
        "losing_days": losing_days,
        "breakeven_days": breakeven_days,
        "avg_trades_per_day": avg_trades_per_day,

        # Rates
        "win_rate": win_rate,
        "loss_rate": loss_rate,
        "breakeven_rate": breakeven_rate,

        # R-based metrics
        "gross_profit_r": gross_profit_r,
        "gross_loss_r": gross_loss_r,
        "avg_win_r": avg_win_r,
        "avg_loss_r": avg_loss_r,
        "expectancy_r": expectancy_r,
        "profit_factor": profit_factor,
        "biggest_win_r": biggest_win_r,
        "biggest_loss_r": biggest_loss_r,

        # USD / % metrics
        "net_pnl_usd": net_pnl_usd,
        "net_pnl_pct": net_pnl_pct,
        "max_drawdown_usd": max_drawdown_usd,
        "max_drawdown_pct": max_drawdown_pct,
        "best_day_usd": best_day_usd,
        "worst_day_usd": worst_day_usd,

        # Streaks
        "longest_win_streak": longest_win_streak,
        "longest_loss_streak": longest_loss_streak,

        # Dataframes for charts
        "equity_df": equity_df,
        "daily_df": daily_df,
    }


def get_symbol_performance(df):
    """
    Returns symbol-level performance summary in USD.
    """
    if df.empty:
        return pd.DataFrame(columns=["symbol", "pnl_amount", "trades"])

    symbol_df = (
        df.groupby("symbol", as_index=False)
        .agg(
            pnl_amount=("pnl_amount", "sum"),
            trades=("pnl_amount", "count")
        )
        .sort_values(["pnl_amount", "trades"], ascending=[False, False])
        .reset_index(drop=True)
    )

    return symbol_df


def get_monthly_performance(df, starting_balance):
    """
    Returns monthly performance in USD, percentage, and monthly win rate.
    """
    if df.empty:
        return pd.DataFrame(columns=["month_label", "pnl_amount", "pnl_pct", "win_rate_pct"])

    monthly_df = (
        df.assign(month_period=df["date"].dt.to_period("M"))
        .groupby("month_period", as_index=False)
        .agg(
            pnl_amount=("pnl_amount", "sum"),
            total_trades=("r_multiple", "count"),
            wins=("r_multiple", lambda x: (x > 0).sum())
        )
    )

    monthly_df["month_label"] = monthly_df["month_period"].dt.strftime("%b %Y")
    monthly_df["pnl_pct"] = (monthly_df["pnl_amount"] / starting_balance) * 100
    monthly_df["win_rate_pct"] = (
        (monthly_df["wins"] / monthly_df["total_trades"]) * 100
    ).fillna(0)

    return monthly_df[["month_label", "pnl_amount", "pnl_pct", "win_rate_pct"]]


def get_daily_performance(df):
    """
    Returns daily performance in USD.
    """
    if df.empty:
        return pd.DataFrame(columns=["trade_date", "pnl_amount"])

    daily_df = (
        df.groupby("trade_date", as_index=False)
        .agg(pnl_amount=("pnl_amount", "sum"))
        .sort_values("trade_date")
        .reset_index(drop=True)
    )

    return daily_df


def get_month_extremes(monthly_df):
    """
    Returns best and worst month based on monthly USD P&L.
    """
    if monthly_df.empty:
        return {
            "best_month_label": "N/A",
            "best_month_usd": 0.0,
            "best_month_pct": 0.0,
            "worst_month_label": "N/A",
            "worst_month_usd": 0.0,
            "worst_month_pct": 0.0,
            "avg_monthly_win_rate": 0.0,
        }

    best_row = monthly_df.loc[monthly_df["pnl_amount"].idxmax()]
    worst_row = monthly_df.loc[monthly_df["pnl_amount"].idxmin()]

    return {
        "best_month_label": best_row["month_label"],
        "best_month_usd": float(best_row["pnl_amount"]),
        "best_month_pct": float(best_row["pnl_pct"]),
        "worst_month_label": worst_row["month_label"],
        "worst_month_usd": float(worst_row["pnl_amount"]),
        "worst_month_pct": float(worst_row["pnl_pct"]),
        "avg_monthly_win_rate": float(monthly_df["win_rate_pct"].mean()),
    }