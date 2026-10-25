from typing import TypedDict, Annotated, List, Dict
import operator

def merge_portfolio_data(a: Dict[str, Dict[str, any]], b: Dict[str, Dict[str, any]]) -> Dict[str, Dict[str, any]]:
    """Deep merge portfolio data dictionaries across parallel nodes."""
    if not a:
        return b or {}
    if not b:
        return a or {}
    merged = {k: dict(v) if isinstance(v, dict) else v for k, v in a.items()}
    for k, v in b.items():
        if k in merged and isinstance(merged[k], dict) and isinstance(v, dict):
            merged[k].update(v)
        else:
            merged[k] = v
    return merged

class GraphState(TypedDict):
    # Stock symbol (for single stock queries)
    symbol: str 
    # List of stock symbols for portfolio/comparison
    symbols: List[str]
    # Intent of the user (Status, Portfolio, Comparison)
    intent: str
    
    # Tool results (Individual)
    fundamental_data: Dict[str, any]
    technical_data: Dict[str, any]
    sentiment_data: List[Dict[str, any]]
    
    # Advanced Data
    # Mapping of symbol -> {fundamental, technical, sentiment}
    portfolio_data: Annotated[Dict[str, Dict[str, any]], merge_portfolio_data]
    comparison_results: Dict[str, any]
    
    # Final consolidated report
    final_report: str
    
    # Internal logs/state
    messages: Annotated[List[str], operator.add]
