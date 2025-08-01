"""
Data models for FinFlow AI Agents.

This module defines all the Pydantic models used throughout the application
for data validation, serialization, and API responses.
"""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Union
from pydantic import BaseModel, Field, validator


class AnalysisType(str, Enum):
    """Types of financial analysis available."""
    COMPREHENSIVE = "comprehensive"
    TECHNICAL = "technical"
    FUNDAMENTAL = "fundamental"
    RISK = "risk"
    QUICK = "quick"


class AgentStatus(str, Enum):
    """Status of agent operations."""
    IDLE = "idle"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class RiskLevel(str, Enum):
    """Risk assessment levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    VERY_HIGH = "very_high"


class FinancialData(BaseModel):
    """
    Financial data structure for stock information.
    
    Attributes:
        symbol: Stock symbol
        price: Current stock price
        change: Price change
        change_percent: Percentage change
        volume: Trading volume
        market_cap: Market capitalization
        pe_ratio: Price-to-earnings ratio
        dividend_yield: Dividend yield
        beta: Beta coefficient
        timestamp: Data timestamp
    """
    symbol: str = Field(..., description="Stock symbol")
    price: float = Field(..., description="Current stock price")
    change: float = Field(..., description="Price change")
    change_percent: float = Field(..., description="Percentage change")
    volume: int = Field(..., description="Trading volume")
    market_cap: Optional[float] = Field(None, description="Market capitalization")
    pe_ratio: Optional[float] = Field(None, description="Price-to-earnings ratio")
    dividend_yield: Optional[float] = Field(None, description="Dividend yield")
    beta: Optional[float] = Field(None, description="Beta coefficient")
    timestamp: datetime = Field(default_factory=datetime.now, description="Data timestamp")


class TechnicalIndicators(BaseModel):
    """
    Technical analysis indicators.
    
    Attributes:
        rsi: Relative Strength Index
        macd: MACD indicator
        bollinger_bands: Bollinger Bands data
        moving_averages: Moving averages
        support_resistance: Support and resistance levels
    """
    rsi: Optional[float] = Field(None, description="Relative Strength Index")
    macd: Optional[Dict[str, float]] = Field(None, description="MACD indicator")
    bollinger_bands: Optional[Dict[str, List[float]]] = Field(None, description="Bollinger Bands")
    moving_averages: Optional[Dict[str, float]] = Field(None, description="Moving averages")
    support_resistance: Optional[Dict[str, float]] = Field(None, description="Support/resistance levels")


class RiskMetrics(BaseModel):
    """
    Risk assessment metrics.
    
    Attributes:
        var_95: 95% Value at Risk
        var_99: 99% Value at Risk
        volatility: Historical volatility
        sharpe_ratio: Sharpe ratio
        max_drawdown: Maximum drawdown
        risk_level: Overall risk level
    """
    var_95: Optional[float] = Field(None, description="95% Value at Risk")
    var_99: Optional[float] = Field(None, description="99% Value at Risk")
    volatility: Optional[float] = Field(None, description="Historical volatility")
    sharpe_ratio: Optional[float] = Field(None, description="Sharpe ratio")
    max_drawdown: Optional[float] = Field(None, description="Maximum drawdown")
    risk_level: RiskLevel = Field(..., description="Overall risk level")


class FinancialRatios(BaseModel):
    """
    Key financial ratios for fundamental analysis.
    
    Attributes:
        current_ratio: Current ratio
        debt_to_equity: Debt-to-equity ratio
        return_on_equity: Return on equity
        return_on_assets: Return on assets
        profit_margin: Profit margin
        quick_ratio: Quick ratio
    """
    current_ratio: Optional[float] = Field(None, description="Current ratio")
    debt_to_equity: Optional[float] = Field(None, description="Debt-to-equity ratio")
    return_on_equity: Optional[float] = Field(None, description="Return on equity")
    return_on_assets: Optional[float] = Field(None, description="Return on assets")
    profit_margin: Optional[float] = Field(None, description="Profit margin")
    quick_ratio: Optional[float] = Field(None, description="Quick ratio")


class AnalysisRequest(BaseModel):
    """
    Request model for financial analysis.
    
    Attributes:
        symbol: Stock symbol to analyze
        analysis_type: Type of analysis to perform
        include_risk_assessment: Whether to include risk assessment
        include_technical_analysis: Whether to include technical analysis
        include_fundamental_analysis: Whether to include fundamental analysis
        timeframe: Analysis timeframe
        custom_parameters: Additional custom parameters
    """
    symbol: str = Field(..., description="Stock symbol to analyze")
    analysis_type: AnalysisType = Field(..., description="Type of analysis")
    include_risk_assessment: bool = Field(default=True, description="Include risk assessment")
    include_technical_analysis: bool = Field(default=True, description="Include technical analysis")
    include_fundamental_analysis: bool = Field(default=True, description="Include fundamental analysis")
    timeframe: str = Field(default="1y", description="Analysis timeframe")
    custom_parameters: Optional[Dict[str, Any]] = Field(None, description="Custom parameters")

    @validator('symbol')
    def validate_symbol(cls, v):
        """Validate stock symbol format."""
        if not v or len(v) > 10:
            raise ValueError('Symbol must be between 1 and 10 characters')
        return v.upper()


class AgentResult(BaseModel):
    """
    Result from an individual agent.
    
    Attributes:
        agent_name: Name of the agent
        status: Status of the agent operation
        data: Data produced by the agent
        error: Error message if failed
        execution_time: Time taken for execution
        timestamp: When the result was generated
    """
    agent_name: str = Field(..., description="Name of the agent")
    status: AgentStatus = Field(..., description="Status of the operation")
    data: Optional[Dict[str, Any]] = Field(None, description="Agent output data")
    error: Optional[str] = Field(None, description="Error message if failed")
    execution_time: Optional[float] = Field(None, description="Execution time in seconds")
    timestamp: datetime = Field(default_factory=datetime.now, description="Result timestamp")


class AnalysisReport(BaseModel):
    """
    Comprehensive financial analysis report.
    
    Attributes:
        report_id: Unique report identifier
        symbol: Stock symbol analyzed
        financial_data: Current financial data
        technical_indicators: Technical analysis results
        risk_metrics: Risk assessment results
        financial_ratios: Fundamental analysis ratios
        recommendations: Investment recommendations
        summary: Executive summary
        generated_at: Report generation timestamp
        agent_results: Results from individual agents
    """
    report_id: str = Field(..., description="Unique report identifier")
    symbol: str = Field(..., description="Stock symbol analyzed")
    financial_data: FinancialData = Field(..., description="Current financial data")
    technical_indicators: Optional[TechnicalIndicators] = Field(None, description="Technical analysis")
    risk_metrics: Optional[RiskMetrics] = Field(None, description="Risk assessment")
    financial_ratios: Optional[FinancialRatios] = Field(None, description="Fundamental analysis")
    recommendations: List[str] = Field(default_factory=list, description="Investment recommendations")
    summary: str = Field(..., description="Executive summary")
    generated_at: datetime = Field(default_factory=datetime.now, description="Report generation time")
    agent_results: List[AgentResult] = Field(default_factory=list, description="Individual agent results")


class WorkflowStatus(BaseModel):
    """
    Status of the multi-agent workflow.
    
    Attributes:
        workflow_id: Unique workflow identifier
        status: Overall workflow status
        current_step: Current step in the workflow
        total_steps: Total number of steps
        progress: Progress percentage
        estimated_completion: Estimated completion time
        agent_statuses: Status of individual agents
    """
    workflow_id: str = Field(..., description="Unique workflow identifier")
    status: AgentStatus = Field(..., description="Overall workflow status")
    current_step: int = Field(..., description="Current step number")
    total_steps: int = Field(..., description="Total number of steps")
    progress: float = Field(..., description="Progress percentage (0-100)")
    estimated_completion: Optional[datetime] = Field(None, description="Estimated completion time")
    agent_statuses: Dict[str, AgentStatus] = Field(default_factory=dict, description="Agent statuses")


class APIResponse(BaseModel):
    """
    Standard API response wrapper.
    
    Attributes:
        success: Whether the operation was successful
        data: Response data
        message: Response message
        error: Error details if failed
        timestamp: Response timestamp
    """
    success: bool = Field(..., description="Operation success status")
    data: Optional[Any] = Field(None, description="Response data")
    message: str = Field(..., description="Response message")
    error: Optional[str] = Field(None, description="Error details")
    timestamp: datetime = Field(default_factory=datetime.now, description="Response timestamp")


class ComplianceCheck(BaseModel):
    """
    Compliance and governance check results.
    
    Attributes:
        bias_detected: Whether bias was detected
        bias_score: Bias detection score
        fairness_metrics: Fairness assessment metrics
        regulatory_compliance: Regulatory compliance status
        audit_trail: Audit trail entries
    """
    bias_detected: bool = Field(..., description="Whether bias was detected")
    bias_score: float = Field(..., description="Bias detection score (0-1)")
    fairness_metrics: Dict[str, float] = Field(default_factory=dict, description="Fairness metrics")
    regulatory_compliance: bool = Field(..., description="Regulatory compliance status")
    audit_trail: List[Dict[str, Any]] = Field(default_factory=list, description="Audit trail entries")


# Export all models
__all__ = [
    "AnalysisType",
    "AgentStatus", 
    "RiskLevel",
    "FinancialData",
    "TechnicalIndicators",
    "RiskMetrics",
    "FinancialRatios",
    "AnalysisRequest",
    "AgentResult",
    "AnalysisReport",
    "WorkflowStatus",
    "APIResponse",
    "ComplianceCheck"
] 