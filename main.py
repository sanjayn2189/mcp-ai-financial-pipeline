import os
from pipeline import build_pipeline

def run_scenario(scenario_name: str, ticker: str):
    """Utility to trigger and trace a pipeline execution scenario."""
    print("\n" + "=" * 80)
    print(f" SCENARIO: {scenario_name} (Initial Ticker: '{ticker}')")
    print("=" * 80)
    
    # Initialize compilation graph
    app = build_pipeline()
    
    # Initial state payload
    initial_state = {
        "ticker": ticker,
        "research_data": None,
        "db_saved": False,
        "email_report": None,
        "retry_count": 0,
        "status_message": "Pipeline initialized."
    }
    
    # Run the graph
    final_state = app.invoke(initial_state)

if __name__ == "__main__":
    print("=" * 80)
    print("                AUTONOMIC FINANCIAL INTELLIGENCE PIPELINE                    ")
    print("=" * 80)
    
    ticker_input = input("Enter a stock ticker symbol (e.g., TSLA, NVDA, GOOG) or type 'demo': ").strip()
    
    if ticker_input.lower() == "demo":
        # Clean database before run to ensure clear demo
        if os.path.exists("financial_data.db"):
            try:
                os.remove("financial_data.db")
            except PermissionError:
                pass
                
        # Run 1: Standard happy path with a valid ticker
        run_scenario(
            scenario_name="STANDARD FLOW (SUCCESS)",
            ticker="AAPL"
        )
        
        # Run 2: Self-healing path with an unknown ticker
        run_scenario(
            scenario_name="SELF-HEALING FLOW (RETRY & RECOVER)",
            ticker="UNKNOWN"
        )
    else:
        # User input execution
        target_ticker = ticker_input if ticker_input else "AAPL"
        print(f"\n[System] Launching live pipeline for ticker symbol: '{target_ticker}'...")
        run_scenario(
            scenario_name="USER DYNAMIC RUN",
            ticker=target_ticker
        )
