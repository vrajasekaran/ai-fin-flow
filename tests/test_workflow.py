"""
Tests for FinFlow AI Agents workflow.

This module contains basic tests to ensure the multi-agent system
functions correctly and produces expected results.
"""

import asyncio
import pytest
from unittest.mock import Mock, patch

from core.models import AnalysisRequest, AnalysisType
from core.workflow import FinancialAnalysisWorkflow


class TestFinancialAnalysisWorkflow:
    """Test cases for the FinancialAnalysisWorkflow."""
    
    @pytest.fixture
    def workflow(self):
        """Create a workflow instance for testing."""
        return FinancialAnalysisWorkflow()
    
    @pytest.fixture
    def sample_request(self):
        """Create a sample analysis request."""
        return AnalysisRequest(
            symbol="AAPL",
            analysis_type=AnalysisType.COMPREHENSIVE,
            include_risk_assessment=True,
            include_technical_analysis=True,
            include_fundamental_analysis=True,
            timeframe="1y"
        )
    
    def test_workflow_initialization(self, workflow):
        """Test workflow initialization."""
        assert workflow.workflow_id is not None
        assert workflow.status == "idle"
        assert workflow.current_step == 0
        assert workflow.total_steps == 5
        assert workflow.progress == 0.0
        assert len(workflow.agents) == 5
    
    def test_workflow_status(self, workflow):
        """Test workflow status retrieval."""
        status = workflow.get_status()
        assert status.workflow_id == workflow.workflow_id
        assert status.status == workflow.status
        assert status.current_step == workflow.current_step
        assert status.total_steps == workflow.total_steps
        assert status.progress == workflow.progress
    
    def test_workflow_reset(self, workflow):
        """Test workflow reset functionality."""
        # Set some state
        workflow.status = "running"
        workflow.current_step = 3
        workflow.progress = 60.0
        
        # Reset
        workflow.reset()
        
        assert workflow.status == "idle"
        assert workflow.current_step == 0
        assert workflow.progress == 0.0
    
    @pytest.mark.asyncio
    async def test_quick_analysis(self, workflow):
        """Test quick analysis functionality."""
        with patch('agents.research_agent.ResearchAgent.execute') as mock_research, \
             patch('agents.analysis_agent.AnalysisAgent.execute') as mock_analysis:
            
            # Mock successful responses
            mock_research.return_value.status.value = "completed"
            mock_research.return_value.data = {"symbol": "AAPL", "financial_data": {"price": 150.0}}
            
            mock_analysis.return_value.status.value = "completed"
            mock_analysis.return_value.data = {"recommendations": ["Buy AAPL"]}
            
            # Run quick analysis
            result = await workflow.quick_analysis("AAPL")
            
            assert result["symbol"] == "AAPL"
            assert "research_data" in result
            assert "analysis_data" in result
            assert "summary" in result
    
    @pytest.mark.asyncio
    async def test_risk_analysis(self, workflow):
        """Test risk analysis functionality."""
        with patch('agents.research_agent.ResearchAgent.execute') as mock_research, \
             patch('agents.risk_agent.RiskAgent.execute') as mock_risk:
            
            # Mock successful responses
            mock_research.return_value.status.value = "completed"
            mock_research.return_value.data = {"symbol": "AAPL", "financial_data": {"price": 150.0}}
            
            mock_risk.return_value.status.value = "completed"
            mock_risk.return_value.data = {"risk_metrics": {"risk_level": "medium"}}
            
            # Run risk analysis
            result = await workflow.risk_only_analysis("AAPL")
            
            assert result["symbol"] == "AAPL"
            assert "research_data" in result
            assert "risk_data" in result
            assert "summary" in result
    
    @pytest.mark.asyncio
    async def test_technical_analysis(self, workflow):
        """Test technical analysis functionality."""
        with patch('agents.research_agent.ResearchAgent.execute') as mock_research, \
             patch('agents.analysis_agent.AnalysisAgent.execute') as mock_analysis:
            
            # Mock successful responses
            mock_research.return_value.status.value = "completed"
            mock_research.return_value.data = {"symbol": "AAPL", "financial_data": {"price": 150.0}}
            
            mock_analysis.return_value.status.value = "completed"
            mock_analysis.return_value.data = {"technical_analysis": {"rsi": 65.0}}
            
            # Run technical analysis
            result = await workflow.technical_analysis("AAPL")
            
            assert result["symbol"] == "AAPL"
            assert "research_data" in result
            assert "technical_analysis" in result
            assert "trend_analysis" in result
            assert "summary" in result
    
    def test_agent_initialization(self, workflow):
        """Test that all agents are properly initialized."""
        agent_names = [name for name, _ in workflow.agents]
        expected_agents = ["ResearchAgent", "AnalysisAgent", "RiskAgent", "ReportAgent", "ComplianceAgent"]
        
        assert agent_names == expected_agents
        
        # Check that all agents are instances of BaseAgent
        for name, agent in workflow.agents:
            assert hasattr(agent, 'name')
            assert hasattr(agent, 'status')
            assert agent.name == name
    
    def test_progress_update(self, workflow):
        """Test progress update functionality."""
        workflow._update_progress(1)
        assert workflow.current_step == 1
        assert workflow.progress == 20.0  # 1/5 * 100
        
        workflow._update_progress(3)
        assert workflow.current_step == 3
        assert workflow.progress == 60.0  # 3/5 * 100
        
        workflow._update_progress(5)
        assert workflow.current_step == 5
        assert workflow.progress == 100.0  # 5/5 * 100


