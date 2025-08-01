"""
FastAPI application for FinFlow AI Agents.

This module provides the main API endpoints for the multi-agent financial analysis platform,
including comprehensive analysis, status monitoring, and report retrieval.
"""

import asyncio
from datetime import datetime
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from loguru import logger
from pydantic import BaseModel

from config.settings import settings
from core.models import AnalysisRequest, AnalysisReport, APIResponse, WorkflowStatus
from core.workflow import FinancialAnalysisWorkflow

# Initialize FastAPI app
app = FastAPI(
    title="FinFlow AI Agents API",
    description="Multi-Agent Financial Analysis Platform",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global workflow instance
workflow = FinancialAnalysisWorkflow()

# Store for analysis results
analysis_results = {}


@app.on_event("startup")
async def startup_event():
    """Initialize the application on startup."""
    logger.info("FinFlow AI Agents API starting up...")
    
    # Validate settings
    from config.settings import validate_settings
    if not validate_settings():
        logger.error("Invalid configuration settings")
        raise Exception("Invalid configuration settings")
    
    logger.info("FinFlow AI Agents API started successfully")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on application shutdown."""
    logger.info("FinFlow AI Agents API shutting down...")


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "FinFlow AI Agents API",
        "version": "1.0.0",
        "status": "running",
        "timestamp": datetime.now(),
        "endpoints": [
            "/docs - API Documentation",
            "/api/v1/analyze - Comprehensive Analysis",
            "/api/v1/agents/status - Agent Status",
            "/api/v1/reports/{report_id} - Get Report"
        ]
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.now(),
        "version": "1.0.0",
        "workflow_status": workflow.get_status().dict()
    }


@app.post("/api/v1/analyze", response_model=APIResponse)
async def analyze_stock(request: AnalysisRequest, background_tasks: BackgroundTasks):
    """
    Perform comprehensive financial analysis.
    
    This endpoint orchestrates all agents to provide a complete analysis:
    - ResearchAgent: Gathers financial data
    - AnalysisAgent: Performs quantitative analysis
    - RiskAgent: Assesses portfolio risks
    - ReportAgent: Generates comprehensive reports
    - ComplianceAgent: Ensures regulatory compliance
    """
    try:
        logger.info(f"Received analysis request for {request.symbol}")
        
        # Validate request
        if not request.symbol or len(request.symbol) > 10:
            raise HTTPException(status_code=400, detail="Invalid symbol")
        
        # Perform analysis
        report = await workflow.analyze(request)
        
        # Store result
        analysis_results[report.report_id] = report
        
        return APIResponse(
            success=True,
            data=report.dict(),
            message=f"Analysis completed successfully for {request.symbol}",
            timestamp=datetime.now()
        )
        
    except Exception as e:
        logger.error(f"Error in analysis endpoint: {str(e)}")
        return APIResponse(
            success=False,
            message=f"Analysis failed for {request.symbol}",
            error=str(e),
            timestamp=datetime.now()
        )


@app.get("/api/v1/agents/status", response_model=APIResponse)
async def get_agent_status():
    """Get status of all agents and workflow."""
    try:
        workflow_status = workflow.get_status()
        
        return APIResponse(
            success=True,
            data=workflow_status.dict(),
            message="Agent status retrieved successfully",
            timestamp=datetime.now()
        )
        
    except Exception as e:
        logger.error(f"Error getting agent status: {str(e)}")
        return APIResponse(
            success=False,
            message="Failed to retrieve agent status",
            error=str(e),
            timestamp=datetime.now()
        )


@app.get("/api/v1/reports/{report_id}", response_model=APIResponse)
async def get_report(report_id: str):
    """Retrieve a specific analysis report."""
    try:
        if report_id not in analysis_results:
            raise HTTPException(status_code=404, detail="Report not found")
        
        report = analysis_results[report_id]
        
        return APIResponse(
            success=True,
            data=report.dict(),
            message=f"Report {report_id} retrieved successfully",
            timestamp=datetime.now()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving report {report_id}: {str(e)}")
        return APIResponse(
            success=False,
            message=f"Failed to retrieve report {report_id}",
            error=str(e),
            timestamp=datetime.now()
        )


@app.post("/api/v1/quick-analyze", response_model=APIResponse)
async def quick_analyze(symbol: str):
    """
    Perform quick analysis using only Research and Analysis agents.
    
    This provides faster results for basic analysis needs.
    """
    try:
        logger.info(f"Received quick analysis request for {symbol}")
        
        # Validate symbol
        if not symbol or len(symbol) > 10:
            raise HTTPException(status_code=400, detail="Invalid symbol")
        
        # Perform quick analysis
        result = await workflow.quick_analysis(symbol)
        
        return APIResponse(
            success=True,
            data=result,
            message=f"Quick analysis completed for {symbol}",
            timestamp=datetime.now()
        )
        
    except Exception as e:
        logger.error(f"Error in quick analysis: {str(e)}")
        return APIResponse(
            success=False,
            message=f"Quick analysis failed for {symbol}",
            error=str(e),
            timestamp=datetime.now()
        )


@app.post("/api/v1/risk-analyze", response_model=APIResponse)
async def risk_analyze(symbol: str, portfolio_data: Optional[Dict[str, Any]] = None):
    """
    Perform risk-only analysis using Research and Risk agents.
    
    This focuses specifically on risk assessment and portfolio analysis.
    """
    try:
        logger.info(f"Received risk analysis request for {symbol}")
        
        # Validate symbol
        if not symbol or len(symbol) > 10:
            raise HTTPException(status_code=400, detail="Invalid symbol")
        
        # Perform risk analysis
        result = await workflow.risk_only_analysis(symbol, portfolio_data)
        
        return APIResponse(
            success=True,
            data=result,
            message=f"Risk analysis completed for {symbol}",
            timestamp=datetime.now()
        )
        
    except Exception as e:
        logger.error(f"Error in risk analysis: {str(e)}")
        return APIResponse(
            success=False,
            message=f"Risk analysis failed for {symbol}",
            error=str(e),
            timestamp=datetime.now()
        )


@app.post("/api/v1/technical-analyze", response_model=APIResponse)
async def technical_analyze(symbol: str):
    """
    Perform technical analysis using Research and Analysis agents.
    
    This focuses on technical indicators and chart patterns.
    """
    try:
        logger.info(f"Received technical analysis request for {symbol}")
        
        # Validate symbol
        if not symbol or len(symbol) > 10:
            raise HTTPException(status_code=400, detail="Invalid symbol")
        
        # Perform technical analysis
        result = await workflow.technical_analysis(symbol)
        
        return APIResponse(
            success=True,
            data=result,
            message=f"Technical analysis completed for {symbol}",
            timestamp=datetime.now()
        )
        
    except Exception as e:
        logger.error(f"Error in technical analysis: {str(e)}")
        return APIResponse(
            success=False,
            message=f"Technical analysis failed for {symbol}",
            error=str(e),
            timestamp=datetime.now()
        )


@app.get("/api/v1/reports", response_model=APIResponse)
async def list_reports():
    """List all available analysis reports."""
    try:
        reports = []
        for report_id, report in analysis_results.items():
            reports.append({
                "report_id": report_id,
                "symbol": report.symbol,
                "generated_at": report.generated_at,
                "summary": report.summary[:100] + "..." if len(report.summary) > 100 else report.summary
            })
        
        return APIResponse(
            success=True,
            data={"reports": reports, "total": len(reports)},
            message=f"Retrieved {len(reports)} reports",
            timestamp=datetime.now()
        )
        
    except Exception as e:
        logger.error(f"Error listing reports: {str(e)}")
        return APIResponse(
            success=False,
            message="Failed to list reports",
            error=str(e),
            timestamp=datetime.now()
        )


@app.delete("/api/v1/reports/{report_id}", response_model=APIResponse)
async def delete_report(report_id: str):
    """Delete a specific analysis report."""
    try:
        if report_id not in analysis_results:
            raise HTTPException(status_code=404, detail="Report not found")
        
        del analysis_results[report_id]
        
        return APIResponse(
            success=True,
            message=f"Report {report_id} deleted successfully",
            timestamp=datetime.now()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting report {report_id}: {str(e)}")
        return APIResponse(
            success=False,
            message=f"Failed to delete report {report_id}",
            error=str(e),
            timestamp=datetime.now()
        )


@app.post("/api/v1/reset", response_model=APIResponse)
async def reset_workflow():
    """Reset the workflow and all agents."""
    try:
        workflow.reset()
        
        return APIResponse(
            success=True,
            message="Workflow reset successfully",
            timestamp=datetime.now()
        )
        
    except Exception as e:
        logger.error(f"Error resetting workflow: {str(e)}")
        return APIResponse(
            success=False,
            message="Failed to reset workflow",
            error=str(e),
            timestamp=datetime.now()
        )


@app.get("/api/v1/config", response_model=APIResponse)
async def get_config():
    """Get current configuration settings."""
    try:
        config = {
            "openai_model": settings.openai_model,
            "max_agent_retries": settings.max_agent_retries,
            "agent_timeout": settings.agent_timeout,
            "batch_size": settings.batch_size,
            "enable_opentelemetry": settings.enable_opentelemetry,
            "mlflow_experiment_name": settings.mlflow_experiment_name
        }
        
        return APIResponse(
            success=True,
            data=config,
            message="Configuration retrieved successfully",
            timestamp=datetime.now()
        )
        
    except Exception as e:
        logger.error(f"Error getting config: {str(e)}")
        return APIResponse(
            success=False,
            message="Failed to retrieve configuration",
            error=str(e),
            timestamp=datetime.now()
        )


# Error handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Handle HTTP exceptions."""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "message": exc.detail,
            "error": "HTTPException",
            "timestamp": datetime.now()
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle general exceptions."""
    logger.error(f"Unhandled exception: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "message": "Internal server error",
            "error": str(exc),
            "timestamp": datetime.now()
        }
    )


# Additional utility endpoints
@app.get("/api/v1/version")
async def get_version():
    """Get API version information."""
    return {
        "version": "1.0.0",
        "name": "FinFlow AI Agents API",
        "description": "Multi-Agent Financial Analysis Platform",
        "timestamp": datetime.now()
    }


@app.get("/api/v1/endpoints")
async def get_endpoints():
    """Get list of available endpoints."""
    return {
        "endpoints": [
            {
                "path": "/",
                "method": "GET",
                "description": "API root and information"
            },
            {
                "path": "/health",
                "method": "GET",
                "description": "Health check"
            },
            {
                "path": "/api/v1/analyze",
                "method": "POST",
                "description": "Comprehensive financial analysis"
            },
            {
                "path": "/api/v1/quick-analyze",
                "method": "POST",
                "description": "Quick analysis (Research + Analysis agents)"
            },
            {
                "path": "/api/v1/risk-analyze",
                "method": "POST",
                "description": "Risk analysis (Research + Risk agents)"
            },
            {
                "path": "/api/v1/technical-analyze",
                "method": "POST",
                "description": "Technical analysis (Research + Analysis agents)"
            },
            {
                "path": "/api/v1/agents/status",
                "method": "GET",
                "description": "Get agent and workflow status"
            },
            {
                "path": "/api/v1/reports/{report_id}",
                "method": "GET",
                "description": "Get specific analysis report"
            },
            {
                "path": "/api/v1/reports",
                "method": "GET",
                "description": "List all reports"
            },
            {
                "path": "/api/v1/reset",
                "method": "POST",
                "description": "Reset workflow and agents"
            },
            {
                "path": "/api/v1/config",
                "method": "GET",
                "description": "Get configuration settings"
            }
        ],
        "total_endpoints": 11
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    ) 