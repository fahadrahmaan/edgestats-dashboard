import streamlit as st

from utils.constants import (
    APP_TITLE,
    APP_ICON,
    BUILT_IN_DATASETS,
    DEFAULT_DATASET_LABEL,
    DEFAULT_STARTING_BALANCE,
)
from utils.data_loader import load_csv_data, validate_required_columns, clean_trade_data, apply_filters
from utils.metrics import (
    calculate_metrics,
    get_symbol_performance,
    get_monthly_performance,
    get_daily_performance,
    get_month_extremes,
)
from utils.charts import (
    build_equity_curve_chart,
    build_drawdown_chart,
    build_monthly_pnl_chart,
    build_monthly_win_rate_chart,
    build_daily_pnl_chart,
    build_symbol_performance_chart,
    build_trade_outcome_chart,
)
from utils.ui import (
    load_css,
    render_hero,
    render_section_title,
    render_plain_balance,
    render_insight_box,
    render_trade_log,
)


def configure_page():
    st.set_page_config(
        page_title=APP_TITLE,
        page_icon=APP_ICON,
        layout="wide"
    )


def render_sidebar(df, selected_dataset_label):
    st.sidebar.title("Controls")
    st.sidebar.markdown("Choose a built-in backtest dataset or upload your own CSV.")

    # Download currently selected built-in dataset
    if selected_dataset_label in BUILT_IN_DATASETS:
        dataset_file = BUILT_IN_DATASETS[selected_dataset_label]
        try:
            with open(dataset_file, "rb") as f:
                st.sidebar.download_button(
                    label="Download Selected Dataset",
                    data=f,
                    file_name=dataset_file,
                    mime="text/csv"
                )
        except FileNotFoundError:
            st.sidebar.warning(f"Dataset file not found: {dataset_file}")

    st.sidebar.markdown("---")
    st.sidebar.subheader("Account Settings")

    starting_balance = st.sidebar.number_input(
        "Starting Balance ($)",
        min_value=100.0,
        value=DEFAULT_STARTING_BALANCE,
        step=100.0,
        help="Used to calculate account-based metrics like Net P&L %, Max Drawdown %, and Ending Balance."
    )

    st.sidebar.markdown("---")
    st.sidebar.subheader("Filters")

    symbols = ["All"] + sorted(df["symbol"].unique().tolist())
    selected_symbol = st.sidebar.selectbox("Symbol", symbols)

    min_date = df["trade_date"].min()
    max_date = df["trade_date"].max()

    date_range = st.sidebar.date_input(
        "Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )

    return starting_balance, selected_symbol, date_range


def render_top_header(metrics, starting_balance):
    ending_balance = starting_balance + metrics["net_pnl_usd"]

    left_col, right_col = st.columns([5, 1.3])

    with left_col:
        render_hero(
            f"📈 {APP_TITLE}",
            f"A clean trading performance dashboard for reviewing edge, consistency, and results."
        )

    with right_col:
        render_plain_balance(
            "Ending Balance",
            ending_balance,
            metrics["net_pnl_usd"]
        )


def render_primary_metrics(metrics):
    render_section_title("Core Performance")

    row = st.columns(3)

    with row[0]:
        st.metric(
            "Total Trades",
            f"{metrics['total_trades']}",
            help="Total number of trades in the filtered dataset."
        )

    with row[1]:
        st.metric(
            "Win Rate",
            f"{metrics['win_rate']:.2f}%",
            help="Percentage of trades that closed positive (R > 0)."
        )

    with row[2]:
        st.metric(
            "Net P&L",
            f"{metrics['net_pnl_pct']:.2f}%",
            delta=f"${metrics['net_pnl_usd']:,.2f}",
            help="Net performance relative to starting balance. Delta shows total net P&L in dollars."
        )


def render_edge_metrics(metrics):
    render_section_title("Edge Quality")

    row = st.columns(4)

    with row[0]:
        st.metric(
            "Profit Factor",
            f"{metrics['profit_factor']:.2f}",
            help="Gross profit in R divided by gross loss in R. Above 1.0 means profitable overall."
        )

    with row[1]:
        st.metric(
            "Average Win",
            f"{metrics['avg_win_r']:.2f}R",
            help="Average size of all winning trades in R."
        )

    with row[2]:
        st.metric(
            "Average Loss",
            f"{metrics['avg_loss_r']:.2f}R",
            help="Average size of all losing trades in R."
        )

    with row[3]:
        st.metric(
            "Expectancy / Trade",
            f"{metrics['expectancy_r']:.2f}R",
            help="Average R gained or lost per trade. One of the most important edge metrics."
        )


def render_consistency_metrics(metrics, month_extremes):
    render_section_title("Consistency")

    row1 = st.columns(4)
    with row1[0]:
        st.metric("Days Traded", f"{metrics['days_traded']}")
    with row1[1]:
        st.metric("Profitable Days", f"{metrics['profitable_days']} / {metrics['days_traded']}")
    with row1[2]:
        st.metric("Losing Days", f"{metrics['losing_days']} / {metrics['days_traded']}")
    with row1[3]:
        st.metric("Avg Trades / Day", f"{metrics['avg_trades_per_day']:.2f}")

    row2 = st.columns(4)
    with row2[0]:
        st.metric("Longest Win Streak", f"{metrics['longest_win_streak']}")
    with row2[1]:
        st.metric("Longest Loss Streak", f"{metrics['longest_loss_streak']}")
    with row2[2]:
        st.metric("Avg Monthly Win Rate", f"{month_extremes['avg_monthly_win_rate']:.2f}%")
    with row2[3]:
        st.metric("Breakeven Trades", f"{metrics['breakevens']}")


def render_risk_metrics(metrics, month_extremes):
    render_section_title("Risk & Range")

    row1 = st.columns(4)
    with row1[0]:
        st.metric(
            "Max Drawdown",
            f"{metrics['max_drawdown_pct']:.2f}%",
            delta=f"${metrics['max_drawdown_usd']:,.2f}"
        )
    with row1[1]:
        st.metric("Best Day", f"${metrics['best_day_usd']:,.2f}")
    with row1[2]:
        st.metric("Worst Day", f"${metrics['worst_day_usd']:,.2f}")
    with row1[3]:
        st.metric("Biggest Win", f"{metrics['biggest_win_r']:.2f}R")

    row2 = st.columns(2)
    with row2[0]:
        st.metric(
            "Best Month",
            f"{month_extremes['best_month_label']} • {month_extremes['best_month_pct']:.2f}%",
            delta=f"${month_extremes['best_month_usd']:,.2f}"
        )
    with row2[1]:
        st.metric(
            "Worst Month",
            f"{month_extremes['worst_month_label']} • {month_extremes['worst_month_pct']:.2f}%",
            delta=f"${month_extremes['worst_month_usd']:,.2f}"
        )


def render_quick_insights(symbol_df):
    render_section_title("Quick Insights")

    if symbol_df.empty:
        best_symbol = "N/A"
        best_symbol_pnl = 0.0
        best_symbol_trades = 0
        worst_symbol = "N/A"
        worst_symbol_pnl = 0.0
        worst_symbol_trades = 0
    else:
        best_row = symbol_df.iloc[0]
        worst_row = symbol_df.iloc[-1]

        best_symbol = best_row["symbol"]
        best_symbol_pnl = best_row["pnl_amount"]
        best_symbol_trades = best_row["trades"]

        worst_symbol = worst_row["symbol"]
        worst_symbol_pnl = worst_row["pnl_amount"]
        worst_symbol_trades = worst_row["trades"]

    col1, col2 = st.columns(2)

    with col1:
        render_insight_box(
            "Top Net Symbol",
            f"{best_symbol} • ${best_symbol_pnl:,.2f} • {best_symbol_trades} trades",
            color="#22c55e"
        )

    with col2:
        render_insight_box(
            "Lowest Net Symbol",
            f"{worst_symbol} • ${worst_symbol_pnl:,.2f} • {worst_symbol_trades} trades",
            color="#ef4444"
        )


def render_charts_section(metrics, monthly_df, daily_df, symbol_df):
    render_section_title("Performance Charts")

    equity_fig = build_equity_curve_chart(metrics["equity_df"])
    drawdown_fig = build_drawdown_chart(metrics["equity_df"])
    monthly_fig = build_monthly_pnl_chart(monthly_df)
    monthly_wr_fig = build_monthly_win_rate_chart(monthly_df)
    daily_fig = build_daily_pnl_chart(daily_df)
    symbol_fig = build_symbol_performance_chart(symbol_df)
    outcome_fig = build_trade_outcome_chart(metrics)

    st.plotly_chart(equity_fig, use_container_width=True)

    row1 = st.columns(2)
    with row1[0]:
        st.plotly_chart(drawdown_fig, use_container_width=True)
    with row1[1]:
        st.plotly_chart(monthly_fig, use_container_width=True)

    row2 = st.columns(3)
    with row2[0]:
        st.plotly_chart(monthly_wr_fig, use_container_width=True)
    with row2[1]:
        st.plotly_chart(daily_fig, use_container_width=True)
    with row2[2]:
        st.plotly_chart(symbol_fig, use_container_width=True)

    st.plotly_chart(outcome_fig, use_container_width=True)


def main():
    configure_page()
    load_css()

    st.sidebar.subheader("Dataset Source")

    selected_dataset_label = st.sidebar.selectbox(
        "Choose Built-in Dataset",
        options=list(BUILT_IN_DATASETS.keys()),
        index=list(BUILT_IN_DATASETS.keys()).index(DEFAULT_DATASET_LABEL),
        help="Choose one of your built-in backtest datasets."
    )

    uploaded_file = st.sidebar.file_uploader(
        "Or Upload Custom CSV",
        type=["csv"],
        help="If you upload a CSV, it will override the built-in dataset selection."
    )

    try:
        raw_df, _ = load_csv_data(
            uploaded_file=uploaded_file,
            dataset_label=selected_dataset_label
        )

        validate_required_columns(raw_df)
        cleaned_df = clean_trade_data(raw_df)

        starting_balance, selected_symbol, date_range = render_sidebar(cleaned_df, selected_dataset_label)
        filtered_df = apply_filters(cleaned_df, selected_symbol, date_range)

        if filtered_df.empty:
            st.warning("No trades found for the selected filters.")
            st.stop()

        metrics = calculate_metrics(filtered_df, starting_balance)
        symbol_df = get_symbol_performance(filtered_df)
        monthly_df = get_monthly_performance(filtered_df, starting_balance)
        month_extremes = get_month_extremes(monthly_df)
        daily_df = get_daily_performance(filtered_df)

        render_top_header(metrics, starting_balance)
        st.markdown("<div style='margin-top:-0.55rem;'></div>", unsafe_allow_html=True)

        render_primary_metrics(metrics)
        st.markdown("")
        render_edge_metrics(metrics)
        st.markdown("")
        render_consistency_metrics(metrics, month_extremes)
        st.markdown("")
        render_risk_metrics(metrics, month_extremes)
        st.markdown("")
        render_quick_insights(symbol_df)
        st.markdown("")
        render_charts_section(metrics, monthly_df, daily_df, symbol_df)
        st.markdown("")
        render_section_title("Trade Log")
        render_trade_log(filtered_df)

        st.markdown("---")
        st.caption("Built with Streamlit, Pandas, and Plotly • EdgeStats V3.8")

    except ValueError as e:
        st.error(str(e))
    except Exception as e:
        st.error(f"Unexpected error: {e}")


if __name__ == "__main__":
    main()