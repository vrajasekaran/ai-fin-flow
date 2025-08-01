"""
Comprehensive tests for FinFlow AI Agents.

This module contains detailed tests for all agents to ensure
proper functionality, error handling, and edge cases.
"""

import asyncio
import pytest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime

from agents.analysis_agent import AnalysisAgent
from agents.research_agent import ResearchAgent
from agents.risk_agent import RiskAgent
from agents.report_agent import ReportAgent
from agents.compliance_agent import ComplianceAgent
from agents.base_agent import BaseAgent
from core.models import AnalysisRequest, AnalysisType, AgentStatus


class TestAnalysisAgent:
    """Test cases for AnalysisAgent."""
    
    @pytest.fixture
    def agent(self):
        """Create an AnalysisAgent instance for testing."""
        return AnalysisAgent()
    
    @pytest.fixture
    def sample_data(self):
        """Create sample research data."""
        return {
            "symbol": "AAPL",
            "financial_data": {
                "price": 150.0,
                "change": 2.5,
                "change_percent": 1.67,
                "volume": 1000000,
                "market_cap": 2500000000000
            },
            "fundamental_data": {
                "pe_ratio": 25.5,
                "debt_to_equity": 0.8,
                "return_on_equity": 0.15
            }
        }
    
    def test_agent_initialization(self, agent):
        """Test AnalysisAgent initialization."""
        assert agent.name == "AnalysisAgent"
        assert agent.description == "Performs quantitative analysis and generates financial insights"
        assert agent.status == AgentStatus.IDLE
        assert agent.agent_id is not None
    
    @pytest.mark.asyncio
    async def test_technical_analysis(self, agent):
        """Test technical analysis functionality."""
        with patch('yfinance.Ticker') as mock_ticker:
            # Mock yfinance data
            mock_stock = Mock()
            mock_hist = Mock()
            mock_hist.empty = False
            mock_hist.__getitem__.return_value = Mock()
            mock_hist['Close'] = Mock()
            mock_hist['Close'].iloc = [-1]
            mock_hist['Close'].iloc[-1] = 150.0
            mock_stock.history.return_value = mock_hist
            mock_ticker.return_value = mock_stock
            
            result = await agent._perform_technical_analysis("AAPL", "1y")
            
            assert result is not None
            # Add more specific assertions based on expected technical indicators
    
    @pytest.mark.asyncio
    async def test_fundamental_analysis(self, agent):
        """Test fundamental analysis functionality."""
        with patch('yfinance.Ticker') as mock_ticker:
            # Mock yfinance info
            mock_stock = Mock()
            mock_stock.info = {
                'totalCurrentAssets': 1000000,
                'totalCurrentLiabilities': 500000,
                'totalDebt': 2000000,
                'totalEquity': 5000000,
                'netIncomeToCommon': 1000000,
                'totalAssets': 10000000,
                'totalRevenue': 5000000,
                'inventory': 200000
            }
            mock_ticker.return_value = mock_stock
            
            result = await agent._perform_fundamental_analysis("AAPL", {})
            
            assert result is not None
            # Add more specific assertions for financial ratios
    
    @pytest.mark.asyncio
    async def test_trend_analysis(self, agent):
        """Test trend analysis functionality."""
        with patch('yfinance.Ticker') as mock_ticker:
            # Mock yfinance data
            mock_stock = Mock()
            mock_hist = Mock()
            mock_hist.empty = False
            mock_hist.__getitem__.return_value = Mock()
            mock_hist['Close'] = Mock()
            mock_hist['Close'].iloc = [-1]
            mock_hist['Close'].iloc[-1] = 150.0
            mock_stock.history.return_value = mock_hist
            mock_ticker.return_value = mock_stock
            
            result = await agent._perform_trend_analysis("AAPL", "1y")
            
            assert result is not None
            assert "trend_direction" in result
            assert "trend_strength" in result
            assert "volatility" in result
    
    @pytest.mark.asyncio
    async def test_recommendations_generation(self, agent):
        """Test investment recommendations generation."""
        analysis_results = {
            "technical_analysis": {
                "rsi": 75.0,
                "moving_averages": {"MA50": 145.0, "MA200": 140.0}
            },
            "fundamental_analysis": {
                "pe_ratio": 30.0,
                "debt_to_equity": 1.2
            },
            "trend_analysis": {
                "trend_direction": "upward"
            },
            "current_price": 150.0
        }
        
        recommendations = await agent._generate_recommendations(analysis_results)
        
        assert isinstance(recommendations, list)
        assert len(recommendations) > 0
        assert all(isinstance(rec, str) for rec in recommendations)
    
    def test_rsi_calculation(self, agent):
        """Test RSI calculation."""
        import pandas as pd
        import numpy as np
        
        # Create sample price data
        prices = pd.Series([100, 101, 102, 103, 104, 105, 106, 107, 108, 109, 110])
        
        rsi = agent._calculate_rsi(prices)
        
        assert rsi is not None
        assert 0 <= rsi <= 100
    
    def test_macd_calculation(self, agent):
        """Test MACD calculation."""
        import pandas as pd
        
        # Create sample price data
        prices = pd.Series([100, 101, 102, 103, 104, 105, 106, 107, 108, 109, 110])
        
        macd = agent._calculate_macd(prices)
        
        assert macd is not None
        assert "macd_line" in macd
        assert "signal_line" in macd
        assert "histogram" in macd
    
    @pytest.mark.asyncio
    async def test_input_validation(self, agent):
        """Test input validation."""
        # Valid input
        assert await agent.validate_input(symbol="AAPL", research_data={"data": "test"})
        
        # Invalid symbol
        assert not await agent.validate_input(symbol="", research_data={"data": "test"})
        assert not await agent.validate_input(symbol="A" * 15, research_data={"data": "test"})
        
        # Invalid research data
        assert not await agent.validate_input(symbol="AAPL", research_data={})
    
    @pytest.mark.asyncio
    async def test_preprocessing(self, agent):
        """Test input preprocessing."""
        result = await agent.preprocess(
            symbol="aapl",
            research_data={"data": "test"},
            analysis_type="technical",
            timeframe="6m"
        )
        
        assert result["symbol"] == "AAPL"
        assert result["analysis_type"] == "technical"
        assert result["timeframe"] == "6m"
    
    @pytest.mark.asyncio
    async def test_postprocessing(self, agent):
        """Test result postprocessing."""
        result = {
            "symbol": "AAPL",
            "technical_analysis": {"rsi": 65.0},
            "fundamental_analysis": {"pe_ratio": 25.0}
        }
        
        processed = await agent.postprocess(result)
        
        assert "analysis_agent_version" in processed
        assert "analysis_methods" in processed
        assert "processing_time" in processed
        assert "technical_confidence" in processed
        assert "fundamental_confidence" in processed


