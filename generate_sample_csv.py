import random
from datetime import datetime, timedelta
import csv

OUTPUT_FILE = "sample_trades.csv"
TARGET_TRADES = 500
START_DATE = datetime(2025, 1, 1)
END_DATE = datetime(2025, 12, 31)

# =========================
# MAIN ADAPTIVE SETTINGS
# =========================
ACCOUNT_BALANCE = 100000        # Change this only
RISK_PERCENT = 1.0             # 1% risk per trade
RISK_VARIATION = 0.15          # ±15% random variation around base risk

SYMBOLS = [
    "XAUUSD",
    "BTCUSDT",
    "EURUSD",
    "USDJPY",
    "USDCAD",
    "NAS100",
    "US30",
    "GBPUSD"
]

# Symbol-based multipliers relative to base risk
# Keeps some markets slightly larger/smaller in dollar movement
SYMBOL_RISK_MULTIPLIER = {
    "XAUUSD": 1.00,
    "BTCUSDT": 1.25,
    "EURUSD": 0.90,
    "USDJPY": 0.90,
    "USDCAD": 0.85,
    "NAS100": 1.20,
    "US30": 1.10,
    "GBPUSD": 0.95,
}

# Weighted realistic R outcomes
R_OUTCOMES = [
    -1.00, -1.00, -1.00, -1.00, -1.00,
    -0.75, -0.60,
    0.00, 0.00,
    0.80, 1.00, 1.20, 1.50, 1.80,
    2.00, 2.30, 2.70, 3.00,
    3.50, 4.20
]

R_WEIGHTS = [
    16, 16, 16, 16, 16,
    8, 6,
    4, 4,
    8, 10, 10, 9, 8,
    7, 6, 5, 4,
    3, 2
]


def daterange(start_date, end_date):
    current = start_date
    while current <= end_date:
        yield current
        current += timedelta(days=1)


def choose_trades_for_day():
    """
    0 to 3 trades per day, weighted:
    - many no-trade days
    - most active days have 1 or 2 trades
    - 3 trades occasionally
    """
    return random.choices(
        population=[0, 1, 2, 3],
        weights=[38, 34, 20, 8],
        k=1
    )[0]


def choose_symbol():
    return random.choice(SYMBOLS)


def choose_r_multiple():
    return random.choices(R_OUTCOMES, weights=R_WEIGHTS, k=1)[0]


def round_money(value):
    return round(value, 2)


def calculate_base_risk():
    return ACCOUNT_BALANCE * (RISK_PERCENT / 100.0)


def calculate_trade_risk(symbol):
    """
    Adaptive risk based on:
    - account balance
    - risk %
    - symbol multiplier
    - slight random variation for realism
    """
    base_risk = calculate_base_risk()
    symbol_multiplier = SYMBOL_RISK_MULTIPLIER[symbol]

    varied_multiplier = random.uniform(
        1 - RISK_VARIATION,
        1 + RISK_VARIATION
    )

    trade_risk = base_risk * symbol_multiplier * varied_multiplier
    return round_money(trade_risk)


def generate_trade(date_obj):
    symbol = choose_symbol()
    r_multiple = choose_r_multiple()

    risk_amount = calculate_trade_risk(symbol)

    # Base pnl from R
    pnl_amount = r_multiple * risk_amount

    # Small realism noise (slippage/partial fills)
    if r_multiple > 0:
        pnl_amount += random.uniform(-0.08, 0.12) * risk_amount
    elif r_multiple < 0:
        pnl_amount += random.uniform(-0.10, 0.05) * risk_amount
    else:
        pnl_amount += random.uniform(-0.02, 0.02) * risk_amount

    pnl_amount = round_money(pnl_amount)

    # Keep 0R closer to true breakeven
    if r_multiple == 0:
        pnl_amount = 0.0

    return {
        "date": date_obj.strftime("%Y-%m-%d"),
        "symbol": symbol,
        "r_multiple": round(r_multiple, 2),
        "pnl_amount": pnl_amount,
    }


def generate_dataset():
    trades = []

    for current_date in daterange(START_DATE, END_DATE):
        trades_today = choose_trades_for_day()

        for _ in range(trades_today):
            if len(trades) >= TARGET_TRADES:
                return trades
            trades.append(generate_trade(current_date))

    # If still short, add random valid dates
    all_dates = list(daterange(START_DATE, END_DATE))

    while len(trades) < TARGET_TRADES:
        random_date = random.choice(all_dates)
        trades.append(generate_trade(random_date))

    # Sort by date for clean charting
    trades.sort(key=lambda x: x["date"])
    return trades


def write_csv(trades):
    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["date", "symbol", "r_multiple", "pnl_amount"]
        )
        writer.writeheader()
        writer.writerows(trades)


def main():
    random.seed(42)  # repeatable test data
    trades = generate_dataset()
    write_csv(trades)

    base_risk = calculate_base_risk()

    print(f"Generated {len(trades)} trades -> {OUTPUT_FILE}")
    print(f"Account Balance: ${ACCOUNT_BALANCE:,.2f}")
    print(f"Risk %: {RISK_PERCENT:.2f}%")
    print(f"Base Risk / Trade: ${base_risk:,.2f}")


if __name__ == "__main__":
    main()