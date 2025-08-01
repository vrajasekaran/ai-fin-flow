"""
Report Agent for FinFlow AI Agents.

This agent generates executive summaries, creates comprehensive reports,
and formats data for stakeholders with clear insights and recommendations.
"""

import asyncio
from datetime import datetime
from typing import Any, Dict, List, Optional

from loguru import logger

from agents.base_agent import BaseAgent
from core.models import AnalysisReport, FinancialData


class ReportAgent(BaseAgent):
    """
    Report Agent for generating comprehensive financial analysis reports.
    
    This agent:
    - Generates executive summaries
    - Creates detailed analysis reports
    - Formats data for different stakeholders
    - Provides actionable insights
    - Creates visualizations and charts
    """
    
    def __init__(self):
        """Initialize the Report Agent."""
        super().__init__(
            name="ReportAgent",
            description="Generates comprehensive financial analysis reports and summaries"
        )
        
        logger.info("ReportAgent initialized successfully")
    
    async def process(self, **kwargs) -> Dict[str, Any]:
        """
        Main processing logic for the Report Agent.
        
        Args:
            symbol: Stock symbol analyzed
            research_data: Data from ResearchAgent
            analysis_data: Data from AnalysisAgent
            risk_data: Data from RiskAgent
            report_type: Type of report to generate
            audience: Target audience for the report
            
        Returns:
            Dict[str, Any]: Comprehensive report with insights and recommendations
        """
        symbol = kwargs.get("symbol", "").upper()
        research_data = kwargs.get("research_data", {})
        analysis_data = kwargs.get("analysis_data", {})
        risk_data = kwargs.get("risk_data", {})
        report_type = kwargs.get("report_type", "comprehensive")
        audience = kwargs.get("audience", "executive")
        
        logger.info(f"Generating {report_type} report for {symbol} (audience: {audience})")
        
        # Validate input
        if not await self.validate_input(symbol=symbol, research_data=research_data):
            raise ValueError(f"Invalid input for report generation: {symbol}")
        
        # Preprocess parameters
        processed_params = await self.preprocess(
            symbol=symbol,
            research_data=research_data,
            analysis_data=analysis_data,
            risk_data=risk_data,
            report_type=report_type,
            audience=audience
        )
        
        # Generate report components
        results = {
            "symbol": symbol,
            "timestamp": datetime.now(),
            "report_type": report_type,
            "audience": audience
        }
        
        # Generate executive summary
        results["executive_summary"] = await self._generate_executive_summary(
            symbol, research_data, analysis_data, risk_data, audience
        )
        
        # Generate detailed analysis
        results["detailed_analysis"] = await self._generate_detailed_analysis(
            symbol, research_data, analysis_data, risk_data
        )
        
        # Generate recommendations
        results["recommendations"] = await self._generate_recommendations(
            symbol, research_data, analysis_data, risk_data, audience
        )
        
        # Generate risk assessment
        results["risk_assessment"] = await self._generate_risk_assessment(
            symbol, risk_data, audience
        )
        
        # Generate market outlook
        results["market_outlook"] = await self._generate_market_outlook(
            symbol, research_data, analysis_data
        )
        
        # Generate technical analysis summary
        results["technical_summary"] = await self._generate_technical_summary(
            symbol, analysis_data
        )
        
        # Generate fundamental analysis summary
        results["fundamental_summary"] = await self._generate_fundamental_summary(
            symbol, analysis_data
        )
        
        # Create comprehensive report
        results["comprehensive_report"] = await self._create_comprehensive_report(results)
        
        # Postprocess results
        final_results = await self.postprocess(results)
        
        logger.info(f"Report generation completed for {symbol}: {len(final_results)} report components")
        
        return final_results
    
    async def _generate_executive_summary(self, symbol: str, research_data: Dict[str, Any], 
                                        analysis_data: Dict[str, Any], risk_data: Dict[str, Any], 
                                        audience: str) -> str:
        """
        Generate executive summary for the analysis.
        
        Args:
            symbol: Stock symbol
            research_data: Research data
            analysis_data: Analysis data
            risk_data: Risk data
            audience: Target audience
            
        Returns:
            str: Executive summary
        """
        try:
            logger.info(f"Generating executive summary for {symbol}")
            
            # Extract key data points
            financial_data = research_data.get("financial_data", {})
            current_price = financial_data.get("price", 0)
            price_change = financial_data.get("change_percent", 0)
            
            # Get risk level
            risk_level = "Medium"
            if "risk_metrics" in risk_data:
                risk_metrics = risk_data["risk_metrics"]
                risk_level = risk_metrics.get("risk_level", "Medium").value.upper()
            
            # Get key recommendations
            recommendations = analysis_data.get("recommendations", [])
            top_recommendation = recommendations[0] if recommendations else "Consider position based on risk tolerance"
            
            # Generate summary based on audience
            if audience == "executive":
                summary = f"""
EXECUTIVE SUMMARY - {symbol}

Current Status:
• Current Price: ${current_price:.2f} ({price_change:+.2f}%)
• Risk Level: {risk_level}
• Market Cap: ${financial_data.get('market_cap', 0):,.0f}

Key Insights:
• {top_recommendation}
• Volatility: {risk_data.get('risk_metrics', {}).get('volatility', 0):.1%} annually
• Sharpe Ratio: {risk_data.get('risk_metrics', {}).get('sharpe_ratio', 0):.2f}

Recommendation: {'BUY' if price_change > 0 else 'HOLD' if price_change > -5 else 'SELL'}
                """
            else:
                summary = f"""
INVESTMENT SUMMARY - {symbol}

Overview:
{symbol} is currently trading at ${current_price:.2f}, showing a {price_change:+.2f}% change. 
The stock has a {risk_level.lower()} risk profile with annual volatility of 
{risk_data.get('risk_metrics', {}).get('volatility', 0):.1%}.

Key Recommendation: {top_recommendation}

Risk Assessment: {risk_level} risk level based on volatility and market conditions.
                """
            
            return summary.strip()
            
        except Exception as e:
            logger.error(f"Error generating executive summary for {symbol}: {str(e)}")
            return f"Unable to generate executive summary for {symbol} at this time."
    
    async def _generate_detailed_analysis(self, symbol: str, research_data: Dict[str, Any], 
                                        analysis_data: Dict[str, Any], risk_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate detailed analysis section.
        
        Args:
            symbol: Stock symbol
            research_data: Research data
            analysis_data: Analysis data
            risk_data: Risk data
            
        Returns:
            Dict[str, Any]: Detailed analysis
        """
        try:
            logger.info(f"Generating detailed analysis for {symbol}")
            
            detailed_analysis = {
                "financial_overview": self._create_financial_overview(symbol, research_data),
                "technical_analysis": self._create_technical_analysis(symbol, analysis_data),
                "fundamental_analysis": self._create_fundamental_analysis(symbol, analysis_data),
                "risk_analysis": self._create_risk_analysis(symbol, risk_data),
                "market_positioning": self._create_market_positioning(symbol, research_data)
            }
            
            return detailed_analysis
            
        except Exception as e:
            logger.error(f"Error generating detailed analysis for {symbol}: {str(e)}")
            return {}
    
    async def _generate_recommendations(self, symbol: str, research_data: Dict[str, Any], 
                                      analysis_data: Dict[str, Any], risk_data: Dict[str, Any], 
                                      audience: str) -> List[Dict[str, Any]]:
        """
        Generate actionable recommendations.
        
        Args:
            symbol: Stock symbol
            research_data: Research data
            analysis_data: Analysis data
            risk_data: Risk data
            audience: Target audience
            
        Returns:
            List[Dict[str, Any]]: Recommendations with priorities
        """
        try:
            logger.info(f"Generating recommendations for {symbol}")
            
            recommendations = []
            
            # Get existing recommendations
            analysis_recs = analysis_data.get("recommendations", [])
            risk_recs = risk_data.get("risk_recommendations", [])
            
            # Combine and prioritize recommendations
            all_recs = analysis_recs + risk_recs
            
            for i, rec in enumerate(all_recs[:5]):  # Top 5 recommendations
                priority = "High" if i < 2 else "Medium" if i < 4 else "Low"
                
                recommendations.append({
                    "recommendation": rec,
                    "priority": priority,
                    "category": "Analysis" if rec in analysis_recs else "Risk Management",
                    "actionable": True
                })
            
            # Add audience-specific recommendations
            if audience == "executive":
                recommendations.append({
                    "recommendation": "Schedule quarterly portfolio review",
                    "priority": "Medium",
                    "category": "Portfolio Management",
                    "actionable": True
                })
            else:
                recommendations.append({
                    "recommendation": "Consider dollar-cost averaging for position building",
                    "priority": "Medium",
                    "category": "Investment Strategy",
                    "actionable": True
                })
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Error generating recommendations for {symbol}: {str(e)}")
            return [{"recommendation": "Unable to generate specific recommendations", "priority": "Medium", "category": "General", "actionable": False}]
    
    async def _generate_risk_assessment(self, symbol: str, risk_data: Dict[str, Any], 
                                      audience: str) -> Dict[str, Any]:
        """
        Generate risk assessment section.
        
        Args:
            symbol: Stock symbol
            risk_data: Risk data
            audience: Target audience
            
        Returns:
            Dict[str, Any]: Risk assessment
        """
        try:
            logger.info(f"Generating risk assessment for {symbol}")
            
            risk_metrics = risk_data.get("risk_metrics", {})
            stress_tests = risk_data.get("stress_tests", {})
            portfolio_risk = risk_data.get("portfolio_risk", {})
            
            risk_assessment = {
                "overall_risk_level": risk_metrics.get("risk_level", "Medium"),
                "key_risk_factors": [
                    f"Volatility: {risk_metrics.get('volatility', 0):.1%}",
                    f"VaR (95%): {risk_metrics.get('var_95', 0):.1%}",
                    f"Max Drawdown: {risk_metrics.get('max_drawdown', 0):.1%}",
                    f"Sharpe Ratio: {risk_metrics.get('sharpe_ratio', 0):.2f}"
                ],
                "stress_test_results": stress_tests.get("scenarios", {}),
                "portfolio_risk_factors": portfolio_risk,
                "risk_mitigation_strategies": [
                    "Implement stop-loss orders",
                    "Consider position sizing based on risk tolerance",
                    "Diversify across sectors and asset classes",
                    "Regular portfolio rebalancing"
                ]
            }
            
            return risk_assessment
            
        except Exception as e:
            logger.error(f"Error generating risk assessment for {symbol}: {str(e)}")
            return {"overall_risk_level": "Medium", "key_risk_factors": ["Unable to assess"], "risk_mitigation_strategies": ["Consult with financial advisor"]}
    
    async def _generate_market_outlook(self, symbol: str, research_data: Dict[str, Any], 
                                     analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate market outlook section.
        
        Args:
            symbol: Stock symbol
            research_data: Research data
            analysis_data: Analysis data
            
        Returns:
            Dict[str, Any]: Market outlook
        """
        try:
            logger.info(f"Generating market outlook for {symbol}")
            
            # Extract trend analysis
            trend_analysis = analysis_data.get("trend_analysis", {})
            
            market_outlook = {
                "trend_direction": trend_analysis.get("trend_direction", "neutral"),
                "trend_strength": trend_analysis.get("trend_strength", 0),
                "support_levels": trend_analysis.get("support_levels", []),
                "resistance_levels": trend_analysis.get("resistance_levels", []),
                "breakout_points": trend_analysis.get("breakout_points", []),
                "market_sentiment": research_data.get("market_sentiment", {}),
                "economic_indicators": research_data.get("economic_indicators", {}),
                "outlook_summary": self._create_outlook_summary(symbol, trend_analysis)
            }
            
            return market_outlook
            
        except Exception as e:
            logger.error(f"Error generating market outlook for {symbol}: {str(e)}")
            return {"trend_direction": "neutral", "outlook_summary": "Unable to determine market outlook"}
    
    async def _generate_technical_summary(self, symbol: str, analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate technical analysis summary.
        
        Args:
            symbol: Stock symbol
            analysis_data: Analysis data
            
        Returns:
            Dict[str, Any]: Technical analysis summary
        """
        try:
            logger.info(f"Generating technical summary for {symbol}")
            
            technical_analysis = analysis_data.get("technical_analysis", {})
            
            technical_summary = {
                "rsi": technical_analysis.get("rsi"),
                "macd": technical_analysis.get("macd"),
                "moving_averages": technical_analysis.get("moving_averages"),
                "bollinger_bands": technical_analysis.get("bollinger_bands"),
                "support_resistance": technical_analysis.get("support_resistance"),
                "technical_signals": self._generate_technical_signals(technical_analysis)
            }
            
            return technical_summary
            
        except Exception as e:
            logger.error(f"Error generating technical summary for {symbol}: {str(e)}")
            return {"technical_signals": ["Unable to generate technical signals"]}
    
    async def _generate_fundamental_summary(self, symbol: str, analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate fundamental analysis summary.
        
        Args:
            symbol: Stock symbol
            analysis_data: Analysis data
            
        Returns:
            Dict[str, Any]: Fundamental analysis summary
        """
        try:
            logger.info(f"Generating fundamental summary for {symbol}")
            
            fundamental_analysis = analysis_data.get("fundamental_analysis", {})
            
            fundamental_summary = {
                "financial_ratios": fundamental_analysis,
                "ratio_analysis": self._analyze_financial_ratios(fundamental_analysis),
                "valuation_metrics": self._calculate_valuation_metrics(symbol, fundamental_analysis),
                "growth_metrics": self._calculate_growth_metrics(symbol, fundamental_analysis)
            }
            
            return fundamental_summary
            
        except Exception as e:
            logger.error(f"Error generating fundamental summary for {symbol}: {str(e)}")
            return {"ratio_analysis": "Unable to analyze financial ratios"}
    
    async def _create_comprehensive_report(self, report_components: Dict[str, Any]) -> AnalysisReport:
        """
        Create comprehensive analysis report.
        
        Args:
            report_components: All report components
            
        Returns:
            AnalysisReport: Comprehensive report
        """
        try:
            logger.info("Creating comprehensive report")
            
            symbol = report_components["symbol"]
            
            # Create report ID
            report_id = f"{symbol}_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            # Extract financial data
            financial_data = FinancialData(
                symbol=symbol,
                price=0,  # Will be filled from research data
                change=0,
                change_percent=0,
                volume=0,
                timestamp=datetime.now()
            )
            
            # Create comprehensive report
            comprehensive_report = AnalysisReport(
                report_id=report_id,
                symbol=symbol,
                financial_data=financial_data,
                technical_indicators=None,  # Will be filled from analysis data
                risk_metrics=None,  # Will be filled from risk data
                financial_ratios=None,  # Will be filled from analysis data
                recommendations=report_components.get("recommendations", []),
                summary=report_components.get("executive_summary", "No summary available"),
                generated_at=datetime.now(),
                agent_results=[]
            )
            
            return comprehensive_report
            
        except Exception as e:
            logger.error(f"Error creating comprehensive report: {str(e)}")
            raise
    
    def _create_financial_overview(self, symbol: str, research_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create financial overview section."""
        try:
            financial_data = research_data.get("financial_data", {})
            
            return {
                "current_price": financial_data.get("price", 0),
                "price_change": financial_data.get("change_percent", 0),
                "volume": financial_data.get("volume", 0),
                "market_cap": financial_data.get("market_cap", 0),
                "pe_ratio": financial_data.get("pe_ratio"),
                "dividend_yield": financial_data.get("dividend_yield"),
                "beta": financial_data.get("beta")
            }
        except Exception:
            return {}
    
    def _create_technical_analysis(self, symbol: str, analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create technical analysis section."""
        try:
            technical_analysis = analysis_data.get("technical_analysis", {})
            
            return {
                "rsi_status": "Overbought" if technical_analysis.get("rsi", 0) > 70 else "Oversold" if technical_analysis.get("rsi", 0) < 30 else "Neutral",
                "macd_signal": "Bullish" if technical_analysis.get("macd", {}).get("histogram", 0) > 0 else "Bearish",
                "moving_averages": technical_analysis.get("moving_averages", {}),
                "support_resistance": technical_analysis.get("support_resistance", {})
            }
        except Exception:
            return {}
    
    def _create_fundamental_analysis(self, symbol: str, analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create fundamental analysis section."""
        try:
            fundamental_analysis = analysis_data.get("fundamental_analysis", {})
            
            return {
                "current_ratio": fundamental_analysis.get("current_ratio"),
                "debt_to_equity": fundamental_analysis.get("debt_to_equity"),
                "return_on_equity": fundamental_analysis.get("return_on_equity"),
                "return_on_assets": fundamental_analysis.get("return_on_assets"),
                "profit_margin": fundamental_analysis.get("profit_margin"),
                "quick_ratio": fundamental_analysis.get("quick_ratio")
            }
        except Exception:
            return {}
    
    def _create_risk_analysis(self, symbol: str, risk_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create risk analysis section."""
        try:
            risk_metrics = risk_data.get("risk_metrics", {})
            
            return {
                "risk_level": risk_metrics.get("risk_level", "Medium"),
                "volatility": risk_metrics.get("volatility", 0),
                "var_95": risk_metrics.get("var_95", 0),
                "sharpe_ratio": risk_metrics.get("sharpe_ratio", 0),
                "max_drawdown": risk_metrics.get("max_drawdown", 0)
            }
        except Exception:
            return {}
    
    def _create_market_positioning(self, symbol: str, research_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create market positioning section."""
        try:
            market_sentiment = research_data.get("market_sentiment", {})
            
            return {
                "analyst_rating": market_sentiment.get("analyst_rating", 0),
                "analyst_count": market_sentiment.get("analyst_count", 0),
                "short_ratio": market_sentiment.get("short_ratio", 0),
                "institutional_ownership": market_sentiment.get("institutional_ownership", {})
            }
        except Exception:
            return {}
    
    def _create_outlook_summary(self, symbol: str, trend_analysis: Dict[str, Any]) -> str:
        """Create market outlook summary."""
        try:
            trend_direction = trend_analysis.get("trend_direction", "neutral")
            trend_strength = trend_analysis.get("trend_strength", 0)
            
            if trend_direction == "upward" and trend_strength > 0.7:
                return f"{symbol} shows strong upward momentum with high trend strength."
            elif trend_direction == "downward" and trend_strength > 0.7:
                return f"{symbol} shows strong downward momentum with high trend strength."
            elif trend_direction == "neutral":
                return f"{symbol} shows neutral trend direction with mixed signals."
            else:
                return f"{symbol} shows {trend_direction} trend with moderate strength."
        except Exception:
            return f"Unable to determine outlook for {symbol}."
    
    def _generate_technical_signals(self, technical_analysis: Dict[str, Any]) -> List[str]:
        """Generate technical trading signals."""
        try:
            signals = []
            
            rsi = technical_analysis.get("rsi")
            if rsi:
                if rsi > 70:
                    signals.append("RSI indicates overbought conditions")
                elif rsi < 30:
                    signals.append("RSI indicates oversold conditions")
            
            macd = technical_analysis.get("macd", {})
            if macd.get("histogram", 0) > 0:
                signals.append("MACD shows bullish momentum")
            elif macd.get("histogram", 0) < 0:
                signals.append("MACD shows bearish momentum")
            
            moving_averages = technical_analysis.get("moving_averages", {})
            if moving_averages:
                ma_50 = moving_averages.get("MA50", 0)
                ma_200 = moving_averages.get("MA200", 0)
                if ma_50 > ma_200:
                    signals.append("Golden cross pattern detected")
                elif ma_50 < ma_200:
                    signals.append("Death cross pattern detected")
            
            return signals
        except Exception:
            return ["Unable to generate technical signals"]
    
    def _analyze_financial_ratios(self, fundamental_analysis: Dict[str, Any]) -> Dict[str, str]:
        """Analyze financial ratios and provide insights."""
        try:
            analysis = {}
            
            current_ratio = fundamental_analysis.get("current_ratio")
            if current_ratio:
                if current_ratio > 2.0:
                    analysis["current_ratio"] = "Strong liquidity position"
                elif current_ratio < 1.0:
                    analysis["current_ratio"] = "Weak liquidity position"
                else:
                    analysis["current_ratio"] = "Adequate liquidity position"
            
            debt_to_equity = fundamental_analysis.get("debt_to_equity")
            if debt_to_equity:
                if debt_to_equity > 1.0:
                    analysis["debt_to_equity"] = "High leverage - financial risk"
                elif debt_to_equity < 0.5:
                    analysis["debt_to_equity"] = "Low leverage - strong financial position"
                else:
                    analysis["debt_to_equity"] = "Moderate leverage"
            
            return analysis
        except Exception:
            return {"analysis": "Unable to analyze financial ratios"}
    
    def _calculate_valuation_metrics(self, symbol: str, fundamental_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate additional valuation metrics."""
        try:
            # Placeholder for valuation metrics
            return {
                "price_to_book": None,
                "price_to_sales": None,
                "enterprise_value": None,
                "free_cash_flow_yield": None
            }
        except Exception:
            return {}
    
    def _calculate_growth_metrics(self, symbol: str, fundamental_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate growth metrics."""
        try:
            # Placeholder for growth metrics
            return {
                "revenue_growth": None,
                "earnings_growth": None,
                "asset_growth": None,
                "equity_growth": None
            }
        except Exception:
            return {}
    
    async def validate_input(self, **kwargs) -> bool:
        """
        Validate input parameters for the Report Agent.
        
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
        kwargs.setdefault("report_type", "comprehensive")
        kwargs.setdefault("audience", "executive")
        
        return kwargs
    
    async def postprocess(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Postprocess report generation results.
        
        Args:
            result: Raw report results
            
        Returns:
            Dict[str, Any]: Processed results
        """
        # Add metadata
        result["report_agent_version"] = "1.0.0"
        result["report_methods"] = ["Executive Summary", "Detailed Analysis", "Risk Assessment", "Market Outlook"]
        result["processing_time"] = self.execution_time
        
        # Add report metadata
        result["report_metadata"] = {
            "generated_at": datetime.now(),
            "symbol": result.get("symbol", ""),
            "report_type": result.get("report_type", "comprehensive"),
            "audience": result.get("audience", "executive"),
            "total_sections": len([k for k in result.keys() if k.endswith("_summary") or k.endswith("_analysis")])
        }
        
        return result


# Export the agent
__all__ = ["ReportAgent"] 