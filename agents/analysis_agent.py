"""
Analysis Agent for FinFlow AI Agents.

This agent performs quantitative analysis, generates financial ratios,
creates technical analysis charts, and provides investment insights.
"""

import asyncio
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd
import yfinance as yf
from loguru import logger

from agents.base_agent import BaseAgent
from core.models import FinancialRatios, RiskLevel, TechnicalIndicators


class AnalysisAgent(BaseAgent):
    """
    Analysis Agent for quantitative financial analysis.
    
    This agent:
    - Performs technical analysis with various indicators
    - Calculates financial ratios for fundamental analysis
    - Generates investment recommendations
    - Creates analysis charts and visualizations
    - Provides market trend analysis
    """
    
    def __init__(self):
        """Initialize the Analysis Agent."""
        super().__init__(
            name="AnalysisAgent",
            description="Performs quantitative analysis and generates financial insights"
        )
        
        logger.info("AnalysisAgent initialized successfully")
    
    async def process(self, **kwargs) -> Dict[str, Any]:
        """
        Main processing logic for the Analysis Agent.
        
        Args:
            symbol: Stock symbol to analyze
            research_data: Data from ResearchAgent
            analysis_type: Type of analysis to perform
            timeframe: Analysis timeframe
            
        Returns:
            Dict[str, Any]: Analysis results including technical indicators and ratios
        """
        symbol = kwargs.get("symbol", "").upper()
        research_data = kwargs.get("research_data", {})
        analysis_type = kwargs.get("analysis_type", "comprehensive")
        timeframe = kwargs.get("timeframe", "1y")
        
        logger.info(f"Starting analysis for symbol: {symbol}")
        
        # Validate input
        if not await self.validate_input(symbol=symbol, research_data=research_data):
            raise ValueError(f"Invalid input for analysis: {symbol}")
        
        # Preprocess parameters
        processed_params = await self.preprocess(
            symbol=symbol,
            research_data=research_data,
            analysis_type=analysis_type,
            timeframe=timeframe
        )
        
        # Perform analysis based on type
        results = {
            "symbol": symbol,
            "timestamp": datetime.now(),
            "analysis_type": analysis_type,
            "timeframe": timeframe
        }
        
        if analysis_type in ["comprehensive", "technical"]:
            results["technical_analysis"] = await self._perform_technical_analysis(symbol, timeframe)
        
        if analysis_type in ["comprehensive", "fundamental"]:
            results["fundamental_analysis"] = await self._perform_fundamental_analysis(symbol, research_data)
        
        if analysis_type in ["comprehensive", "trend"]:
            results["trend_analysis"] = await self._perform_trend_analysis(symbol, timeframe)
        
        results["recommendations"] = await self._generate_recommendations(results)
        
        # Postprocess results
        final_results = await self.postprocess(results)
        
        logger.info(f"Analysis completed for {symbol}: {len(final_results)} analysis components")
        
        return final_results
    
    async def _perform_technical_analysis(self, symbol: str, timeframe: str) -> TechnicalIndicators:
        """
        Perform technical analysis with various indicators.
        
        Args:
            symbol: Stock symbol
            timeframe: Analysis timeframe
            
        Returns:
            TechnicalIndicators: Technical analysis results
        """
        try:
            logger.info(f"Performing technical analysis for {symbol}")
            
            # Get historical data
            stock = yf.Ticker(symbol)
            hist = stock.history(period=timeframe)
            
            if hist.empty:
                raise ValueError(f"No historical data available for {symbol}")
            
            # Calculate technical indicators
            rsi = self._calculate_rsi(hist['Close'])
            macd = self._calculate_macd(hist['Close'])
            bollinger_bands = self._calculate_bollinger_bands(hist['Close'])
            moving_averages = self._calculate_moving_averages(hist['Close'])
            support_resistance = self._calculate_support_resistance(hist)
            
            return TechnicalIndicators(
                rsi=rsi,
                macd=macd,
                bollinger_bands=bollinger_bands,
                moving_averages=moving_averages,
                support_resistance=support_resistance
            )
            
        except Exception as e:
            logger.error(f"Error performing technical analysis for {symbol}: {str(e)}")
            return TechnicalIndicators()
    
    async def _perform_fundamental_analysis(self, symbol: str, research_data: Dict[str, Any]) -> FinancialRatios:
        """
        Perform fundamental analysis and calculate financial ratios.
        
        Args:
            symbol: Stock symbol
            research_data: Research data from ResearchAgent
            
        Returns:
            FinancialRatios: Fundamental analysis results
        """
        try:
            logger.info(f"Performing fundamental analysis for {symbol}")
            
            # Get financial data
            stock = yf.Ticker(symbol)
            info = stock.info
            
            # Calculate financial ratios
            current_ratio = self._calculate_current_ratio(info)
            debt_to_equity = self._calculate_debt_to_equity(info)
            return_on_equity = self._calculate_roe(info)
            return_on_assets = self._calculate_roa(info)
            profit_margin = self._calculate_profit_margin(info)
            quick_ratio = self._calculate_quick_ratio(info)
            
            return FinancialRatios(
                current_ratio=current_ratio,
                debt_to_equity=debt_to_equity,
                return_on_equity=return_on_equity,
                return_on_assets=return_on_assets,
                profit_margin=profit_margin,
                quick_ratio=quick_ratio
            )
            
        except Exception as e:
            logger.error(f"Error performing fundamental analysis for {symbol}: {str(e)}")
            return FinancialRatios()
    
    async def _perform_trend_analysis(self, symbol: str, timeframe: str) -> Dict[str, Any]:
        """
        Perform trend analysis and market pattern recognition.
        
        Args:
            symbol: Stock symbol
            timeframe: Analysis timeframe
            
        Returns:
            Dict[str, Any]: Trend analysis results
        """
        try:
            logger.info(f"Performing trend analysis for {symbol}")
            
            # Get historical data
            stock = yf.Ticker(symbol)
            hist = stock.history(period=timeframe)
            
            if hist.empty:
                raise ValueError(f"No historical data available for {symbol}")
            
            # Calculate trend indicators
            trend_direction = self._calculate_trend_direction(hist['Close'])
            trend_strength = self._calculate_trend_strength(hist['Close'])
            volatility = self._calculate_volatility(hist['Close'])
            momentum = self._calculate_momentum(hist['Close'])
            
            return {
                "trend_direction": trend_direction,
                "trend_strength": trend_strength,
                "volatility": volatility,
                "momentum": momentum,
                "support_levels": self._find_support_levels(hist),
                "resistance_levels": self._find_resistance_levels(hist),
                "breakout_points": self._identify_breakout_points(hist)
            }
            
        except Exception as e:
            logger.error(f"Error performing trend analysis for {symbol}: {str(e)}")
            return {}
    
    async def _generate_recommendations(self, analysis_results: Dict[str, Any]) -> List[str]:
        """
        Generate investment recommendations based on analysis results.
        
        Args:
            analysis_results: Results from all analysis components
            
        Returns:
            List[str]: Investment recommendations
        """
        try:
            logger.info("Generating investment recommendations")
            
            recommendations = []
            
            # Technical analysis recommendations
            if "technical_analysis" in analysis_results:
                tech_analysis = analysis_results["technical_analysis"]
                
                if tech_analysis.rsi:
                    if tech_analysis.rsi > 70:
                        recommendations.append("RSI indicates overbought conditions - consider taking profits")
                    elif tech_analysis.rsi < 30:
                        recommendations.append("RSI indicates oversold conditions - potential buying opportunity")
                
                if tech_analysis.moving_averages:
                    current_price = analysis_results.get("current_price", 0)
                    ma_50 = tech_analysis.moving_averages.get("MA50", 0)
                    ma_200 = tech_analysis.moving_averages.get("MA200", 0)
                    
                    if current_price > ma_50 > ma_200:
                        recommendations.append("Strong uptrend confirmed by moving averages")
                    elif current_price < ma_50 < ma_200:
                        recommendations.append("Strong downtrend confirmed by moving averages")
            
            # Fundamental analysis recommendations
            if "fundamental_analysis" in analysis_results:
                fund_analysis = analysis_results["fundamental_analysis"]
                
                if fund_analysis.pe_ratio:
                    if fund_analysis.pe_ratio < 15:
                        recommendations.append("Low P/E ratio suggests potential undervaluation")
                    elif fund_analysis.pe_ratio > 25:
                        recommendations.append("High P/E ratio suggests potential overvaluation")
                
                if fund_analysis.debt_to_equity:
                    if fund_analysis.debt_to_equity > 1.0:
                        recommendations.append("High debt-to-equity ratio indicates financial risk")
                    elif fund_analysis.debt_to_equity < 0.5:
                        recommendations.append("Low debt-to-equity ratio indicates strong financial position")
            
            # Trend analysis recommendations
            if "trend_analysis" in analysis_results:
                trend_analysis = analysis_results["trend_analysis"]
                
                if trend_analysis.get("trend_direction") == "upward":
                    recommendations.append("Strong upward trend - consider buying on dips")
                elif trend_analysis.get("trend_direction") == "downward":
                    recommendations.append("Strong downward trend - consider waiting for reversal")
            
            # Add general recommendations
            recommendations.append("Diversify your portfolio to manage risk")
            recommendations.append("Consider your investment time horizon and risk tolerance")
            recommendations.append("Regularly review and rebalance your portfolio")
            
            return recommendations[:5]  # Limit to top 5 recommendations
            
        except Exception as e:
            logger.error(f"Error generating recommendations: {str(e)}")
            return ["Unable to generate specific recommendations at this time"]
    
    def _calculate_rsi(self, prices: pd.Series, period: int = 14) -> Optional[float]:
        """Calculate Relative Strength Index."""
        try:
            delta = prices.diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
            rs = gain / loss
            rsi = 100 - (100 / (1 + rs))
            return float(rsi.iloc[-1])
        except Exception:
            return None
    
    def _calculate_macd(self, prices: pd.Series) -> Optional[Dict[str, float]]:
        """Calculate MACD indicator."""
        try:
            ema_12 = prices.ewm(span=12).mean()
            ema_26 = prices.ewm(span=26).mean()
            macd_line = ema_12 - ema_26
            signal_line = macd_line.ewm(span=9).mean()
            histogram = macd_line - signal_line
            
            return {
                "macd_line": float(macd_line.iloc[-1]),
                "signal_line": float(signal_line.iloc[-1]),
                "histogram": float(histogram.iloc[-1])
            }
        except Exception:
            return None
    
    def _calculate_bollinger_bands(self, prices: pd.Series, period: int = 20) -> Optional[Dict[str, List[float]]]:
        """Calculate Bollinger Bands."""
        try:
            sma = prices.rolling(window=period).mean()
            std = prices.rolling(window=period).std()
            upper_band = sma + (std * 2)
            lower_band = sma - (std * 2)
            
            return {
                "upper": upper_band.tail(10).tolist(),
                "middle": sma.tail(10).tolist(),
                "lower": lower_band.tail(10).tolist()
            }
        except Exception:
            return None
    
    def _calculate_moving_averages(self, prices: pd.Series) -> Optional[Dict[str, float]]:
        """Calculate various moving averages."""
        try:
            return {
                "MA20": float(prices.rolling(window=20).mean().iloc[-1]),
                "MA50": float(prices.rolling(window=50).mean().iloc[-1]),
                "MA200": float(prices.rolling(window=200).mean().iloc[-1])
            }
        except Exception:
            return None
    
    def _calculate_support_resistance(self, hist: pd.DataFrame) -> Optional[Dict[str, float]]:
        """Calculate support and resistance levels."""
        try:
            high = hist['High'].max()
            low = hist['Low'].min()
            current = hist['Close'].iloc[-1]
            
            return {
                "resistance": high,
                "support": low,
                "current": current
            }
        except Exception:
            return None
    
    def _calculate_current_ratio(self, info: Dict[str, Any]) -> Optional[float]:
        """Calculate current ratio."""
        try:
            current_assets = info.get('totalCurrentAssets', 0)
            current_liabilities = info.get('totalCurrentLiabilities', 0)
            
            if current_liabilities == 0:
                return None
                
            return current_assets / current_liabilities
        except Exception:
            return None
    
    def _calculate_debt_to_equity(self, info: Dict[str, Any]) -> Optional[float]:
        """Calculate debt-to-equity ratio."""
        try:
            total_debt = info.get('totalDebt', 0)
            total_equity = info.get('totalEquity', 0)
            
            if total_equity == 0:
                return None
                
            return total_debt / total_equity
        except Exception:
            return None
    
    def _calculate_roe(self, info: Dict[str, Any]) -> Optional[float]:
        """Calculate return on equity."""
        try:
            net_income = info.get('netIncomeToCommon', 0)
            total_equity = info.get('totalEquity', 0)
            
            if total_equity == 0:
                return None
                
            return net_income / total_equity
        except Exception:
            return None
    
    def _calculate_roa(self, info: Dict[str, Any]) -> Optional[float]:
        """Calculate return on assets."""
        try:
            net_income = info.get('netIncomeToCommon', 0)
            total_assets = info.get('totalAssets', 0)
            
            if total_assets == 0:
                return None
                
            return net_income / total_assets
        except Exception:
            return None
    
    def _calculate_profit_margin(self, info: Dict[str, Any]) -> Optional[float]:
        """Calculate profit margin."""
        try:
            net_income = info.get('netIncomeToCommon', 0)
            total_revenue = info.get('totalRevenue', 0)
            
            if total_revenue == 0:
                return None
                
            return net_income / total_revenue
        except Exception:
            return None
    
    def _calculate_quick_ratio(self, info: Dict[str, Any]) -> Optional[float]:
        """Calculate quick ratio."""
        try:
            current_assets = info.get('totalCurrentAssets', 0)
            inventory = info.get('inventory', 0)
            current_liabilities = info.get('totalCurrentLiabilities', 0)
            
            if current_liabilities == 0:
                return None
                
            return (current_assets - inventory) / current_liabilities
        except Exception:
            return None
    
    def _calculate_trend_direction(self, prices: pd.Series) -> str:
        """Calculate trend direction."""
        try:
            if len(prices) < 20:
                return "neutral"
            
            recent_prices = prices.tail(20)
            slope = np.polyfit(range(len(recent_prices)), recent_prices, 1)[0]
            
            if slope > 0.01:
                return "upward"
            elif slope < -0.01:
                return "downward"
            else:
                return "neutral"
        except Exception:
            return "neutral"
    
    def _calculate_trend_strength(self, prices: pd.Series) -> float:
        """Calculate trend strength (0-1)."""
        try:
            if len(prices) < 20:
                return 0.0
            
            recent_prices = prices.tail(20)
            correlation = np.corrcoef(range(len(recent_prices)), recent_prices)[0, 1]
            return abs(correlation)
        except Exception:
            return 0.0
    
    def _calculate_volatility(self, prices: pd.Series) -> float:
        """Calculate historical volatility."""
        try:
            returns = prices.pct_change().dropna()
            return float(returns.std() * np.sqrt(252))  # Annualized volatility
        except Exception:
            return 0.0
    
    def _calculate_momentum(self, prices: pd.Series) -> float:
        """Calculate price momentum."""
        try:
            if len(prices) < 20:
                return 0.0
            
            return float((prices.iloc[-1] / prices.iloc[-20]) - 1)
        except Exception:
            return 0.0
    
    def _find_support_levels(self, hist: pd.DataFrame) -> List[float]:
        """Find support levels."""
        try:
            # Simple support level detection
            lows = hist['Low'].rolling(window=10).min()
            support_levels = lows.dropna().unique().tolist()
            return sorted(support_levels)[-3:]  # Top 3 support levels
        except Exception:
            return []
    
    def _find_resistance_levels(self, hist: pd.DataFrame) -> List[float]:
        """Find resistance levels."""
        try:
            # Simple resistance level detection
            highs = hist['High'].rolling(window=10).max()
            resistance_levels = highs.dropna().unique().tolist()
            return sorted(resistance_levels)[-3:]  # Top 3 resistance levels
        except Exception:
            return []
    
    def _identify_breakout_points(self, hist: pd.DataFrame) -> List[Dict[str, Any]]:
        """Identify potential breakout points."""
        try:
            breakouts = []
            current_price = hist['Close'].iloc[-1]
            
            # Check for resistance breakouts
            resistance_levels = self._find_resistance_levels(hist)
            for level in resistance_levels:
                if current_price > level * 1.02:  # 2% above resistance
                    breakouts.append({
                        "type": "resistance_breakout",
                        "level": level,
                        "strength": "strong" if current_price > level * 1.05 else "weak"
                    })
            
            # Check for support breakouts
            support_levels = self._find_support_levels(hist)
            for level in support_levels:
                if current_price < level * 0.98:  # 2% below support
                    breakouts.append({
                        "type": "support_breakout",
                        "level": level,
                        "strength": "strong" if current_price < level * 0.95 else "weak"
                    })
            
            return breakouts
        except Exception:
            return []
    
    async def validate_input(self, **kwargs) -> bool:
        """
        Validate input parameters for the Analysis Agent.
        
        Args:
            symbol: Stock symbol to validate
            research_data: Research data to validate
            
        Returns:
            bool: True if input is valid
        """
        symbol = kwargs.get("symbol", "")
        research_data = kwargs.get("research_data", {})
        
        # Basic validation
        if not symbol or len(symbol) > 10:
            return False
        
        # Check if research data is available
        if not research_data:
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
        kwargs.setdefault("analysis_type", "comprehensive")
        kwargs.setdefault("timeframe", "1y")
        
        return kwargs
    
    async def postprocess(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Postprocess analysis results.
        
        Args:
            result: Raw analysis results
            
        Returns:
            Dict[str, Any]: Processed results
        """
        # Add metadata
        result["analysis_agent_version"] = "1.0.0"
        result["analysis_methods"] = ["Technical", "Fundamental", "Trend"]
        result["processing_time"] = self.execution_time
        
        # Add confidence scores
        if "technical_analysis" in result:
            result["technical_confidence"] = self._calculate_technical_confidence(result["technical_analysis"])
        
        if "fundamental_analysis" in result:
            result["fundamental_confidence"] = self._calculate_fundamental_confidence(result["fundamental_analysis"])
        
        return result
    
    def _calculate_technical_confidence(self, tech_analysis: TechnicalIndicators) -> float:
        """Calculate confidence score for technical analysis."""
        try:
            confidence = 0.0
            indicators_count = 0
            
            if tech_analysis.rsi is not None:
                confidence += 0.2
                indicators_count += 1
            
            if tech_analysis.macd is not None:
                confidence += 0.2
                indicators_count += 1
            
            if tech_analysis.moving_averages is not None:
                confidence += 0.2
                indicators_count += 1
            
            if tech_analysis.bollinger_bands is not None:
                confidence += 0.2
                indicators_count += 1
            
            if tech_analysis.support_resistance is not None:
                confidence += 0.2
                indicators_count += 1
            
            return confidence if indicators_count > 0 else 0.0
        except Exception:
            return 0.0
    
    def _calculate_fundamental_confidence(self, fund_analysis: FinancialRatios) -> float:
        """Calculate confidence score for fundamental analysis."""
        try:
            confidence = 0.0
            ratios_count = 0
            
            if fund_analysis.current_ratio is not None:
                confidence += 0.15
                ratios_count += 1
            
            if fund_analysis.debt_to_equity is not None:
                confidence += 0.15
                ratios_count += 1
            
            if fund_analysis.return_on_equity is not None:
                confidence += 0.2
                ratios_count += 1
            
            if fund_analysis.return_on_assets is not None:
                confidence += 0.2
                ratios_count += 1
            
            if fund_analysis.profit_margin is not None:
                confidence += 0.15
                ratios_count += 1
            
            if fund_analysis.quick_ratio is not None:
                confidence += 0.15
                ratios_count += 1
            
            return confidence if ratios_count > 0 else 0.0
        except Exception:
            return 0.0


# Export the agent
__all__ = ["AnalysisAgent"] 