class TestResearchAgent:
    """Test cases for ResearchAgent."""
    
    @pytest.fixture
    def agent(self):
        """Create a ResearchAgent instance for testing."""
        return ResearchAgent()
    
    def test_agent_initialization(self, agent):
        """Test ResearchAgent initialization."""
        assert agent.name == "ResearchAgent"
        assert agent.status == AgentStatus.IDLE
        assert agent.agent_id is not None
    
    @pytest.mark.asyncio
    async def test_financial_data_retrieval(self, agent):
        """Test financial data retrieval."""
        with patch('yfinance.Ticker') as mock_ticker:
            # Mock yfinance data
            mock_stock = Mock()
            mock_stock.info = {
                'regularMarketPrice': 150.0,
                'regularMarketChange': 2.5,
                'regularMarketChangePercent': 1.67,
                'volume': 1000000,
                'marketCap': 2500000000000,
                'trailingPE': 25.5,
                'dividendYield': 0.02,
                'beta': 1.2
            }
            mock_ticker.return_value = mock_stock
            
            result = await agent._get_financial_data("AAPL")
            
            assert result is not None
            assert "price" in result
            assert "change" in result
            assert "change_percent" in result
    
    @pytest.mark.asyncio
    async def test_fundamental_data_retrieval(self, agent):
        """Test fundamental data retrieval."""
        with patch('yfinance.Ticker') as mock_ticker:
            # Mock yfinance data
            mock_stock = Mock()
            mock_stock.info = {
                'trailingPE': 25.5,
                'priceToBook': 5.2,
                'debtToEquity': 0.8,
                'returnOnEquity': 0.15,
                'returnOnAssets': 0.10,
                'profitMargins': 0.20,
                'quickRatio': 1.5
            }
            mock_ticker.return_value = mock_stock
            
            result = await agent._get_fundamental_data("AAPL")
            
            assert result is not None
            assert "pe_ratio" in result
            assert "debt_to_equity" in result
            assert "return_on_equity" in result
    
    @pytest.mark.asyncio
    async def test_earnings_data_retrieval(self, agent):
        """Test earnings data retrieval."""
        with patch('yfinance.Ticker') as mock_ticker:
            # Mock yfinance earnings data
            mock_stock = Mock()
            mock_earnings = Mock()
            mock_earnings.to_dict.return_value = {
                'Earnings Date': ['2024-01-25'],
                'EPS Estimate': [2.50],
                'EPS Actual': [2.75],
                'Revenue Estimate': [1000000000],
                'Revenue Actual': [1100000000]
            }
            mock_stock.earnings = mock_earnings
            mock_ticker.return_value = mock_stock
            
            result = await agent._get_earnings_data("AAPL")
            
            assert result is not None
            # Add specific assertions for earnings data


