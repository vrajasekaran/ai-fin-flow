"""
Risk Agent for FinFlow AI Agents.

This agent assesses portfolio risks, calculates Value at Risk (VaR),
performs stress tests, and monitors market volatility.
"""

import asyncio
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd
import yfinance as yf
from loguru import logger
from scipy import stats

from agents.base_agent import BaseAgent
from config.settings import settings
from core.models import RiskLevel, RiskMetrics


class RiskAgent(BaseAgent):
    """
    Risk Agent for portfolio risk assessment and management.
    
    This agent:
    - Calculates Value at Risk (VaR) at different confidence levels
    - Performs stress testing scenarios
    - Monitors market volatility and correlation
    - Assesses portfolio concentration risk
    - Provides risk-adjusted return metrics
    """
    
    def __init__(self):
        """Initialize the Risk Agent."""
        super().__init__(
            name="RiskAgent",
            description="Assesses portfolio risks and calculates risk metrics"
        )
        
        logger.info("RiskAgent initialized successfully")
    
    async def process(self, **kwargs) -> Dict[str, Any]:
        """
        Main processing logic for the Risk Agent.
        
        Args:
            symbol: Stock symbol to analyze
            research_data: Data from ResearchAgent
            analysis_data: Data from AnalysisAgent
            portfolio_data: Portfolio holdings data
            risk_tolerance: Risk tolerance level
            time_horizon: Investment time horizon
            
        Returns:
            Dict[str, Any]: Risk assessment results including VaR and stress tests
        """
        symbol = kwargs.get("symbol", "").upper()
        research_data = kwargs.get("research_data", {})
        analysis_data = kwargs.get("analysis_data", {})
        portfolio_data = kwargs.get("portfolio_data", {})
        risk_tolerance = kwargs.get("risk_tolerance", "medium")
        time_horizon = kwargs.get("time_horizon", "1y")
        
        logger.info(f"Starting risk assessment for symbol: {symbol}")
        
        # Validate input
        if not await self.validate_input(symbol=symbol, research_data=research_data):
            raise ValueError(f"Invalid input for risk assessment: {symbol}")
        
        # Preprocess parameters
        processed_params = await self.preprocess(
            symbol=symbol,
            research_data=research_data,
            analysis_data=analysis_data,
            portfolio_data=portfolio_data,
            risk_tolerance=risk_tolerance,
            time_horizon=time_horizon
        )
        
        # Perform risk assessments
        results = {
            "symbol": symbol,
            "timestamp": datetime.now(),
            "risk_tolerance": risk_tolerance,
            "time_horizon": time_horizon
        }
        
        # Calculate risk metrics
        results["risk_metrics"] = await self._calculate_risk_metrics(symbol, time_horizon)
        
        # Perform stress tests
        results["stress_tests"] = await self._perform_stress_tests(symbol, portfolio_data)
        
        # Assess portfolio risk
        results["portfolio_risk"] = await self._assess_portfolio_risk(symbol, portfolio_data)
        
        # Calculate correlation analysis
        results["correlation_analysis"] = await self._calculate_correlation_analysis(symbol, portfolio_data)
        
        # Generate risk recommendations
        results["risk_recommendations"] = await self._generate_risk_recommendations(results)
        
        # Postprocess results
        final_results = await self.postprocess(results)
        
        logger.info(f"Risk assessment completed for {symbol}: {len(final_results)} risk components")
        
        return final_results
    
    async def _calculate_risk_metrics(self, symbol: str, time_horizon: str) -> RiskMetrics:
        """
        Calculate comprehensive risk metrics for the stock.
        
        Args:
            symbol: Stock symbol
            time_horizon: Analysis time horizon
            
        Returns:
            RiskMetrics: Risk assessment results
        """
        try:
            logger.info(f"Calculating risk metrics for {symbol}")
            
            # Get historical data
            stock = yf.Ticker(symbol)
            hist = stock.history(period=time_horizon)
            
            if hist.empty:
                raise ValueError(f"No historical data available for {symbol}")
            
            # Calculate returns
            returns = hist['Close'].pct_change().dropna()
            
            # Calculate volatility
            volatility = self._calculate_volatility(returns)
            
            # Calculate VaR at different confidence levels
            var_95 = self._calculate_var(returns, confidence_level=0.95)
            var_99 = self._calculate_var(returns, confidence_level=0.99)
            
            # Calculate Sharpe ratio
            sharpe_ratio = self._calculate_sharpe_ratio(returns)
            
            # Calculate maximum drawdown
            max_drawdown = self._calculate_max_drawdown(hist['Close'])
            
            # Determine risk level
            risk_level = self._determine_risk_level(volatility, var_95, max_drawdown)
            
            return RiskMetrics(
                var_95=var_95,
                var_99=var_99,
                volatility=volatility,
                sharpe_ratio=sharpe_ratio,
                max_drawdown=max_drawdown,
                risk_level=risk_level
            )
            
        except Exception as e:
            logger.error(f"Error calculating risk metrics for {symbol}: {str(e)}")
            return RiskMetrics(risk_level=RiskLevel.HIGH)
    
    async def _perform_stress_tests(self, symbol: str, portfolio_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Perform stress testing scenarios.
        
        Args:
            symbol: Stock symbol
            portfolio_data: Portfolio holdings data
            
        Returns:
            Dict[str, Any]: Stress test results
        """
        try:
            logger.info(f"Performing stress tests for {symbol}")
            
            # Get historical data for stress testing
            stock = yf.Ticker(symbol)
            hist = stock.history(period="2y")  # Use 2 years for stress testing
            
            if hist.empty:
                raise ValueError(f"No historical data available for stress testing {symbol}")
            
            returns = hist['Close'].pct_change().dropna()
            
            stress_scenarios = {
                "market_crash": self._stress_test_market_crash(returns, portfolio_data),
                "interest_rate_shock": self._stress_test_interest_rate_shock(returns, portfolio_data),
                "volatility_spike": self._stress_test_volatility_spike(returns, portfolio_data),
                "correlation_breakdown": self._stress_test_correlation_breakdown(returns, portfolio_data),
                "liquidity_crisis": self._stress_test_liquidity_crisis(returns, portfolio_data)
            }
            
            return {
                "scenarios": stress_scenarios,
                "worst_case_loss": min([scenario["portfolio_loss"] for scenario in stress_scenarios.values()]),
                "average_loss": np.mean([scenario["portfolio_loss"] for scenario in stress_scenarios.values()]),
                "timestamp": datetime.now()
            }
            
        except Exception as e:
            logger.error(f"Error performing stress tests for {symbol}: {str(e)}")
            return {}
    
    async def _assess_portfolio_risk(self, symbol: str, portfolio_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Assess portfolio-specific risk factors.
        
        Args:
            symbol: Stock symbol
            portfolio_data: Portfolio holdings data
            
        Returns:
            Dict[str, Any]: Portfolio risk assessment
        """
        try:
            logger.info(f"Assessing portfolio risk for {symbol}")
            
            portfolio_risk = {
                "concentration_risk": self._calculate_concentration_risk(symbol, portfolio_data),
                "sector_risk": self._calculate_sector_risk(symbol, portfolio_data),
                "geographic_risk": self._calculate_geographic_risk(symbol, portfolio_data),
                "liquidity_risk": self._calculate_liquidity_risk(symbol, portfolio_data),
                "currency_risk": self._calculate_currency_risk(symbol, portfolio_data),
                "overall_portfolio_risk": "medium"  # Default value
            }
            
            # Calculate overall portfolio risk score
            risk_scores = [
                portfolio_risk["concentration_risk"]["score"],
                portfolio_risk["sector_risk"]["score"],
                portfolio_risk["geographic_risk"]["score"],
                portfolio_risk["liquidity_risk"]["score"],
                portfolio_risk["currency_risk"]["score"]
            ]
            
            avg_risk_score = np.mean([score for score in risk_scores if score is not None])
            
            if avg_risk_score > 0.7:
                portfolio_risk["overall_portfolio_risk"] = "high"
            elif avg_risk_score < 0.3:
                portfolio_risk["overall_portfolio_risk"] = "low"
            else:
                portfolio_risk["overall_portfolio_risk"] = "medium"
            
            return portfolio_risk
            
        except Exception as e:
            logger.error(f"Error assessing portfolio risk for {symbol}: {str(e)}")
            return {"overall_portfolio_risk": "high"}
    
    async def _calculate_correlation_analysis(self, symbol: str, portfolio_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate correlation analysis with portfolio holdings.
        
        Args:
            symbol: Stock symbol
            portfolio_data: Portfolio holdings data
            
        Returns:
            Dict[str, Any]: Correlation analysis results
        """
        try:
            logger.info(f"Calculating correlation analysis for {symbol}")
            
            # Get correlation data for portfolio holdings
            portfolio_symbols = portfolio_data.get("holdings", {}).keys()
            
            if not portfolio_symbols:
                return {"average_correlation": 0.0, "high_correlation_pairs": []}
            
            # Get historical data for all symbols
            correlation_data = {}
            for sym in [symbol] + list(portfolio_symbols):
                try:
                    stock = yf.Ticker(sym)
                    hist = stock.history(period="1y")
                    if not hist.empty:
                        correlation_data[sym] = hist['Close'].pct_change().dropna()
                except Exception:
                    continue
            
            if len(correlation_data) < 2:
                return {"average_correlation": 0.0, "high_correlation_pairs": []}
            
            # Calculate correlation matrix
            df = pd.DataFrame(correlation_data)
            correlation_matrix = df.corr()
            
            # Calculate average correlation with target symbol
            target_correlations = correlation_matrix[symbol].drop(symbol)
            avg_correlation = target_correlations.mean()
            
            # Find high correlation pairs
            high_correlation_pairs = []
            for sym in portfolio_symbols:
                if sym in correlation_matrix.index and symbol in correlation_matrix.columns:
                    corr = correlation_matrix.loc[sym, symbol]
                    if abs(corr) > 0.7:
                        high_correlation_pairs.append({
                            "symbol1": symbol,
                            "symbol2": sym,
                            "correlation": corr
                        })
            
            return {
                "average_correlation": avg_correlation,
                "high_correlation_pairs": high_correlation_pairs,
                "correlation_matrix": correlation_matrix.to_dict()
            }
            
        except Exception as e:
            logger.error(f"Error calculating correlation analysis for {symbol}: {str(e)}")
            return {"average_correlation": 0.0, "high_correlation_pairs": []}
    
    async def _generate_risk_recommendations(self, risk_results: Dict[str, Any]) -> List[str]:
        """
        Generate risk management recommendations.
        
        Args:
            risk_results: Results from all risk assessments
            
        Returns:
            List[str]: Risk management recommendations
        """
        try:
            logger.info("Generating risk management recommendations")
            
            recommendations = []
            
            # Risk metrics recommendations
            if "risk_metrics" in risk_results:
                risk_metrics = risk_results["risk_metrics"]
                
                if risk_metrics.risk_level == RiskLevel.HIGH:
                    recommendations.append("High risk detected - consider reducing position size")
                    recommendations.append("Implement strict stop-loss orders")
                
                if risk_metrics.volatility and risk_metrics.volatility > 0.3:
                    recommendations.append("High volatility detected - consider hedging strategies")
                
                if risk_metrics.max_drawdown and risk_metrics.max_drawdown > 0.2:
                    recommendations.append("Large historical drawdown - ensure adequate risk tolerance")
            
            # Stress test recommendations
            if "stress_tests" in risk_results:
                stress_tests = risk_results["stress_tests"]
                
                if "worst_case_loss" in stress_tests:
                    worst_loss = stress_tests["worst_case_loss"]
                    if worst_loss < -0.15:
                        recommendations.append("Stress tests show significant downside risk - consider diversification")
            
            # Portfolio risk recommendations
            if "portfolio_risk" in risk_results:
                portfolio_risk = risk_results["portfolio_risk"]
                
                if portfolio_risk.get("overall_portfolio_risk") == "high":
                    recommendations.append("High portfolio risk - consider rebalancing")
                
                if portfolio_risk.get("concentration_risk", {}).get("score", 0) > 0.7:
                    recommendations.append("High concentration risk - diversify holdings")
            
            # Correlation recommendations
            if "correlation_analysis" in risk_results:
                correlation_analysis = risk_results["correlation_analysis"]
                
                if correlation_analysis.get("average_correlation", 0) > 0.7:
                    recommendations.append("High correlation with portfolio - consider alternative investments")
                
                high_corr_pairs = correlation_analysis.get("high_correlation_pairs", [])
                if len(high_corr_pairs) > 2:
                    recommendations.append("Multiple high correlations detected - review portfolio diversification")
            
            # General risk management recommendations
            recommendations.append("Regularly review and rebalance your portfolio")
            recommendations.append("Consider using stop-loss orders to limit downside")
            recommendations.append("Maintain adequate cash reserves for opportunities")
            recommendations.append("Diversify across different asset classes and sectors")
            
            return recommendations[:5]  # Limit to top 5 recommendations
            
        except Exception as e:
            logger.error(f"Error generating risk recommendations: {str(e)}")
            return ["Unable to generate specific risk recommendations at this time"]
    
    def _calculate_volatility(self, returns: pd.Series) -> float:
        """Calculate annualized volatility."""
        try:
            return float(returns.std() * np.sqrt(252))
        except Exception:
            return 0.0
    
    def _calculate_var(self, returns: pd.Series, confidence_level: float = 0.95) -> float:
        """Calculate Value at Risk."""
        try:
            return float(np.percentile(returns, (1 - confidence_level) * 100))
        except Exception:
            return 0.0
    
    def _calculate_sharpe_ratio(self, returns: pd.Series, risk_free_rate: float = 0.02) -> float:
        """Calculate Sharpe ratio."""
        try:
            excess_returns = returns - risk_free_rate / 252
            return float(excess_returns.mean() / returns.std() * np.sqrt(252))
        except Exception:
            return 0.0
    
    def _calculate_max_drawdown(self, prices: pd.Series) -> float:
        """Calculate maximum drawdown."""
        try:
            cumulative = (1 + prices.pct_change()).cumprod()
            running_max = cumulative.expanding().max()
            drawdown = (cumulative - running_max) / running_max
            return float(drawdown.min())
        except Exception:
            return 0.0
    
    def _determine_risk_level(self, volatility: float, var_95: float, max_drawdown: float) -> RiskLevel:
        """Determine overall risk level."""
        try:
            risk_score = 0
            
            # Volatility component
            if volatility > 0.4:
                risk_score += 3
            elif volatility > 0.25:
                risk_score += 2
            elif volatility > 0.15:
                risk_score += 1
            
            # VaR component
            if var_95 < -0.05:
                risk_score += 3
            elif var_95 < -0.03:
                risk_score += 2
            elif var_95 < -0.02:
                risk_score += 1
            
            # Drawdown component
            if max_drawdown < -0.3:
                risk_score += 3
            elif max_drawdown < -0.2:
                risk_score += 2
            elif max_drawdown < -0.1:
                risk_score += 1
            
            # Determine risk level
            if risk_score >= 7:
                return RiskLevel.VERY_HIGH
            elif risk_score >= 5:
                return RiskLevel.HIGH
            elif risk_score >= 3:
                return RiskLevel.MEDIUM
            else:
                return RiskLevel.LOW
                
        except Exception:
            return RiskLevel.MEDIUM
    
    def _stress_test_market_crash(self, returns: pd.Series, portfolio_data: Dict[str, Any]) -> Dict[str, Any]:
        """Stress test for market crash scenario."""
        try:
            # Simulate market crash (30% decline)
            crash_return = -0.30
            portfolio_loss = crash_return * portfolio_data.get("weight", 0.1)
            
            return {
                "scenario": "Market Crash (-30%)",
                "portfolio_loss": portfolio_loss,
                "probability": 0.05,  # 5% probability
                "severity": "high"
            }
        except Exception:
            return {"scenario": "Market Crash", "portfolio_loss": -0.1, "probability": 0.05, "severity": "high"}
    
    def _stress_test_interest_rate_shock(self, returns: pd.Series, portfolio_data: Dict[str, Any]) -> Dict[str, Any]:
        """Stress test for interest rate shock scenario."""
        try:
            # Simulate interest rate shock impact
            rate_shock_return = -0.15
            portfolio_loss = rate_shock_return * portfolio_data.get("weight", 0.1)
            
            return {
                "scenario": "Interest Rate Shock (+200bps)",
                "portfolio_loss": portfolio_loss,
                "probability": 0.10,  # 10% probability
                "severity": "medium"
            }
        except Exception:
            return {"scenario": "Interest Rate Shock", "portfolio_loss": -0.05, "probability": 0.10, "severity": "medium"}
    
    def _stress_test_volatility_spike(self, returns: pd.Series, portfolio_data: Dict[str, Any]) -> Dict[str, Any]:
        """Stress test for volatility spike scenario."""
        try:
            # Simulate volatility spike impact
            vol_spike_return = -0.10
            portfolio_loss = vol_spike_return * portfolio_data.get("weight", 0.1)
            
            return {
                "scenario": "Volatility Spike (VIX +50%)",
                "portfolio_loss": portfolio_loss,
                "probability": 0.15,  # 15% probability
                "severity": "medium"
            }
        except Exception:
            return {"scenario": "Volatility Spike", "portfolio_loss": -0.05, "probability": 0.15, "severity": "medium"}
    
    def _stress_test_correlation_breakdown(self, returns: pd.Series, portfolio_data: Dict[str, Any]) -> Dict[str, Any]:
        """Stress test for correlation breakdown scenario."""
        try:
            # Simulate correlation breakdown impact
            correlation_return = -0.08
            portfolio_loss = correlation_return * portfolio_data.get("weight", 0.1)
            
            return {
                "scenario": "Correlation Breakdown",
                "portfolio_loss": portfolio_loss,
                "probability": 0.20,  # 20% probability
                "severity": "low"
            }
        except Exception:
            return {"scenario": "Correlation Breakdown", "portfolio_loss": -0.03, "probability": 0.20, "severity": "low"}
    
    def _stress_test_liquidity_crisis(self, returns: pd.Series, portfolio_data: Dict[str, Any]) -> Dict[str, Any]:
        """Stress test for liquidity crisis scenario."""
        try:
            # Simulate liquidity crisis impact
            liquidity_return = -0.20
            portfolio_loss = liquidity_return * portfolio_data.get("weight", 0.1)
            
            return {
                "scenario": "Liquidity Crisis",
                "portfolio_loss": portfolio_loss,
                "probability": 0.03,  # 3% probability
                "severity": "high"
            }
        except Exception:
            return {"scenario": "Liquidity Crisis", "portfolio_loss": -0.08, "probability": 0.03, "severity": "high"}
    
    def _calculate_concentration_risk(self, symbol: str, portfolio_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate concentration risk."""
        try:
            weight = portfolio_data.get("holdings", {}).get(symbol, 0)
            
            if weight > 0.2:
                score = 0.9
                level = "high"
            elif weight > 0.1:
                score = 0.6
                level = "medium"
            else:
                score = 0.3
                level = "low"
            
            return {
                "score": score,
                "level": level,
                "weight": weight,
                "recommendation": "Consider reducing position size" if score > 0.7 else "Acceptable concentration"
            }
        except Exception:
            return {"score": 0.5, "level": "medium", "weight": 0.05, "recommendation": "Unable to assess"}
    
    def _calculate_sector_risk(self, symbol: str, portfolio_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate sector concentration risk."""
        try:
            # This would typically involve sector classification
            # For now, return a placeholder
            return {
                "score": 0.4,
                "level": "medium",
                "sector": "Technology",  # Placeholder
                "recommendation": "Consider sector diversification"
            }
        except Exception:
            return {"score": 0.5, "level": "medium", "sector": "Unknown", "recommendation": "Unable to assess"}
    
    def _calculate_geographic_risk(self, symbol: str, portfolio_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate geographic concentration risk."""
        try:
            # This would typically involve geographic classification
            # For now, return a placeholder
            return {
                "score": 0.3,
                "level": "low",
                "region": "North America",  # Placeholder
                "recommendation": "Geographic diversification looks good"
            }
        except Exception:
            return {"score": 0.5, "level": "medium", "region": "Unknown", "recommendation": "Unable to assess"}
    
    def _calculate_liquidity_risk(self, symbol: str, portfolio_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate liquidity risk."""
        try:
            # This would typically involve volume analysis
            # For now, return a placeholder
            return {
                "score": 0.2,
                "level": "low",
                "avg_volume": 1000000,  # Placeholder
                "recommendation": "Good liquidity profile"
            }
        except Exception:
            return {"score": 0.5, "level": "medium", "avg_volume": 0, "recommendation": "Unable to assess"}
    
    def _calculate_currency_risk(self, symbol: str, portfolio_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate currency risk."""
        try:
            # This would typically involve currency exposure analysis
            # For now, return a placeholder
            return {
                "score": 0.1,
                "level": "low",
                "currency": "USD",  # Placeholder
                "recommendation": "Minimal currency risk"
            }
        except Exception:
            return {"score": 0.5, "level": "medium", "currency": "Unknown", "recommendation": "Unable to assess"}
    
    async def validate_input(self, **kwargs) -> bool:
        """
        Validate input parameters for the Risk Agent.
        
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
        kwargs.setdefault("risk_tolerance", "medium")
        kwargs.setdefault("time_horizon", "1y")
        kwargs.setdefault("portfolio_data", {"holdings": {}, "weight": 0.1})
        
        return kwargs
    
    async def postprocess(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Postprocess risk assessment results.
        
        Args:
            result: Raw risk assessment results
            
        Returns:
            Dict[str, Any]: Processed results
        """
        # Add metadata
        result["risk_agent_version"] = "1.0.0"
        result["risk_methods"] = ["VaR", "Stress Testing", "Portfolio Risk", "Correlation Analysis"]
        result["processing_time"] = self.execution_time
        
        # Add risk summary
        if "risk_metrics" in result:
            risk_metrics = result["risk_metrics"]
            result["risk_summary"] = {
                "overall_risk_level": risk_metrics.risk_level,
                "volatility": risk_metrics.volatility,
                "max_drawdown": risk_metrics.max_drawdown,
                "sharpe_ratio": risk_metrics.sharpe_ratio
            }
        
        return result


# Export the agent
__all__ = ["RiskAgent"] 