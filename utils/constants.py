APP_TITLE = "EdgeStats"
APP_ICON = "📊"

# Required V3 schema
REQUIRED_COLUMNS = {"date", "symbol", "r_multiple", "pnl_amount"}

# Default account size for your prop-style analysis
DEFAULT_STARTING_BALANCE = 100000.0

# Built-in datasets for personal use
BUILT_IN_DATASETS = {
    "Forex 15M / 4H": "icm_forex_15m_4hr_backtested_data.csv",
    "Crypto 15M / 4H": "icm_crypto_15m_4hr_backtested_data.csv",
    "Indices 15M / 4H": "icm_indices_15m_4hr_backtested_data.csv",
    "5M / 1H": "icm_5m_1hr_backtested_data.csv",
}

# Default fallback dataset when no upload is used
DEFAULT_DATASET_LABEL = "Forex 15M / 4H"

# Legacy compatibility (optional, keeps older loader logic safe)
SAMPLE_CSV_FILE = BUILT_IN_DATASETS[DEFAULT_DATASET_LABEL]

# Plotly theme settings
PLOTLY_TEMPLATE = "plotly_dark"
CHART_BG = "#0f172a"