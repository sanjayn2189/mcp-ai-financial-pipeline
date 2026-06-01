import json
from datetime import datetime
from schema import PipelineState
from tools import fetch_market_data_tool, save_market_data_tool, read_market_data_tool

def researcher_agent(state: PipelineState) -> dict:
    """Researcher Agent: Invokes the mock MCP tool to retrieve financial data."""
    ticker = state["ticker"]
    print(f"\n[Researcher Agent] Fetching market data for: {ticker}")
    
    # Call mock MCP tool
    tool_resp = fetch_market_data_tool.call({"ticker": ticker})
    
    if tool_resp.is_error:
        print(f"[Researcher Agent] Error: {tool_resp.content[0].text}")
        return {
            "research_data": None,
            "status_message": f"Researcher error: {tool_resp.content[0].text}"
        }
    
    # Parse data from standard MCP response
    data = json.loads(tool_resp.content[0].text)
    
    if not data:
        print(f"[Researcher Agent] No data returned for ticker: {ticker}")
        return {
            "research_data": {},
            "status_message": "Researcher returned empty market data."
        }
        
    print(f"[Researcher Agent] Successfully fetched data for {data.get('company_name', ticker)}")
    return {
        "research_data": data,
        "status_message": f"Successfully researched {ticker}."
    }

def db_analyst_agent(state: PipelineState) -> dict:
    """DB Analyst Agent: Persists retrieved research data via the save_market_data MCP tool."""
    data = state["research_data"]
    ticker = state["ticker"]
    
    if not data:
        print(f"[DB Analyst Agent] Aborting database write; no research data exists for {ticker}")
        return {
            "db_saved": False,
            "status_message": "DB analyst skipped - no research data."
        }
        
    print(f"[DB Analyst Agent] Connecting to save: {ticker} via database MCP tool...")
    
    # Call the database MCP tool to save the data
    tool_resp = save_market_data_tool.call({"ticker": ticker, "data": data})
    
    if tool_resp.is_error:
        print(f"[DB Analyst Agent] Error saving to DB: {tool_resp.content[0].text}")
        return {
            "db_saved": False,
            "status_message": f"DB Analyst error: {tool_resp.content[0].text}"
        }
        
    print(f"[DB Analyst Agent] Successfully persisted {ticker} record to SQLite via MCP tool.")
    return {
        "db_saved": True,
        "status_message": f"DB Analyst saved data for {ticker}."
    }

def communicator_agent(state: PipelineState) -> dict:
    """Communicator Agent: Generates email report by querying data via the read_market_data MCP tool."""
    ticker = state["ticker"].upper()
    print(f"[Communicator Agent] Reading from database via MCP tool to draft report for {ticker}...")
    
    # Call the database MCP tool to read the data
    tool_resp = read_market_data_tool.call({"ticker": ticker})
    
    if tool_resp.is_error:
        error_msg = f"Database read error: {tool_resp.content[0].text}"
        print(f"[Communicator Agent] Error: {error_msg}")
        return {
            "email_report": None,
            "status_message": error_msg
        }
        
    row_data = json.loads(tool_resp.content[0].text)
    
    if not row_data:
        error_msg = f"No database records found to build report for: {ticker}"
        print(f"[Communicator Agent] Error: {error_msg}")
        return {
            "email_report": None,
            "status_message": error_msg
        }
        
    company_name = row_data.get("company_name")
    price = row_data.get("price", 0.0)
    change_percent = row_data.get("change_percent", 0.0)
    pe_ratio = row_data.get("pe_ratio", 0.0)
    cap = row_data.get("market_cap_bn", 0.0)
    rev = row_data.get("quarterly_revenue_bn", 0.0)
    growth = row_data.get("earnings_growth_yoy", 0.0)
    updated = row_data.get("updated_at")
    
    # Draft structured professional email report
    sign = "+" if change_percent >= 0 else ""
    growth_analysis = "strong growth" if growth > 0.2 else "stable performance"
    pe_valuation = "premium" if pe_ratio > 30 else "moderate/attractive"
    
    email_body = f"""
================================================================================
AUTONOMIC FINANCIAL INTELLIGENCE REPORT (CONNECTED VIA DATABASE MCP TOOL)
================================================================================
To: Investment Committee <committee@autonomous-funds.com>
Subject: Financial Intelligence Digest: {company_name} ({ticker})
Date: {datetime.now().strftime('%Y-%m-%d')}
Source: Local Research Cache (Last Updated: {updated})

Dear Members,

The multi-agent pipeline has successfully generated a research profile for:
{company_name} ({ticker})

Current Market Overview:
-----------------------
- Stock Price: ${price:.2f} ({sign}{change_percent:.2f}%)
- Valuation (P/E Ratio): {pe_ratio:.1f}x ({pe_valuation} valuation)
- Market Capitalization: ${cap:,.1f} Billion
- Quarterly Revenue: ${rev:.2f} Billion
- Earnings Growth (YoY): {growth * 100:.1f}%

Strategic Summary:
------------------
{company_name} exhibits a {growth_analysis} with a year-over-year earnings expansion of {growth * 100:.1f}%.
Trading at {pe_ratio:.1f}x earnings, the stock currently demonstrates {pe_valuation} valuation relative to sector yields.

Best Regards,
Autonomous Financial Intelligence Agent
================================================================================
"""
    # Log report to the console
    print(email_body)
    
    return {
        "email_report": email_body,
        "status_message": f"Successfully compiled and dispatched financial report for {ticker}."
    }
