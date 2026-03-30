EdgeStats is a clean and practical trade performance dashboard built with Streamlit, Pandas, and Plotly.

It helps traders quickly review their trading performance using simple CSV input, with a focus on clarity, usability, and meaningful analytics rather than unnecessary complexity.

This project was designed as both a personal-use tool and a portfolio project, with an emphasis on real-world trading metrics such as win rate, profit factor, expectancy, drawdown, streaks, monthly performance, and symbol-level breakdowns.

Features

- Upload and analyze trade data from CSV files
- Filter results by symbol and date range
- View core trading performance metrics
- Track edge quality metrics like expectancy, average win, average loss, and profit factor
- Monitor consistency metrics such as profitable days, losing days, trades per day, and streaks
- Review risk and range metrics including max drawdown, best/worst day, and best/worst month
- Visualize performance with:
  - Equity curve
  - Drawdown curve
  - Monthly P&L
  - Monthly win rate
  - Daily P&L
  - Symbol performance
  - Trade outcome distribution
- Inspect a styled trade log with optional expanded view
- Use a realistic sample dataset generator for testing

Tech Stack

- Python
- Streamlit
- Pandas
- Plotly

Project Structure

EdgeStats/
│
├── app.py
├── sample_trades.csv
├── generate_sample_csv.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── assets/
│   └── styles.css
│
└── utils/
    ├── constants.py
    ├── data_loader.py
    ├── metrics.py
    ├── charts.py
    └── ui.py

CSV Format

The app expects a CSV file with the following columns:

- date
- symbol
- r_multiple
- pnl_amount

Example:

date,symbol,r_multiple,pnl_amount
2025-01-03,XAUUSD,2.50,250.00
2025-01-03,BTCUSDT,-1.00,-100.00
2025-01-04,EURUSD,0.00,0.00

How to Run Locally

1. Clone the repository
2. Open the project folder in VS Code
3. Create and activate a virtual environment
4. Install dependencies
5. Run the Streamlit app

Commands:

python -m venv .venv

.venv\Scripts\Activate.ps1

pip install -r requirements.txt

python -m streamlit run app.py

Sample Data Generator

A helper script is included to generate a realistic large sample dataset for testing.

Run:

python generate_sample_csv.py

You can adjust the following values inside the script:

- ACCOUNT_BALANCE
- RISK_PERCENT
- TARGET_TRADES
- START_DATE
- END_DATE

What I Focused On

This project was intentionally kept practical and minimal.

Instead of trying to replicate a complex prop firm dashboard, the goal was to build a clean analytics tool that focuses on the metrics a trader actually checks regularly:

- Win rate
- Profit factor
- Expectancy
- Net P&L
- Drawdown
- Monthly performance
- Symbol performance
- Trade consistency

Why This Project Matters

This project demonstrates:

- Data cleaning and validation
- File handling in Python
- Modular project structure
- Metric calculation logic
- Interactive dashboard development
- Data visualization
- UI refinement and usability thinking
- Practical product-style project design

Future Improvements

Possible future additions:

- Multi-tab layout (Overview / Analytics / Trade Log)
- Export filtered data and summaries
- Advanced broker CSV mapping
- More custom chart controls
- Session-based persistence
- Deployment for public access

Author

Fahad Rahman

This project was built as part of my software development portfolio and also as a practical tool for personal trading analysis.