class TestRiskAgent:
    """Test cases for RiskAgent."""
    
    @pytest.fixture
    def agent(self):
        """Create a RiskAgent instance for testing."""
        return RiskAgent()
    
    def test_agent_initialization(self, agent):
        """Test RiskAgent initialization."""
        assert agent.name == "RiskAgent"
        assert agent.status == AgentStatus.IDLE
        assert agent.agent_id is not None
    
    @pytest.mark.asyncio
    async def test_volatility_calculation(self, agent):
        """Test volatility calculation."""
        import pandas as pd
        import numpy as np
        
        # Create sample price data
        prices = pd.Series([100, 101, 102, 103, 104, 105, 106, 107, 108, 109, 110])
        
        volatility = agent._calculate_volatility(prices)
        
        assert volatility >= 0
        assert isinstance(volatility, float)
    
    @pytest.mark.asyncio
    async def test_var_calculation(self, agent):
        """Test Value at Risk calculation."""
        import pandas as pd
        import numpy as np
        
        # Create sample returns data
        returns = pd.Series([0.01, -0.02, 0.015, -0.01, 0.02, -0.015, 0.01, -0.02, 0.015, -0.01])
        
        var_95 = agent._calculate_var(returns, confidence_level=0.95)
        var_99 = agent._calculate_var(returns, confidence_level=0.99)
        
        assert var_95 is not None
        assert var_99 is not None
        assert var_99 <= var_95  # 99% VaR should be more extreme than 95% VaR
    
    @pytest.mark.asyncio
    async def test_sharpe_ratio_calculation(self, agent):
        """Test Sharpe ratio calculation."""
        import pandas as pd
        import numpy as np
        
        # Create sample returns data
        returns = pd.Series([0.01, -0.02, 0.015, -0.01, 0.02, -0.015, 0.01, -0.02, 0.015, -0.01])
        
        sharpe = agent._calculate_sharpe_ratio(returns, risk_free_rate=0.02)
        
        assert sharpe is not None
        assert isinstance(sharpe, float)
    
    @pytest.mark.asyncio
    async def test_max_drawdown_calculation(self, agent):
        """Test maximum drawdown calculation."""
        import pandas as pd
        
        # Create sample price data
        prices = pd.Series([100, 95, 105, 90, 110, 85, 115, 80, 120])
        
        max_dd = agent._calculate_max_drawdown(prices)
        
        assert max_dd is not None
        assert max_dd <= 0  # Drawdown should be negative
        assert isinstance(max_dd, float)


class TestReportAgent:
    """Test cases for ReportAgent."""
    
    @pytest.fixture
    def agent(self):
        """Create a ReportAgent instance for testing."""
        return ReportAgent()
    
    def test_agent_initialization(self, agent):
        """Test ReportAgent initialization."""
        assert agent.name == "ReportAgent"
        assert agent.status == AgentStatus.IDLE
        assert agent.agent_id is not None
    
    @pytest.mark.asyncio
    async def test_executive_summary_generation(self, agent):
        """Test executive summary generation."""
        research_data = {
            "symbol": "AAPL",
            "financial_data": {
                "price": 150.0,
                "change_percent": 1.67,
                "market_cap": 2500000000000
            }
        }
        
        analysis_data = {
            "technical_analysis": {"rsi": 65.0},
            "fundamental_analysis": {"pe_ratio": 25.0},
            "recommendations": ["Buy AAPL"]
        }
        
        summary = await agent._generate_executive_summary(research_data, analysis_data)
        
        assert summary is not None
        assert isinstance(summary, str)
        assert len(summary) > 0
    
    @pytest.mark.asyncio
    async def test_recommendations_formatting(self, agent):
        """Test recommendations formatting."""
        recommendations = [
            "Strong buy recommendation based on technical indicators",
            "Fundamental analysis shows undervaluation",
            "Risk assessment indicates moderate risk"
        ]
        
        formatted = await agent._format_recommendations(recommendations)
        
        assert formatted is not None
        assert isinstance(formatted, list)
        assert len(formatted) == len(recommendations)


