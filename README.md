# PolySense 🕵️‍♂️

**PolySense** is an advanced market intelligence and signal detection engine for **Polymarket**. It tracks wallet activity, identifies "Whale" movements, finds "Smart Money" traders, and sends real-time alerts to Discord.

## Features

- 🧠 **Market Intelligence**:
  - Tracks **Wallet Positions** (Avg Entry, Size, Realized PnL).
  - Calculates **Trader ROI** and Win Rate.
- 📡 **Signal Detection**:
  - **Fresh Whale**: Detects new wallets (<24h age) making large bets.
  - **High Size**: Flags trades significantly above market average.
  - **Smart Money**: Alerts on entries from historically profitable traders.
- 🔔 **Real-Time Alerts**:
  - Sends rich Discord Embeds for HIGH/MEDIUM risk signals.
- 📉 **Backtesting Engine**:
  - Simulates trading strategies using historical database.
  - Reports Hypothetical Win Rate and PnL.
- 📊 **Analytics**:
  - Generates CSV reports of Top Performing Wallets.

## Architecture

- **Monitor**: Async service polling Polymarket activity.
- **Storage**: SQLite + SQLAlchemy for persistent tracking of Markets, Trades, and Wallets.
- **Analyzer**: Computes real-time wallet metrics (Positions, PnL).
- **SignalEngine**: Rule-based system for detecting anomalies.
- **Backtester**: Historical replay system.

## Setup

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/quvoid/PolySense.git
    cd PolySense
    ```

2.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Configuration**:
    Create a `.env` file in the root directory:
    ```env
    POLYMARKET_API_URL=https://clob.polymarket.com
    LOG_LEVEL=INFO
    DISCORD_WEBHOOK_URL=your_discord_webhook_url
    ```

## Usage

### 🚀 Run Live Monitor
Start the intelligence engine to listen for live trades and send alerts:
```bash
python main.py
```

### 📉 Run Backtest
Replay historical trades to test strategy performance:
```bash
python run_backtest.py
```

### 📊 Generate Report
Export top wallet analytics to `performance_report.csv`:
```bash
python generate_report.py
```

## Data Sources ℹ️
- **Real-Time Data**: Sourced from [Polymarket CLOB WebSocket](https://docs.polymarket.com/#websocket-api).
- **Market IDs**: Found in the CLOB API.
    - [Active Markets List](https://clob.polymarket.com/sampling-simplified-markets)
    - Each active market has a `condition_id` or `token_id` used for tracking.

## Structure
- `src/clients`: API interactions (Mock & Real).
- `src/db`: Database models and connection logic.
- `src/services`: Core logic (Monitor, Analyzer, Signals, Backtest, Alerts).
- `src/models`: Pydantic data schemas.