class TestAnalysisRequest:
    """Test cases for AnalysisRequest model."""
    
    def test_analysis_request_creation(self):
        """Test AnalysisRequest creation."""
        request = AnalysisRequest(
            symbol="AAPL",
            analysis_type=AnalysisType.COMPREHENSIVE,
            include_risk_assessment=True,
            include_technical_analysis=True,
            include_fundamental_analysis=True,
            timeframe="1y"
        )
        
        assert request.symbol == "AAPL"
        assert request.analysis_type == AnalysisType.COMPREHENSIVE
        assert request.include_risk_assessment is True
        assert request.include_technical_analysis is True
        assert request.include_fundamental_analysis is True
        assert request.timeframe == "1y"
    
    def test_symbol_validation(self):
        """Test symbol validation."""
        # Valid symbol
        request = AnalysisRequest(
            symbol="AAPL",
            analysis_type=AnalysisType.COMPREHENSIVE
        )
        assert request.symbol == "AAPL"
        
        # Test symbol normalization (uppercase)
        request = AnalysisRequest(
            symbol="aapl",
            analysis_type=AnalysisType.COMPREHENSIVE
        )
        assert request.symbol == "AAPL"
    
    def test_default_values(self):
        """Test default values for AnalysisRequest."""
        request = AnalysisRequest(
            symbol="AAPL",
            analysis_type=AnalysisType.COMPREHENSIVE
        )
        
        assert request.include_risk_assessment is True
        assert request.include_technical_analysis is True
        assert request.include_fundamental_analysis is True
        assert request.timeframe == "1y"
        assert request.custom_parameters is None


class TestAgentIntegration:
    """Test cases for agent integration."""
    
    @pytest.mark.asyncio
    async def test_research_agent_basic(self):
        """Test basic ResearchAgent functionality."""
        from agents.research_agent import ResearchAgent
        
        agent = ResearchAgent()
        assert agent.name == "ResearchAgent"
        assert agent.status.value == "idle"
        
        # Test agent reset
        agent.reset()
        assert agent.status.value == "idle"
        assert agent.error_count == 0
    
    @pytest.mark.asyncio
    async def test_analysis_agent_basic(self):
        """Test basic AnalysisAgent functionality."""
        from agents.analysis_agent import AnalysisAgent
        
        agent = AnalysisAgent()
        assert agent.name == "AnalysisAgent"
        assert agent.status.value == "idle"
        
        # Test agent reset
        agent.reset()
        assert agent.status.value == "idle"
        assert agent.error_count == 0
    
    @pytest.mark.asyncio
    async def test_risk_agent_basic(self):
        """Test basic RiskAgent functionality."""
        from agents.risk_agent import RiskAgent
        
        agent = RiskAgent()
        assert agent.name == "RiskAgent"
        assert agent.status.value == "idle"
        
        # Test agent reset
        agent.reset()
        assert agent.status.value == "idle"
        assert agent.error_count == 0
    
    @pytest.mark.asyncio
    async def test_report_agent_basic(self):
        """Test basic ReportAgent functionality."""
        from agents.report_agent import ReportAgent
        
        agent = ReportAgent()
        assert agent.name == "ReportAgent"
        assert agent.status.value == "idle"
        
        # Test agent reset
        agent.reset()
        assert agent.status.value == "idle"
        assert agent.error_count == 0
    
    @pytest.mark.asyncio
    async def test_compliance_agent_basic(self):
        """Test basic ComplianceAgent functionality."""
        from agents.compliance_agent import ComplianceAgent
        
        agent = ComplianceAgent()
        assert agent.name == "ComplianceAgent"
        assert agent.status.value == "idle"
        
        # Test agent reset
        agent.reset()
        assert agent.status.value == "idle"
        assert agent.error_count == 0


if __name__ == "__main__":
    pytest.main([__file__]) 