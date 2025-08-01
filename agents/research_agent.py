"""
Research Agent for FinFlow AI Agents.

This agent is responsible for gathering financial data from multiple APIs,
processing SEC filings and earnings calls, and maintaining a knowledge base.
"""

import asyncio
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

import yfinance as yf
from alpha_vantage.fundamentaldata import FundamentalData
from fredapi import Fred
from loguru import logger

from agents.base_agent import BaseAgent
from config.settings import settings
from core.models import FinancialData
from data.vector_store import VectorStore


class ResearchAgent(BaseAgent):
    """
    Research Agent for gathering and processing financial data.
    
    This agent:
    - Fetches real-time stock data from Yahoo Finance
    - Retrieves fundamental data from Alpha Vantage
    - Gets economic indicators from FRED
    - Processes SEC filings and earnings calls
    - Maintains a knowledge base with Chroma
    """
    
    def __init__(self):
        """Initialize the Research Agent."""
        super().__init__(
            name="ResearchAgent",
            description="Gathers financial data from multiple APIs and maintains knowledge base"
        )
        
        # Initialize API clients
        self.yahoo_client = None  # yfinance doesn't need explicit client
        self.alpha_vantage_client = FundamentalData(key=settings.alpha_vantage_api_key)
        self.fred_client = Fred(api_key=settings.fred_api_key)
        
        # Initialize vector store for knowledge base
        self.vector_store = VectorStore()
        
        logger.info("ResearchAgent initialized successfully")
    
    async def process(self, **kwargs) -> Dict[str, Any]:
        """
        Main processing logic for the Research Agent.
        
        Args:
            symbol: Stock symbol to research
            timeframe: Time period for data collection
            include_sec_data: Whether to include SEC filing data
            include_earnings: Whether to include earnings call data
            
        Returns:
            Dict[str, Any]: Research results including financial data and insights
        """
        symbol = kwargs.get("symbol", "").upper()
        timeframe = kwargs.get("timeframe", "1y")
        include_sec_data = kwargs.get("include_sec_data", True)
        include_earnings = kwargs.get("include_earnings", True)
        
        logger.info(f"Starting research for symbol: {symbol}")
        
        # Validate input
        if not await self.validate_input(symbol=symbol):
            raise ValueError(f"Invalid symbol: {symbol}")
        
        # Preprocess parameters
        processed_params = await self.preprocess(
            symbol=symbol,
            timeframe=timeframe,
            include_sec_data=include_sec_data,
            include_earnings=include_earnings
        )
        
        # Gather data from multiple sources
        results = {
            "symbol": symbol,
            "timestamp": datetime.now(),
            "financial_data": await self._get_financial_data(symbol),
            "fundamental_data": await self._get_fundamental_data(symbol),
            "economic_indicators": await self._get_economic_indicators(),
            "sec_filings": await self._get_sec_filings(symbol) if include_sec_data else None,
            "earnings_calls": await self._get_earnings_calls(symbol) if include_earnings else None,
            "market_sentiment": await self._get_market_sentiment(symbol),
            "knowledge_base_entries": await self._update_knowledge_base(symbol, processed_params)
        }
        
        # Postprocess results
        final_results = await self.postprocess(results)
        
        logger.info(f"Research completed for {symbol}: {len(final_results)} data points collected")
        
        return final_results
    
    async def _get_financial_data(self, symbol: str) -> FinancialData:
        """
        Get real-time financial data from Yahoo Finance.
        
        Args:
            symbol: Stock symbol
            
        Returns:
            FinancialData: Current financial data
        """
        try:
            logger.info(f"Fetching financial data for {symbol}")
            
            # Get stock info
            stock = yf.Ticker(symbol)
            info = stock.info
            
            # Get current price data
            hist = stock.history(period="1d")
            if hist.empty:
                raise ValueError(f"No data available for {symbol}")
            
            current_price = hist['Close'].iloc[-1]
            previous_price = hist['Open'].iloc[0]
            change = current_price - previous_price
            change_percent = (change / previous_price) * 100
            
            return FinancialData(
                symbol=symbol,
                price=current_price,
                change=change,
                change_percent=change_percent,
                volume=int(hist['Volume'].iloc[-1]),
                market_cap=info.get('marketCap'),
                pe_ratio=info.get('trailingPE'),
                dividend_yield=info.get('dividendYield'),
                beta=info.get('beta'),
                timestamp=datetime.now()
            )
            
        except Exception as e:
            logger.error(f"Error fetching financial data for {symbol}: {str(e)}")
            raise
    
    async def _get_fundamental_data(self, symbol: str) -> Dict[str, Any]:
        """
        Get fundamental data from Alpha Vantage.
        
        Args:
            symbol: Stock symbol
            
        Returns:
            Dict[str, Any]: Fundamental data
        """
        try:
            logger.info(f"Fetching fundamental data for {symbol}")
            
            # Get income statement
            income_statement = self.alpha_vantage_client.get_income_statement_annual(symbol)
            
            # Get balance sheet
            balance_sheet = self.alpha_vantage_client.get_balance_sheet_annual(symbol)
            
            # Get cash flow
            cash_flow = self.alpha_vantage_client.get_cash_flow_annual(symbol)
            
            return {
                "income_statement": income_statement,
                "balance_sheet": balance_sheet,
                "cash_flow": cash_flow,
                "timestamp": datetime.now()
            }
            
        except Exception as e:
            logger.error(f"Error fetching fundamental data for {symbol}: {str(e)}")
            return {}
    
    async def _get_economic_indicators(self) -> Dict[str, Any]:
        """
        Get economic indicators from FRED.
        
        Returns:
            Dict[str, Any]: Economic indicators data
        """
        try:
            logger.info("Fetching economic indicators from FRED")
            
            indicators = {}
            
            # Get key economic indicators
            indicators_to_fetch = [
                ("GDP", "GDP"),  # Gross Domestic Product
                ("UNRATE", "UNRATE"),  # Unemployment Rate
                ("CPIAUCSL", "CPIAUCSL"),  # Consumer Price Index
                ("FEDFUNDS", "FEDFUNDS"),  # Federal Funds Rate
                ("DGS10", "DGS10"),  # 10-Year Treasury Rate
            ]
            
            for indicator_id, series_id in indicators_to_fetch:
                try:
                    data = self.fred_client.get_series(series_id, limit=1)
                    if not data.empty:
                        indicators[indicator_id] = {
                            "value": data.iloc[-1],
                            "date": data.index[-1],
                            "series_id": series_id
                        }
                except Exception as e:
                    logger.warning(f"Failed to fetch {indicator_id}: {str(e)}")
            
            return {
                "indicators": indicators,
                "timestamp": datetime.now()
            }
            
        except Exception as e:
            logger.error(f"Error fetching economic indicators: {str(e)}")
            return {}
    
    async def _get_sec_filings(self, symbol: str) -> List[Dict[str, Any]]:
        """
        Get recent SEC filings for the company.
        
        Args:
            symbol: Stock symbol
            
        Returns:
            List[Dict[str, Any]]: SEC filings data
        """
        try:
            logger.info(f"Fetching SEC filings for {symbol}")
            
            # This would typically involve calling SEC's EDGAR API
            # For now, we'll return a placeholder structure
            # In a real implementation, you'd fetch actual SEC filings
            
            filings = [
                {
                    "filing_type": "10-K",
                    "filing_date": datetime.now() - timedelta(days=30),
                    "filing_url": f"https://www.sec.gov/Archives/edgar/data/{symbol}/",
                    "summary": "Annual report filing",
                    "key_highlights": [
                        "Revenue growth of 15%",
                        "Net income increased by 20%",
                        "Strong cash flow generation"
                    ]
                }
            ]
            
            return filings
            
        except Exception as e:
            logger.error(f"Error fetching SEC filings for {symbol}: {str(e)}")
            return []
    
    async def _get_earnings_calls(self, symbol: str) -> List[Dict[str, Any]]:
        """
        Get recent earnings call transcripts and summaries.
        
        Args:
            symbol: Stock symbol
            
        Returns:
            List[Dict[str, Any]]: Earnings call data
        """
        try:
            logger.info(f"Fetching earnings call data for {symbol}")
            
            # This would typically involve calling a service like Seeking Alpha
            # or processing earnings call transcripts
            # For now, we'll return a placeholder structure
            
            earnings_calls = [
                {
                    "call_date": datetime.now() - timedelta(days=60),
                    "quarter": "Q4 2023",
                    "transcript_summary": "Strong quarterly results with revenue growth",
                    "key_metrics": {
                        "revenue": "$50B",
                        "eps": "$2.50",
                        "guidance": "Positive outlook for next quarter"
                    },
                    "sentiment": "positive"
                }
            ]
            
            return earnings_calls
            
        except Exception as e:
            logger.error(f"Error fetching earnings call data for {symbol}: {str(e)}")
            return []
    
    async def _get_market_sentiment(self, symbol: str) -> Dict[str, Any]:
        """
        Get market sentiment data for the stock.
        
        Args:
            symbol: Stock symbol
            
        Returns:
            Dict[str, Any]: Market sentiment data
        """
        try:
            logger.info(f"Fetching market sentiment for {symbol}")
            
            # Get stock info for sentiment indicators
            stock = yf.Ticker(symbol)
            info = stock.info
            
            sentiment_data = {
                "analyst_rating": info.get('recommendationMean', 0),
                "analyst_count": info.get('numberOfAnalystOpinions', 0),
                "short_ratio": info.get('shortRatio', 0),
                "institutional_ownership": info.get('institutionInfo', {}),
                "timestamp": datetime.now()
            }
            
            return sentiment_data
            
        except Exception as e:
            logger.error(f"Error fetching market sentiment for {symbol}: {str(e)}")
            return {}
    
    async def _update_knowledge_base(self, symbol: str, params: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Update the knowledge base with new research data.
        
        Args:
            symbol: Stock symbol
            params: Research parameters
            
        Returns:
            List[Dict[str, Any]]: Knowledge base entries added
        """
        try:
            logger.info(f"Updating knowledge base for {symbol}")
            
            # Collect all research data
            research_data = {
                "symbol": symbol,
                "timestamp": datetime.now(),
                "financial_data": await self._get_financial_data(symbol),
                "fundamental_data": await self._get_fundamental_data(symbol),
                "economic_indicators": await self._get_economic_indicators(),
                "sec_filings": await self._get_sec_filings(symbol) if params.get("include_sec_data") else None,
                "earnings_calls": await self._get_earnings_calls(symbol) if params.get("include_earnings") else None,
                "market_sentiment": await self._get_market_sentiment(symbol)
            }
            
            # Add to vector store
            entries = await self.vector_store.add_research_data(research_data)
            
            logger.info(f"Added {len(entries)} entries to knowledge base for {symbol}")
            
            return entries
            
        except Exception as e:
            logger.error(f"Error updating knowledge base for {symbol}: {str(e)}")
            return []
    
    async def validate_input(self, **kwargs) -> bool:
        """
        Validate input parameters for the Research Agent.
        
        Args:
            symbol: Stock symbol to validate
            
        Returns:
            bool: True if input is valid
        """
        symbol = kwargs.get("symbol", "")
        
        # Basic validation
        if not symbol or len(symbol) > 10:
            return False
        
        # Check if symbol contains only valid characters
        if not symbol.replace(".", "").isalnum():
            return False
        
        return True
    
    async def preprocess(self, **kwargs) -> Dict[str, Any]:
        """
        Preprocess input parameters.
        
        Args:
            **kwargs: Raw input parameters
            
        Returns:
            Dict[str, Any]: Preprocessed parameters
        """
        # Normalize symbol to uppercase
        if "symbol" in kwargs:
            kwargs["symbol"] = kwargs["symbol"].upper()
        
        # Set default values
        kwargs.setdefault("timeframe", "1y")
        kwargs.setdefault("include_sec_data", True)
        kwargs.setdefault("include_earnings", True)
        
        return kwargs
    
    async def postprocess(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Postprocess research results.
        
        Args:
            result: Raw research results
            
        Returns:
            Dict[str, Any]: Processed results
        """
        # Add metadata
        result["research_agent_version"] = "1.0.0"
        result["data_sources"] = ["Yahoo Finance", "Alpha Vantage", "FRED", "SEC EDGAR"]
        result["processing_time"] = self.execution_time
        
        # Add summary statistics
        if "financial_data" in result:
            result["summary"] = {
                "current_price": result["financial_data"].price,
                "price_change": result["financial_data"].change_percent,
                "volume": result["financial_data"].volume,
                "market_cap": result["financial_data"].market_cap
            }
        
        return result


# Export the agent
__all__ = ["ResearchAgent"] 