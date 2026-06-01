import json
import sqlite3
from datetime import datetime
import yfinance as yf
from typing import Callable, Dict, Any, Type
from pydantic import BaseModel, Field
from schema import (
    MCPToolResponse, 
    MCPTextContent, 
    FetchMarketDataInput, 
    SaveMarketDataInput, 
    ReadMarketDataInput
)

class MCPTool:
    """A wrapper mimicking a Model Context Protocol (MCP) tool structure."""
    def __init__(self, name: str, description: str, input_schema: Type[BaseModel], func: Callable):
        self.name = name
        self.description = description
        self.input_schema = input_schema
        self.func = func

    def call(self, arguments: Dict[str, Any]) -> MCPToolResponse:
        try:
            # Validate inputs against Pydantic schema
            validated_args = self.input_schema(**arguments)
            return self.func(validated_args)
        except Exception as e:
            return MCPToolResponse(
                content=[MCPTextContent(text=f"Tool Validation/Execution Error: {str(e)}")],
                is_error=True
            )

# -----------------------------------------------------------------------------
# 1. MCP Tool: fetch_market_data
# -----------------------------------------------------------------------------
def _fetch_market_data_impl(args: FetchMarketDataInput) -> MCPToolResponse:
    ticker_upper = args.ticker.upper().strip()
    
    # Custom trigger to test self-healing loop
    if ticker_upper == "UNKNOWN" or not ticker_upper:
        return MCPToolResponse(
            content=[MCPTextContent(text=json.dumps({}))],
            is_error=False
        )
        
    try:
        # Fetch live data using yfinance
        stock = yf.Ticker(ticker_upper)
        info = stock.info
        
        # If the ticker is invalid or doesn't exist, yfinance info will lack crucial keys
        if not info or not any(k in info for k in ["longName", "regularMarketPrice", "currentPrice"]):
            return MCPToolResponse(
                content=[MCPTextContent(text=json.dumps({}))],
                is_error=False
            )
            
        # Parse fields with safe fallbacks
        price = info.get("currentPrice") or info.get("regularMarketPrice") or info.get("previousClose") or 0.0
        prev_close = info.get("previousClose") or price
        change_percent = ((price - prev_close) / prev_close) * 100.0 if prev_close else 0.0
        
        raw_cap = info.get("marketCap") or 0.0
        market_cap_bn = raw_cap / 1_000_000_000.0 if raw_cap else 0.0
        
        raw_rev = info.get("totalRevenue") or 0.0
        quarterly_revenue_bn = raw_rev / 1_000_000_000.0 if raw_rev else 0.0
        
        data = {
            "company_name": info.get("longName") or info.get("shortName") or ticker_upper,
            "price": float(price),
            "change_percent": float(change_percent),
            "pe_ratio": float(info.get("trailingPE") or info.get("forwardPE") or 0.0),
            "market_cap_bn": float(market_cap_bn),
            "quarterly_revenue_bn": float(quarterly_revenue_bn),
            "earnings_growth_yoy": float(info.get("earningsGrowth") or 0.0)
        }
        
        return MCPToolResponse(
            content=[MCPTextContent(text=json.dumps(data))]
        )
        
    except Exception as e:
        return MCPToolResponse(
            content=[MCPTextContent(text=f"Live API Fetch Error: {str(e)}")],
            is_error=True
        )

fetch_market_data_tool = MCPTool(
    name="fetch_market_data",
    description="Fetch current market, price, and earnings metrics for a given stock ticker.",
    input_schema=FetchMarketDataInput,
    func=_fetch_market_data_impl
)

# -----------------------------------------------------------------------------
# 2. MCP Tool: save_market_data
# -----------------------------------------------------------------------------
def _save_market_data_impl(args: SaveMarketDataInput) -> MCPToolResponse:
    ticker = args.ticker.upper().strip()
    data = args.data
    
    try:
        conn = sqlite3.connect("financial_data.db")
        cursor = conn.cursor()
        
        # Initialize schema
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS market_research (
                ticker TEXT PRIMARY KEY,
                company_name TEXT,
                price REAL,
                change_percent REAL,
                pe_ratio REAL,
                market_cap_bn REAL,
                quarterly_revenue_bn REAL,
                earnings_growth_yoy REAL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Upsert data
        cursor.execute("""
            INSERT OR REPLACE INTO market_research (
                ticker, company_name, price, change_percent, pe_ratio, 
                market_cap_bn, quarterly_revenue_bn, earnings_growth_yoy, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            ticker,
            data.get("company_name"),
            data.get("price"),
            data.get("change_percent"),
            data.get("pe_ratio"),
            data.get("market_cap_bn"),
            data.get("quarterly_revenue_bn"),
            data.get("earnings_growth_yoy"),
            datetime.now().isoformat()
        ))
        
        conn.commit()
        conn.close()
        
        return MCPToolResponse(
            content=[MCPTextContent(text=json.dumps({"status": "success", "message": f"Saved {ticker}."}))]
        )
    except Exception as e:
        return MCPToolResponse(
            content=[MCPTextContent(text=f"DB Write Error: {str(e)}")],
            is_error=True
        )

save_market_data_tool = MCPTool(
    name="save_market_data",
    description="Saves fetched financial metrics for a stock to a local SQLite database.",
    input_schema=SaveMarketDataInput,
    func=_save_market_data_impl
)

# -----------------------------------------------------------------------------
# 3. MCP Tool: read_market_data
# -----------------------------------------------------------------------------
def _read_market_data_impl(args: ReadMarketDataInput) -> MCPToolResponse:
    ticker = args.ticker.upper().strip()
    
    try:
        conn = sqlite3.connect("financial_data.db")
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT company_name, price, change_percent, pe_ratio, market_cap_bn, 
                   quarterly_revenue_bn, earnings_growth_yoy, updated_at 
            FROM market_research WHERE ticker = ?
        """, (ticker,))
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return MCPToolResponse(
                content=[MCPTextContent(text=json.dumps({}))]
            )
            
        data = {
            "company_name": row[0],
            "price": row[1],
            "change_percent": row[2],
            "pe_ratio": row[3],
            "market_cap_bn": row[4],
            "quarterly_revenue_bn": row[5],
            "earnings_growth_yoy": row[6],
            "updated_at": row[7]
        }
        
        return MCPToolResponse(
            content=[MCPTextContent(text=json.dumps(data))]
        )
    except Exception as e:
        return MCPToolResponse(
            content=[MCPTextContent(text=f"DB Read Error: {str(e)}")],
            is_error=True
        )

read_market_data_tool = MCPTool(
    name="read_market_data",
    description="Reads cached financial metrics for a stock from the SQLite database.",
    input_schema=ReadMarketDataInput,
    func=_read_market_data_impl
)
