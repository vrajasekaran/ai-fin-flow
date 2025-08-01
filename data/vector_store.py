"""
Vector store for FinFlow AI Agents.

This module provides RAG (Retrieval-Augmented Generation) functionality
using ChromaDB to store and retrieve financial knowledge and research data.
"""

import json
import os
from datetime import datetime
from typing import Any, Dict, List, Optional

import chromadb
from chromadb.config import Settings
from loguru import logger

from config.settings import settings


class VectorStore:
    """
    Vector store for financial knowledge and research data.
    
    This class provides RAG functionality using ChromaDB to:
    - Store financial research data
    - Index documents for semantic search
    - Retrieve relevant information for analysis
    - Maintain knowledge base of financial insights
    """
    
    def __init__(self):
        """Initialize the vector store."""
        self.persist_directory = settings.chroma_persist_directory
        
        # Create persist directory if it doesn't exist
        os.makedirs(self.persist_directory, exist_ok=True)
        
        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path=self.persist_directory,
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        # Initialize collections
        self.research_collection = self.client.get_or_create_collection(
            name="financial_research",
            metadata={"description": "Financial research data and insights"}
        )
        
        self.sec_filings_collection = self.client.get_or_create_collection(
            name="sec_filings",
            metadata={"description": "SEC filings and regulatory documents"}
        )
        
        self.earnings_calls_collection = self.client.get_or_create_collection(
            name="earnings_calls",
            metadata={"description": "Earnings call transcripts and summaries"}
        )
        
        self.market_data_collection = self.client.get_or_create_collection(
            name="market_data",
            metadata={"description": "Market data and technical analysis"}
        )
        
        logger.info("VectorStore initialized successfully")
    
    async def add_research_data(self, research_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Add research data to the vector store.
        
        Args:
            research_data: Research data to store
            
        Returns:
            List[Dict[str, Any]]: Stored entries
        """
        try:
            logger.info("Adding research data to vector store")
            
            entries = []
            symbol = research_data.get("symbol", "UNKNOWN")
            timestamp = research_data.get("timestamp", datetime.now())
            
            # Add financial data
            if "financial_data" in research_data:
                financial_entry = self._create_financial_entry(research_data["financial_data"], symbol, timestamp)
                entries.append(financial_entry)
                await self._add_to_collection(self.research_collection, financial_entry)
            
            # Add fundamental data
            if "fundamental_data" in research_data:
                fundamental_entry = self._create_fundamental_entry(research_data["fundamental_data"], symbol, timestamp)
                entries.append(fundamental_entry)
                await self._add_to_collection(self.research_collection, fundamental_entry)
            
            # Add economic indicators
            if "economic_indicators" in research_data:
                economic_entry = self._create_economic_entry(research_data["economic_indicators"], symbol, timestamp)
                entries.append(economic_entry)
                await self._add_to_collection(self.research_collection, economic_entry)
            
            # Add market sentiment
            if "market_sentiment" in research_data:
                sentiment_entry = self._create_sentiment_entry(research_data["market_sentiment"], symbol, timestamp)
                entries.append(sentiment_entry)
                await self._add_to_collection(self.research_collection, sentiment_entry)
            
            logger.info(f"Added {len(entries)} research entries for {symbol}")
            return entries
            
        except Exception as e:
            logger.error(f"Error adding research data: {str(e)}")
            return []
    
    async def add_sec_filings(self, symbol: str, filings_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Add SEC filings to the vector store.
        
        Args:
            symbol: Stock symbol
            filings_data: SEC filings data
            
        Returns:
            List[Dict[str, Any]]: Stored entries
        """
        try:
            logger.info(f"Adding SEC filings for {symbol}")
            
            entries = []
            for filing in filings_data:
                entry = self._create_sec_filing_entry(filing, symbol)
                entries.append(entry)
                await self._add_to_collection(self.sec_filings_collection, entry)
            
            logger.info(f"Added {len(entries)} SEC filing entries for {symbol}")
            return entries
            
        except Exception as e:
            logger.error(f"Error adding SEC filings: {str(e)}")
            return []
    
    async def add_earnings_calls(self, symbol: str, calls_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Add earnings calls to the vector store.
        
        Args:
            symbol: Stock symbol
            calls_data: Earnings calls data
            
        Returns:
            List[Dict[str, Any]]: Stored entries
        """
        try:
            logger.info(f"Adding earnings calls for {symbol}")
            
            entries = []
            for call in calls_data:
                entry = self._create_earnings_call_entry(call, symbol)
                entries.append(entry)
                await self._add_to_collection(self.earnings_calls_collection, entry)
            
            logger.info(f"Added {len(entries)} earnings call entries for {symbol}")
            return entries
            
        except Exception as e:
            logger.error(f"Error adding earnings calls: {str(e)}")
            return []
    
    async def add_market_data(self, symbol: str, market_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Add market data to the vector store.
        
        Args:
            symbol: Stock symbol
            market_data: Market data
            
        Returns:
            List[Dict[str, Any]]: Stored entries
        """
        try:
            logger.info(f"Adding market data for {symbol}")
            
            entry = self._create_market_data_entry(market_data, symbol)
            await self._add_to_collection(self.market_data_collection, entry)
            
            logger.info(f"Added market data entry for {symbol}")
            return [entry]
            
        except Exception as e:
            logger.error(f"Error adding market data: {str(e)}")
            return []
    
    async def search_research(self, query: str, symbol: str = None, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Search research data.
        
        Args:
            query: Search query
            symbol: Filter by symbol
            limit: Maximum number of results
            
        Returns:
            List[Dict[str, Any]]: Search results
        """
        try:
            logger.info(f"Searching research data: {query}")
            
            where_clause = {"symbol": symbol} if symbol else None
            
            results = self.research_collection.query(
                query_texts=[query],
                n_results=limit,
                where=where_clause
            )
            
            return self._format_search_results(results)
            
        except Exception as e:
            logger.error(f"Error searching research data: {str(e)}")
            return []
    
    async def search_sec_filings(self, query: str, symbol: str = None, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Search SEC filings.
        
        Args:
            query: Search query
            symbol: Filter by symbol
            limit: Maximum number of results
            
        Returns:
            List[Dict[str, Any]]: Search results
        """
        try:
            logger.info(f"Searching SEC filings: {query}")
            
            where_clause = {"symbol": symbol} if symbol else None
            
            results = self.sec_filings_collection.query(
                query_texts=[query],
                n_results=limit,
                where=where_clause
            )
            
            return self._format_search_results(results)
            
        except Exception as e:
            logger.error(f"Error searching SEC filings: {str(e)}")
            return []
    
    async def search_earnings_calls(self, query: str, symbol: str = None, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Search earnings calls.
        
        Args:
            query: Search query
            symbol: Filter by symbol
            limit: Maximum number of results
            
        Returns:
            List[Dict[str, Any]]: Search results
        """
        try:
            logger.info(f"Searching earnings calls: {query}")
            
            where_clause = {"symbol": symbol} if symbol else None
            
            results = self.earnings_calls_collection.query(
                query_texts=[query],
                n_results=limit,
                where=where_clause
            )
            
            return self._format_search_results(results)
            
        except Exception as e:
            logger.error(f"Error searching earnings calls: {str(e)}")
            return []
    
    async def search_market_data(self, query: str, symbol: str = None, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Search market data.
        
        Args:
            query: Search query
            symbol: Filter by symbol
            limit: Maximum number of results
            
        Returns:
            List[Dict[str, Any]]: Search results
        """
        try:
            logger.info(f"Searching market data: {query}")
            
            where_clause = {"symbol": symbol} if symbol else None
            
            results = self.market_data_collection.query(
                query_texts=[query],
                n_results=limit,
                where=where_clause
            )
            
            return self._format_search_results(results)
            
        except Exception as e:
            logger.error(f"Error searching market data: {str(e)}")
            return []
    
    async def get_symbol_data(self, symbol: str) -> Dict[str, Any]:
        """
        Get all data for a specific symbol.
        
        Args:
            symbol: Stock symbol
            
        Returns:
            Dict[str, Any]: All data for the symbol
        """
        try:
            logger.info(f"Getting all data for {symbol}")
            
            data = {
                "research": await self._get_collection_data(self.research_collection, symbol),
                "sec_filings": await self._get_collection_data(self.sec_filings_collection, symbol),
                "earnings_calls": await self._get_collection_data(self.earnings_calls_collection, symbol),
                "market_data": await self._get_collection_data(self.market_data_collection, symbol)
            }
            
            return data
            
        except Exception as e:
            logger.error(f"Error getting symbol data: {str(e)}")
            return {}
    
    def _create_financial_entry(self, financial_data: Dict[str, Any], symbol: str, timestamp: datetime) -> Dict[str, Any]:
        """Create financial data entry."""
        return {
            "id": f"{symbol}_financial_{timestamp.strftime('%Y%m%d_%H%M%S')}",
            "document": f"Financial data for {symbol}: Price ${financial_data.get('price', 0):.2f}, "
                       f"Change {financial_data.get('change_percent', 0):+.2f}%, "
                       f"Volume {financial_data.get('volume', 0):,}, "
                       f"Market Cap ${financial_data.get('market_cap', 0):,.0f}",
            "metadata": {
                "symbol": symbol,
                "type": "financial_data",
                "timestamp": timestamp.isoformat(),
                "price": financial_data.get("price", 0),
                "change_percent": financial_data.get("change_percent", 0),
                "volume": financial_data.get("volume", 0),
                "market_cap": financial_data.get("market_cap", 0)
            }
        }
    
    def _create_fundamental_entry(self, fundamental_data: Dict[str, Any], symbol: str, timestamp: datetime) -> Dict[str, Any]:
        """Create fundamental data entry."""
        return {
            "id": f"{symbol}_fundamental_{timestamp.strftime('%Y%m%d_%H%M%S')}",
            "document": f"Fundamental analysis for {symbol}: Income statement, balance sheet, and cash flow data available",
            "metadata": {
                "symbol": symbol,
                "type": "fundamental_data",
                "timestamp": timestamp.isoformat(),
                "has_income_statement": "income_statement" in fundamental_data,
                "has_balance_sheet": "balance_sheet" in fundamental_data,
                "has_cash_flow": "cash_flow" in fundamental_data
            }
        }
    
    def _create_economic_entry(self, economic_data: Dict[str, Any], symbol: str, timestamp: datetime) -> Dict[str, Any]:
        """Create economic indicators entry."""
        indicators = economic_data.get("indicators", {})
        return {
            "id": f"{symbol}_economic_{timestamp.strftime('%Y%m%d_%H%M%S')}",
            "document": f"Economic indicators for {symbol}: {len(indicators)} key indicators including GDP, unemployment, CPI, and interest rates",
            "metadata": {
                "symbol": symbol,
                "type": "economic_indicators",
                "timestamp": timestamp.isoformat(),
                "indicator_count": len(indicators),
                "indicators": list(indicators.keys())
            }
        }
    
    def _create_sentiment_entry(self, sentiment_data: Dict[str, Any], symbol: str, timestamp: datetime) -> Dict[str, Any]:
        """Create market sentiment entry."""
        return {
            "id": f"{symbol}_sentiment_{timestamp.strftime('%Y%m%d_%H%M%S')}",
            "document": f"Market sentiment for {symbol}: Analyst rating {sentiment_data.get('analyst_rating', 0):.2f}, "
                       f"Analyst count {sentiment_data.get('analyst_count', 0)}, "
                       f"Short ratio {sentiment_data.get('short_ratio', 0):.2f}",
            "metadata": {
                "symbol": symbol,
                "type": "market_sentiment",
                "timestamp": timestamp.isoformat(),
                "analyst_rating": sentiment_data.get("analyst_rating", 0),
                "analyst_count": sentiment_data.get("analyst_count", 0),
                "short_ratio": sentiment_data.get("short_ratio", 0)
            }
        }
    
    def _create_sec_filing_entry(self, filing: Dict[str, Any], symbol: str) -> Dict[str, Any]:
        """Create SEC filing entry."""
        return {
            "id": f"{symbol}_sec_{filing.get('filing_date', datetime.now()).strftime('%Y%m%d')}",
            "document": f"SEC filing for {symbol}: {filing.get('filing_type', 'Unknown')} - {filing.get('summary', 'No summary')}",
            "metadata": {
                "symbol": symbol,
                "type": "sec_filing",
                "filing_type": filing.get("filing_type", "Unknown"),
                "filing_date": filing.get("filing_date", datetime.now()).isoformat(),
                "filing_url": filing.get("filing_url", ""),
                "summary": filing.get("summary", "")
            }
        }
    
    def _create_earnings_call_entry(self, call: Dict[str, Any], symbol: str) -> Dict[str, Any]:
        """Create earnings call entry."""
        return {
            "id": f"{symbol}_earnings_{call.get('call_date', datetime.now()).strftime('%Y%m%d')}",
            "document": f"Earnings call for {symbol}: {call.get('quarter', 'Unknown')} - {call.get('transcript_summary', 'No summary')}",
            "metadata": {
                "symbol": symbol,
                "type": "earnings_call",
                "call_date": call.get("call_date", datetime.now()).isoformat(),
                "quarter": call.get("quarter", "Unknown"),
                "sentiment": call.get("sentiment", "neutral"),
                "transcript_summary": call.get("transcript_summary", "")
            }
        }
    
    def _create_market_data_entry(self, market_data: Dict[str, Any], symbol: str) -> Dict[str, Any]:
        """Create market data entry."""
        return {
            "id": f"{symbol}_market_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "document": f"Market data for {symbol}: Technical indicators, price data, and market metrics",
            "metadata": {
                "symbol": symbol,
                "type": "market_data",
                "timestamp": datetime.now().isoformat(),
                "data_points": len(market_data)
            }
        }
    
    async def _add_to_collection(self, collection, entry: Dict[str, Any]):
        """Add entry to collection."""
        try:
            collection.add(
                documents=[entry["document"]],
                metadatas=[entry["metadata"]],
                ids=[entry["id"]]
            )
        except Exception as e:
            logger.error(f"Error adding to collection: {str(e)}")
    
    def _format_search_results(self, results: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Format search results."""
        try:
            formatted_results = []
            
            if "documents" in results and results["documents"]:
                for i, doc in enumerate(results["documents"][0]):
                    formatted_results.append({
                        "document": doc,
                        "metadata": results["metadatas"][0][i] if "metadatas" in results else {},
                        "distance": results["distances"][0][i] if "distances" in results else 0.0,
                        "id": results["ids"][0][i] if "ids" in results else ""
                    })
            
            return formatted_results
            
        except Exception as e:
            logger.error(f"Error formatting search results: {str(e)}")
            return []
    
    async def _get_collection_data(self, collection, symbol: str) -> List[Dict[str, Any]]:
        """Get all data for a symbol from a collection."""
        try:
            results = collection.get(
                where={"symbol": symbol}
            )
            
            data = []
            if "documents" in results and results["documents"]:
                for i, doc in enumerate(results["documents"]):
                    data.append({
                        "document": doc,
                        "metadata": results["metadatas"][i] if "metadatas" in results else {},
                        "id": results["ids"][i] if "ids" in results else ""
                    })
            
            return data
            
        except Exception as e:
            logger.error(f"Error getting collection data: {str(e)}")
            return []
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """Get statistics for all collections."""
        try:
            stats = {}
            
            for collection_name, collection in [
                ("research", self.research_collection),
                ("sec_filings", self.sec_filings_collection),
                ("earnings_calls", self.earnings_calls_collection),
                ("market_data", self.market_data_collection)
            ]:
                try:
                    count = collection.count()
                    stats[collection_name] = {
                        "count": count,
                        "name": collection.name,
                        "metadata": collection.metadata
                    }
                except Exception as e:
                    stats[collection_name] = {
                        "count": 0,
                        "error": str(e)
                    }
            
            return stats
            
        except Exception as e:
            logger.error(f"Error getting collection stats: {str(e)}")
            return {}


# Export the vector store
__all__ = ["VectorStore"] 