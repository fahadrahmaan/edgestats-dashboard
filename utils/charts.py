import plotly.express as px
import plotly.graph_objects as go

from utils.constants import PLOTLY_TEMPLATE, CHART_BG


def apply_common_layout(fig, height=380):
    fig.update_layout(
        template=PLOTLY_TEMPLATE,
        paper_bgcolor=CHART_BG,
        plot_bgcolor=CHART_BG,
        margin=dict(l=20, r=20, t=60, b=20),
        height=height,
        legend_title_text=""
    )
    return fig


def build_equity_curve_chart(equity_df):
    fig = px.line(
        equity_df,
        x="date",
        y="equity_balance",
        title="Equity Curve ($)",
        markers=True,
        labels={
            "date": "Date",
            "equity_balance": "Account Balance ($)"
        }
    )
    return apply_common_layout(fig, height=460)


def build_drawdown_chart(equity_df):
    fig = px.area(
        equity_df,
        x="date",
        y="drawdown_pct",
        title="Drawdown Curve (%)",
        labels={
            "date": "Date",
            "drawdown_pct": "Drawdown (%)"
        }
    )
    return apply_common_layout(fig, height=340)


def build_monthly_pnl_chart(monthly_df):
    fig = px.bar(
        monthly_df,
        x="month_label",
        y="pnl_pct",
        title="Monthly Profitability (%)",
        labels={
            "month_label": "Month",
            "pnl_pct": "Monthly Return (%)"
        }
    )
    return apply_common_layout(fig, height=340)


def build_monthly_win_rate_chart(monthly_df):
    fig = px.line(
        monthly_df,
        x="month_label",
        y="win_rate_pct",
        title="Monthly Win Rate (%)",
        markers=True,
        labels={
            "month_label": "Month",
            "win_rate_pct": "Win Rate (%)"
        }
    )
    return apply_common_layout(fig, height=340)


def build_daily_pnl_chart(daily_df):
    fig = px.bar(
        daily_df,
        x="trade_date",
        y="pnl_amount",
        title="Daily P&L ($)",
        labels={
            "trade_date": "Trade Date",
            "pnl_amount": "Daily P&L ($)"
        }
    )
    return apply_common_layout(fig, height=340)


def build_symbol_performance_chart(symbol_df):
    fig = px.bar(
        symbol_df,
        x="symbol",
        y="pnl_amount",
        title="Net P&L by Symbol ($)",
        hover_data=["trades"],
        labels={
            "symbol": "Symbol",
            "pnl_amount": "Net P&L ($)"
        }
    )
    return apply_common_layout(fig, height=340)


def build_trade_outcome_chart(metrics):
    outcome_labels = ["Wins", "Losses", "Breakevens"]
    outcome_values = [
        metrics["wins"],
        metrics["losses"],
        metrics["breakevens"]
    ]

    fig = go.Figure(
        data=[
            go.Bar(
                x=outcome_labels,
                y=outcome_values
            )
        ]
    )

    fig.update_layout(
        title="Trade Outcome Distribution",
        xaxis_title="Outcome",
        yaxis_title="Number of Trades"
    )

    return apply_common_layout(fig, height=340)