class TestComplianceAgent:
    """Test cases for ComplianceAgent."""
    
    @pytest.fixture
    def agent(self):
        """Create a ComplianceAgent instance for testing."""
        return ComplianceAgent()
    
    def test_agent_initialization(self, agent):
        """Test ComplianceAgent initialization."""
        assert agent.name == "ComplianceAgent"
        assert agent.status == AgentStatus.IDLE
        assert agent.agent_id is not None
    
    @pytest.mark.asyncio
    async def test_bias_detection(self, agent):
        """Test bias detection functionality."""
        analysis_data = {
            "recommendations": ["Buy AAPL", "Strong buy recommendation"],
            "technical_analysis": {"rsi": 65.0},
            "fundamental_analysis": {"pe_ratio": 25.0}
        }
        
        bias_result = await agent._detect_bias(analysis_data)
        
        assert bias_result is not None
        assert "bias_detected" in bias_result
        assert "bias_score" in bias_result
        assert isinstance(bias_result["bias_detected"], bool)
        assert 0 <= bias_result["bias_score"] <= 1
    
    @pytest.mark.asyncio
    async def test_fairness_assessment(self, agent):
        """Test fairness assessment."""
        analysis_data = {
            "recommendations": ["Buy AAPL"],
            "risk_metrics": {"risk_level": "medium"}
        }
        
        fairness_result = await agent._assess_fairness(analysis_data)
        
        assert fairness_result is not None
        assert "fairness_metrics" in fairness_result
        assert isinstance(fairness_result["fairness_metrics"], dict)
    
    @pytest.mark.asyncio
    async def test_regulatory_compliance(self, agent):
        """Test regulatory compliance check."""
        analysis_data = {
            "symbol": "AAPL",
            "recommendations": ["Buy AAPL"],
            "risk_metrics": {"risk_level": "medium"}
        }
        
        compliance_result = await agent._check_regulatory_compliance(analysis_data)
        
        assert compliance_result is not None
        assert "regulatory_compliance" in compliance_result
        assert isinstance(compliance_result["regulatory_compliance"], bool)


class TestBaseAgent:
    """Test cases for BaseAgent."""
    
    @pytest.fixture
    def agent(self):
        """Create a BaseAgent instance for testing."""
        class TestAgent(BaseAgent):
            async def process(self, **kwargs):
                return {"test": "data"}
        
        return TestAgent("TestAgent", "Test agent for testing")
    
    def test_agent_initialization(self, agent):
        """Test BaseAgent initialization."""
        assert agent.name == "TestAgent"
        assert agent.description == "Test agent for testing"
        assert agent.status == AgentStatus.IDLE
        assert agent.agent_id is not None
        assert agent.error_count == 0
    
    @pytest.mark.asyncio
    async def test_agent_execution(self, agent):
        """Test agent execution."""
        result = await agent.execute(test_param="value")
        
        assert result.agent_name == "TestAgent"
        assert result.status == AgentStatus.COMPLETED
        assert result.data == {"test": "data"}
        assert result.execution_time is not None
    
    @pytest.mark.asyncio
    async def test_agent_error_handling(self, agent):
        """Test agent error handling."""
        # Create an agent that raises an exception
        class ErrorAgent(BaseAgent):
            async def process(self, **kwargs):
                raise ValueError("Test error")
        
        error_agent = ErrorAgent("ErrorAgent", "Agent that raises errors")
        
        result = await error_agent.execute()
        
        assert result.agent_name == "ErrorAgent"
        assert result.status == AgentStatus.FAILED
        assert result.error is not None
        assert "Test error" in result.error
    
    def test_agent_status(self, agent):
        """Test agent status retrieval."""
        status = agent.get_status()
        
        assert status["agent_id"] == agent.agent_id
        assert status["name"] == agent.name
        assert status["status"] == agent.status
        assert status["error_count"] == agent.error_count
    
    def test_agent_reset(self, agent):
        """Test agent reset functionality."""
        # Set some state
        agent.status = AgentStatus.RUNNING
        agent.error_count = 2
        agent.execution_time = 10.0
        
        # Reset
        agent.reset()
        
        assert agent.status == AgentStatus.IDLE
        assert agent.error_count == 0
        assert agent.execution_time is None


if __name__ == "__main__":
    pytest.main([__file__]) 