"""
Main workflow orchestrator for FinFlow AI Agents.

This module coordinates all agents and manages the multi-agent financial analysis process,
providing a unified interface for comprehensive financial analysis.
"""

import asyncio
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

from loguru import logger

from agents.analysis_agent import AnalysisAgent
from agents.base_agent import BaseAgent
from agents.compliance_agent import ComplianceAgent
from agents.report_agent import ReportAgent
from agents.research_agent import ResearchAgent
from agents.risk_agent import RiskAgent
from config.settings import settings
from core.models import AnalysisRequest, AnalysisReport, WorkflowStatus


class FinancialAnalysisWorkflow:
    """
    Main workflow orchestrator for multi-agent financial analysis.
    
    This class coordinates all agents in the FinFlow AI system:
    - ResearchAgent: Gathers financial data
    - AnalysisAgent: Performs quantitative analysis
    - RiskAgent: Assesses portfolio risks
    - ReportAgent: Generates comprehensive reports
    - ComplianceAgent: Ensures regulatory compliance
    """
    
    def __init__(self):
        """Initialize the financial analysis workflow."""
        self.workflow_id = str(uuid.uuid4())
        self.status = "idle"
        self.current_step = 0
        self.total_steps = 5  # Number of agents
        self.progress = 0.0
        self.estimated_completion = None
        self.agent_statuses = {}
        
        # Initialize agents
        self.research_agent = ResearchAgent()
        self.analysis_agent = AnalysisAgent()
        self.risk_agent = RiskAgent()
        self.report_agent = ReportAgent()
        self.compliance_agent = ComplianceAgent()
        
        # Agent execution order
        self.agents = [
            ("ResearchAgent", self.research_agent),
            ("AnalysisAgent", self.analysis_agent),
            ("RiskAgent", self.risk_agent),
            ("ReportAgent", self.report_agent),
            ("ComplianceAgent", self.compliance_agent)
        ]
        
        logger.info(f"FinancialAnalysisWorkflow initialized with ID: {self.workflow_id}")
    
    async def analyze(self, request: AnalysisRequest) -> AnalysisReport:
        """
        Perform comprehensive financial analysis using all agents.
        
        Args:
            request: Analysis request with parameters
            
        Returns:
            AnalysisReport: Comprehensive analysis report
        """
        try:
            logger.info(f"Starting comprehensive analysis for {request.symbol}")
            
            # Initialize workflow
            self.status = "running"
            self.current_step = 0
            self.progress = 0.0
            self.estimated_completion = datetime.now()
            self.agent_statuses = {agent_name: "idle" for agent_name, _ in self.agents}
            
            # Execute agents in sequence
            research_data = await self._execute_research_agent(request)
            self._update_progress(1)
            
            analysis_data = await self._execute_analysis_agent(request, research_data)
            self._update_progress(2)
            
            risk_data = await self._execute_risk_agent(request, research_data, analysis_data)
            self._update_progress(3)
            
            report_data = await self._execute_report_agent(request, research_data, analysis_data, risk_data)
            self._update_progress(4)
            
            compliance_data = await self._execute_compliance_agent(request, research_data, analysis_data, risk_data, report_data)
            self._update_progress(5)
            
            # Create comprehensive report
            final_report = await self._create_comprehensive_report(
                request, research_data, analysis_data, risk_data, report_data, compliance_data
            )
            
            # Mark workflow as completed
            self.status = "completed"
            self.progress = 100.0
            self.estimated_completion = datetime.now()
            
            logger.info(f"Analysis completed successfully for {request.symbol}")
            
            return final_report
            
        except Exception as e:
            logger.error(f"Error in analysis workflow for {request.symbol}: {str(e)}")
            self.status = "failed"
            raise
    
    async def _execute_research_agent(self, request: AnalysisRequest) -> Dict[str, Any]:
        """Execute the Research Agent."""
        try:
            logger.info(f"Executing ResearchAgent for {request.symbol}")
            self.agent_statuses["ResearchAgent"] = "running"
            
            result = await self.research_agent.execute(
                symbol=request.symbol,
                timeframe=request.timeframe,
                include_sec_data=request.include_fundamental_analysis,
                include_earnings=request.include_fundamental_analysis
            )
            
            if result.status.value == "completed":
                self.agent_statuses["ResearchAgent"] = "completed"
                logger.info(f"ResearchAgent completed for {request.symbol}")
                return result.data
            else:
                self.agent_statuses["ResearchAgent"] = "failed"
                raise Exception(f"ResearchAgent failed: {result.error}")
                
        except Exception as e:
            logger.error(f"Error executing ResearchAgent for {request.symbol}: {str(e)}")
            self.agent_statuses["ResearchAgent"] = "failed"
            raise
    
    async def _execute_analysis_agent(self, request: AnalysisRequest, research_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the Analysis Agent."""
        try:
            logger.info(f"Executing AnalysisAgent for {request.symbol}")
            self.agent_statuses["AnalysisAgent"] = "running"
            
            result = await self.analysis_agent.execute(
                symbol=request.symbol,
                research_data=research_data,
                analysis_type=request.analysis_type.value,
                timeframe=request.timeframe,
                include_technical_analysis=request.include_technical_analysis,
                include_fundamental_analysis=request.include_fundamental_analysis
            )
            
            if result.status.value == "completed":
                self.agent_statuses["AnalysisAgent"] = "completed"
                logger.info(f"AnalysisAgent completed for {request.symbol}")
                return result.data
            else:
                self.agent_statuses["AnalysisAgent"] = "failed"
                raise Exception(f"AnalysisAgent failed: {result.error}")
                
        except Exception as e:
            logger.error(f"Error executing AnalysisAgent for {request.symbol}: {str(e)}")
            self.agent_statuses["AnalysisAgent"] = "failed"
            raise
    
    async def _execute_risk_agent(self, request: AnalysisRequest, research_data: Dict[str, Any], 
                                 analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the Risk Agent."""
        try:
            logger.info(f"Executing RiskAgent for {request.symbol}")
            self.agent_statuses["RiskAgent"] = "running"
            
            result = await self.risk_agent.execute(
                symbol=request.symbol,
                research_data=research_data,
                analysis_data=analysis_data,
                include_risk_assessment=request.include_risk_assessment,
                timeframe=request.timeframe
            )
            
            if result.status.value == "completed":
                self.agent_statuses["RiskAgent"] = "completed"
                logger.info(f"RiskAgent completed for {request.symbol}")
                return result.data
            else:
                self.agent_statuses["RiskAgent"] = "failed"
                raise Exception(f"RiskAgent failed: {result.error}")
                
        except Exception as e:
            logger.error(f"Error executing RiskAgent for {request.symbol}: {str(e)}")
            self.agent_statuses["RiskAgent"] = "failed"
            raise
    
    async def _execute_report_agent(self, request: AnalysisRequest, research_data: Dict[str, Any], 
                                  analysis_data: Dict[str, Any], risk_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the Report Agent."""
        try:
            logger.info(f"Executing ReportAgent for {request.symbol}")
            self.agent_statuses["ReportAgent"] = "running"
            
            result = await self.report_agent.execute(
                symbol=request.symbol,
                research_data=research_data,
                analysis_data=analysis_data,
                risk_data=risk_data,
                report_type="comprehensive",
                audience="executive"
            )
            
            if result.status.value == "completed":
                self.agent_statuses["ReportAgent"] = "completed"
                logger.info(f"ReportAgent completed for {request.symbol}")
                return result.data
            else:
                self.agent_statuses["ReportAgent"] = "failed"
                raise Exception(f"ReportAgent failed: {result.error}")
                
        except Exception as e:
            logger.error(f"Error executing ReportAgent for {request.symbol}: {str(e)}")
            self.agent_statuses["ReportAgent"] = "failed"
            raise
    
    async def _execute_compliance_agent(self, request: AnalysisRequest, research_data: Dict[str, Any], 
                                      analysis_data: Dict[str, Any], risk_data: Dict[str, Any], 
                                      report_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the Compliance Agent."""
        try:
            logger.info(f"Executing ComplianceAgent for {request.symbol}")
            self.agent_statuses["ComplianceAgent"] = "running"
            
            result = await self.compliance_agent.execute(
                symbol=request.symbol,
                research_data=research_data,
                analysis_data=analysis_data,
                risk_data=risk_data,
                report_data=report_data,
                compliance_level="standard",
                regulatory_framework="SEC"
            )
            
            if result.status.value == "completed":
                self.agent_statuses["ComplianceAgent"] = "completed"
                logger.info(f"ComplianceAgent completed for {request.symbol}")
                return result.data
            else:
                self.agent_statuses["ComplianceAgent"] = "failed"
                raise Exception(f"ComplianceAgent failed: {result.error}")
                
        except Exception as e:
            logger.error(f"Error executing ComplianceAgent for {request.symbol}: {str(e)}")
            self.agent_statuses["ComplianceAgent"] = "failed"
            raise
    
    async def _create_comprehensive_report(self, request: AnalysisRequest, research_data: Dict[str, Any], 
                                         analysis_data: Dict[str, Any], risk_data: Dict[str, Any], 
                                         report_data: Dict[str, Any], compliance_data: Dict[str, Any]) -> AnalysisReport:
        """Create comprehensive analysis report."""
        try:
            logger.info(f"Creating comprehensive report for {request.symbol}")
            
            # Extract data from all agents
            financial_data = research_data.get("financial_data", {})
            technical_indicators = analysis_data.get("technical_analysis", {})
            risk_metrics = risk_data.get("risk_metrics", {})
            financial_ratios = analysis_data.get("fundamental_analysis", {})
            recommendations = report_data.get("recommendations", [])
            summary = report_data.get("executive_summary", "No summary available")
            
            # Create report ID
            report_id = f"{request.symbol}_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            # Create comprehensive report
            comprehensive_report = AnalysisReport(
                report_id=report_id,
                symbol=request.symbol,
                financial_data=financial_data,
                technical_indicators=technical_indicators,
                risk_metrics=risk_metrics,
                financial_ratios=financial_ratios,
                recommendations=recommendations,
                summary=summary,
                generated_at=datetime.now(),
                agent_results=[
                    {"agent": "ResearchAgent", "status": "completed", "data": research_data},
                    {"agent": "AnalysisAgent", "status": "completed", "data": analysis_data},
                    {"agent": "RiskAgent", "status": "completed", "data": risk_data},
                    {"agent": "ReportAgent", "status": "completed", "data": report_data},
                    {"agent": "ComplianceAgent", "status": "completed", "data": compliance_data}
                ]
            )
            
            logger.info(f"Comprehensive report created for {request.symbol}")
            return comprehensive_report
            
        except Exception as e:
            logger.error(f"Error creating comprehensive report for {request.symbol}: {str(e)}")
            raise
    
    def _update_progress(self, step: int):
        """Update workflow progress."""
        self.current_step = step
        self.progress = (step / self.total_steps) * 100.0
        logger.info(f"Workflow progress: {self.progress:.1f}% (Step {step}/{self.total_steps})")
    
    def get_status(self) -> WorkflowStatus:
        """Get current workflow status."""
        return WorkflowStatus(
            workflow_id=self.workflow_id,
            status=self.status,
            current_step=self.current_step,
            total_steps=self.total_steps,
            progress=self.progress,
            estimated_completion=self.estimated_completion,
            agent_statuses=self.agent_statuses
        )
    
    def reset(self):
        """Reset workflow state."""
        self.status = "idle"
        self.current_step = 0
        self.progress = 0.0
        self.estimated_completion = None
        self.agent_statuses = {agent_name: "idle" for agent_name, _ in self.agents}
        
        # Reset all agents
        for _, agent in self.agents:
            agent.reset()
        
        logger.info("Workflow reset completed")
    
    async def quick_analysis(self, symbol: str) -> Dict[str, Any]:
        """
        Perform quick analysis using only Research and Analysis agents.
        
        Args:
            symbol: Stock symbol to analyze
            
        Returns:
            Dict[str, Any]: Quick analysis results
        """
        try:
            logger.info(f"Starting quick analysis for {symbol}")
            
            # Create analysis request
            request = AnalysisRequest(
                symbol=symbol,
                analysis_type="quick",
                include_risk_assessment=False,
                include_technical_analysis=True,
                include_fundamental_analysis=True
            )
            
            # Execute only research and analysis agents
            research_data = await self._execute_research_agent(request)
            analysis_data = await self._execute_analysis_agent(request, research_data)
            
            # Combine results
            quick_results = {
                "symbol": symbol,
                "timestamp": datetime.now(),
                "research_data": research_data,
                "analysis_data": analysis_data,
                "summary": f"Quick analysis completed for {symbol}"
            }
            
            logger.info(f"Quick analysis completed for {symbol}")
            return quick_results
            
        except Exception as e:
            logger.error(f"Error in quick analysis for {symbol}: {str(e)}")
            raise
    
    async def risk_only_analysis(self, symbol: str, portfolio_data: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Perform risk-only analysis using Research and Risk agents.
        
        Args:
            symbol: Stock symbol to analyze
            portfolio_data: Portfolio holdings data
            
        Returns:
            Dict[str, Any]: Risk analysis results
        """
        try:
            logger.info(f"Starting risk-only analysis for {symbol}")
            
            # Create analysis request
            request = AnalysisRequest(
                symbol=symbol,
                analysis_type="risk",
                include_risk_assessment=True,
                include_technical_analysis=False,
                include_fundamental_analysis=False
            )
            
            # Execute research and risk agents
            research_data = await self._execute_research_agent(request)
            risk_data = await self._execute_risk_agent(request, research_data, {})
            
            # Combine results
            risk_results = {
                "symbol": symbol,
                "timestamp": datetime.now(),
                "research_data": research_data,
                "risk_data": risk_data,
                "portfolio_data": portfolio_data,
                "summary": f"Risk analysis completed for {symbol}"
            }
            
            logger.info(f"Risk-only analysis completed for {symbol}")
            return risk_results
            
        except Exception as e:
            logger.error(f"Error in risk-only analysis for {symbol}: {str(e)}")
            raise
    
    async def technical_analysis(self, symbol: str) -> Dict[str, Any]:
        """
        Perform technical analysis using Research and Analysis agents.
        
        Args:
            symbol: Stock symbol to analyze
            
        Returns:
            Dict[str, Any]: Technical analysis results
        """
        try:
            logger.info(f"Starting technical analysis for {symbol}")
            
            # Create analysis request
            request = AnalysisRequest(
                symbol=symbol,
                analysis_type="technical",
                include_risk_assessment=False,
                include_technical_analysis=True,
                include_fundamental_analysis=False
            )
            
            # Execute research and analysis agents
            research_data = await self._execute_research_agent(request)
            analysis_data = await self._execute_analysis_agent(request, research_data)
            
            # Extract technical analysis
            technical_results = {
                "symbol": symbol,
                "timestamp": datetime.now(),
                "research_data": research_data,
                "technical_analysis": analysis_data.get("technical_analysis", {}),
                "trend_analysis": analysis_data.get("trend_analysis", {}),
                "summary": f"Technical analysis completed for {symbol}"
            }
            
            logger.info(f"Technical analysis completed for {symbol}")
            return technical_results
            
        except Exception as e:
            logger.error(f"Error in technical analysis for {symbol}: {str(e)}")
            raise


# Export the workflow
__all__ = ["FinancialAnalysisWorkflow"] 