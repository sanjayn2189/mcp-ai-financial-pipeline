from typing import TypedDict, Dict, Any, Optional, List
from pydantic import BaseModel, Field

class PipelineState(TypedDict):
    """The State of the LangGraph multi-agent pipeline."""
    ticker: str
    research_data: Optional[Dict[str, Any]]
    db_saved: bool
    email_report: Optional[str]
    retry_count: int
    status_message: str

class MCPTextContent(BaseModel):
    """Standardized MCP content representation."""
    type: str = "text"
    text: str

class MCPToolResponse(BaseModel):
    """Standardized Model Context Protocol tool response format."""
    content: List[MCPTextContent]
    is_error: bool = False

class SaveMarketDataInput(BaseModel):
    """Schema for saving market data to the database."""
    ticker: str = Field(..., description="The stock ticker symbol (e.g., AAPL)")
    data: Dict[str, Any] = Field(..., description="The stock market metrics dictionary")

class ReadMarketDataInput(BaseModel):
    """Schema for reading cached market data from the database."""
    ticker: str = Field(..., description="The stock ticker symbol (e.g., AAPL)")

class FetchMarketDataInput(BaseModel):
    """Schema for the fetch_market_data tool arguments."""
    ticker: str = Field(..., description="The stock ticker symbol (e.g., AAPL, MSFT)")
