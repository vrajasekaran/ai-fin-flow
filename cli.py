#!/usr/bin/env python3
"""
Command-line interface for FinFlow AI Agents.

This module provides a simple CLI for interacting with the multi-agent
financial analysis platform.
"""

import asyncio
import sys
from typing import Optional

import click
from loguru import logger

from config.settings import settings
from core.models import AnalysisRequest, AnalysisType
from core.workflow import FinancialAnalysisWorkflow


@click.group()
@click.version_option(version="1.0.0")
def cli():
    """FinFlow AI Agents - Multi-Agent Financial Analysis Platform"""
    pass


@cli.command()
@click.option("--symbol", "-s", required=True, help="Stock symbol to analyze")
@click.option("--analysis-type", "-t", default="comprehensive", 
              type=click.Choice(["comprehensive", "technical", "fundamental", "risk", "quick"]),
              help="Type of analysis to perform")
@click.option("--include-risk", is_flag=True, default=True, help="Include risk assessment")
@click.option("--include-technical", is_flag=True, default=True, help="Include technical analysis")
@click.option("--include-fundamental", is_flag=True, default=True, help="Include fundamental analysis")
@click.option("--timeframe", default="1y", help="Analysis timeframe")
@click.option("--output", "-o", help="Output file for results (JSON)")
def analyze(symbol: str, analysis_type: str, include_risk: bool, include_technical: bool, 
           include_fundamental: bool, timeframe: str, output: Optional[str]):
    """Perform comprehensive financial analysis."""
    try:
        logger.info(f"Starting analysis for {symbol}")
        
        # Create analysis request
        request = AnalysisRequest(
            symbol=symbol,
            analysis_type=AnalysisType(analysis_type),
            include_risk_assessment=include_risk,
            include_technical_analysis=include_technical,
            include_fundamental_analysis=include_fundamental,
            timeframe=timeframe
        )
        
        # Run analysis
        asyncio.run(run_analysis(request, output))
        
    except Exception as e:
        logger.error(f"Analysis failed: {str(e)}")
        sys.exit(1)


@cli.command()
@click.option("--symbol", "-s", required=True, help="Stock symbol to analyze")
@click.option("--output", "-o", help="Output file for results (JSON)")
def quick_analyze(symbol: str, output: Optional[str]):
    """Perform quick analysis using Research and Analysis agents."""
    try:
        logger.info(f"Starting quick analysis for {symbol}")
        
        # Run quick analysis
        asyncio.run(run_quick_analysis(symbol, output))
        
    except Exception as e:
        logger.error(f"Quick analysis failed: {str(e)}")
        sys.exit(1)


@cli.command()
@click.option("--symbol", "-s", required=True, help="Stock symbol to analyze")
@click.option("--output", "-o", help="Output file for results (JSON)")
def risk_analyze(symbol: str, output: Optional[str]):
    """Perform risk-only analysis using Research and Risk agents."""
    try:
        logger.info(f"Starting risk analysis for {symbol}")
        
        # Run risk analysis
        asyncio.run(run_risk_analysis(symbol, output))
        
    except Exception as e:
        logger.error(f"Risk analysis failed: {str(e)}")
        sys.exit(1)


@cli.command()
@click.option("--symbol", "-s", required=True, help="Stock symbol to analyze")
@click.option("--output", "-o", help="Output file for results (JSON)")
def technical_analyze(symbol: str, output: Optional[str]):
    """Perform technical analysis using Research and Analysis agents."""
    try:
        logger.info(f"Starting technical analysis for {symbol}")
        
        # Run technical analysis
        asyncio.run(run_technical_analysis(symbol, output))
        
    except Exception as e:
        logger.error(f"Technical analysis failed: {str(e)}")
        sys.exit(1)


@cli.command()
def status():
    """Get status of all agents and workflow."""
    try:
        logger.info("Getting workflow status")
        
        # Get status
        asyncio.run(get_workflow_status())
        
    except Exception as e:
        logger.error(f"Failed to get status: {str(e)}")
        sys.exit(1)


@cli.command()
def reset():
    """Reset the workflow and all agents."""
    try:
        logger.info("Resetting workflow")
        
        # Reset workflow
        asyncio.run(reset_workflow())
        
    except Exception as e:
        logger.error(f"Failed to reset workflow: {str(e)}")
        sys.exit(1)


@cli.command()
def config():
    """Show current configuration settings."""
    try:
        logger.info("Getting configuration")
        
        # Show config
        show_config()
        
    except Exception as e:
        logger.error(f"Failed to get config: {str(e)}")
        sys.exit(1)


async def run_analysis(request: AnalysisRequest, output: Optional[str]):
    """Run comprehensive analysis."""
    workflow = FinancialAnalysisWorkflow()
    
    try:
        logger.info(f"Running comprehensive analysis for {request.symbol}")
        
        # Perform analysis
        report = await workflow.analyze(request)
        
        # Display results
        display_analysis_results(report, output)
        
    except Exception as e:
        logger.error(f"Analysis failed: {str(e)}")
        raise


async def run_quick_analysis(symbol: str, output: Optional[str]):
    """Run quick analysis."""
    workflow = FinancialAnalysisWorkflow()
    
    try:
        logger.info(f"Running quick analysis for {symbol}")
        
        # Perform quick analysis
        result = await workflow.quick_analysis(symbol)
        
        # Display results
        display_quick_results(result, output)
        
    except Exception as e:
        logger.error(f"Quick analysis failed: {str(e)}")
        raise


async def run_risk_analysis(symbol: str, output: Optional[str]):
    """Run risk analysis."""
    workflow = FinancialAnalysisWorkflow()
    
    try:
        logger.info(f"Running risk analysis for {symbol}")
        
        # Perform risk analysis
        result = await workflow.risk_only_analysis(symbol)
        
        # Display results
        display_risk_results(result, output)
        
    except Exception as e:
        logger.error(f"Risk analysis failed: {str(e)}")
        raise


async def run_technical_analysis(symbol: str, output: Optional[str]):
    """Run technical analysis."""
    workflow = FinancialAnalysisWorkflow()
    
    try:
        logger.info(f"Running technical analysis for {symbol}")
        
        # Perform technical analysis
        result = await workflow.technical_analysis(symbol)
        
        # Display results
        display_technical_results(result, output)
        
    except Exception as e:
        logger.error(f"Technical analysis failed: {str(e)}")
        raise


async def get_workflow_status():
    """Get workflow status."""
    workflow = FinancialAnalysisWorkflow()
    
    try:
        status = workflow.get_status()
        
        click.echo("\n" + "="*50)
        click.echo("WORKFLOW STATUS")
        click.echo("="*50)
        click.echo(f"Workflow ID: {status.workflow_id}")
        click.echo(f"Status: {status.status}")
        click.echo(f"Progress: {status.progress:.1f}%")
        click.echo(f"Current Step: {status.current_step}/{status.total_steps}")
        
        click.echo("\nAGENT STATUS:")
        for agent_name, agent_status in status.agent_statuses.items():
            click.echo(f"  {agent_name}: {agent_status}")
        
        click.echo("="*50)
        
    except Exception as e:
        logger.error(f"Failed to get status: {str(e)}")
        raise


async def reset_workflow():
    """Reset workflow."""
    workflow = FinancialAnalysisWorkflow()
    
    try:
        workflow.reset()
        click.echo("✅ Workflow reset successfully")
        
    except Exception as e:
        logger.error(f"Failed to reset workflow: {str(e)}")
        raise


def show_config():
    """Show configuration settings."""
    click.echo("\n" + "="*50)
    click.echo("CONFIGURATION SETTINGS")
    click.echo("="*50)
    click.echo(f"OpenAI Model: {settings.openai_model}")
    click.echo(f"Max Agent Retries: {settings.max_agent_retries}")
    click.echo(f"Agent Timeout: {settings.agent_timeout}s")
    click.echo(f"Batch Size: {settings.batch_size}")
    click.echo(f"Enable OpenTelemetry: {settings.enable_opentelemetry}")
    click.echo(f"MLflow Experiment: {settings.mlflow_experiment_name}")
    click.echo(f"Chroma Directory: {settings.chroma_persist_directory}")
    click.echo("="*50)


def display_analysis_results(report, output: Optional[str]):
    """Display comprehensive analysis results."""
    click.echo("\n" + "="*60)
    click.echo("COMPREHENSIVE ANALYSIS RESULTS")
    click.echo("="*60)
    click.echo(f"Symbol: {report.symbol}")
    click.echo(f"Report ID: {report.report_id}")
    click.echo(f"Generated: {report.generated_at}")
    
    # Display financial data
    if report.financial_data:
        click.echo(f"\n📊 FINANCIAL DATA:")
        click.echo(f"  Price: ${report.financial_data.price:.2f}")
        click.echo(f"  Change: {report.financial_data.change_percent:+.2f}%")
        click.echo(f"  Volume: {report.financial_data.volume:,}")
        click.echo(f"  Market Cap: ${report.financial_data.market_cap:,.0f}")
    
    # Display recommendations
    if report.recommendations:
        click.echo(f"\n💡 RECOMMENDATIONS:")
        for i, rec in enumerate(report.recommendations, 1):
            click.echo(f"  {i}. {rec}")
    
    # Display summary
    if report.summary:
        click.echo(f"\n📋 SUMMARY:")
        click.echo(f"  {report.summary}")
    
    # Save to file if requested
    if output:
        import json
        with open(output, 'w') as f:
            json.dump(report.dict(), f, indent=2, default=str)
        click.echo(f"\n💾 Results saved to: {output}")
    
    click.echo("="*60)


def display_quick_results(result, output: Optional[str]):
    """Display quick analysis results."""
    click.echo("\n" + "="*50)
    click.echo("QUICK ANALYSIS RESULTS")
    click.echo("="*50)
    click.echo(f"Symbol: {result['symbol']}")
    click.echo(f"Timestamp: {result['timestamp']}")
    
    # Display research data summary
    if 'research_data' in result:
        research = result['research_data']
        if 'financial_data' in research:
            financial = research['financial_data']
            click.echo(f"\n📊 Financial Data:")
            click.echo(f"  Price: ${financial.price:.2f}")
            click.echo(f"  Change: {financial.change_percent:+.2f}%")
    
    # Display analysis data summary
    if 'analysis_data' in result:
        analysis = result['analysis_data']
        if 'recommendations' in analysis:
            click.echo(f"\n💡 Recommendations:")
            for i, rec in enumerate(analysis['recommendations'][:3], 1):
                click.echo(f"  {i}. {rec}")
    
    # Save to file if requested
    if output:
        import json
        with open(output, 'w') as f:
            json.dump(result, f, indent=2, default=str)
        click.echo(f"\n💾 Results saved to: {output}")
    
    click.echo("="*50)


def display_risk_results(result, output: Optional[str]):
    """Display risk analysis results."""
    click.echo("\n" + "="*50)
    click.echo("RISK ANALYSIS RESULTS")
    click.echo("="*50)
    click.echo(f"Symbol: {result['symbol']}")
    click.echo(f"Timestamp: {result['timestamp']}")
    
    # Display risk metrics
    if 'risk_data' in result and 'risk_metrics' in result['risk_data']:
        risk_metrics = result['risk_data']['risk_metrics']
        click.echo(f"\n⚠️  Risk Metrics:")
        click.echo(f"  Risk Level: {risk_metrics.risk_level}")
        click.echo(f"  Volatility: {risk_metrics.volatility:.1%}")
        click.echo(f"  VaR (95%): {risk_metrics.var_95:.1%}")
        click.echo(f"  Sharpe Ratio: {risk_metrics.sharpe_ratio:.2f}")
    
    # Display risk recommendations
    if 'risk_data' in result and 'risk_recommendations' in result['risk_data']:
        recommendations = result['risk_data']['risk_recommendations']
        click.echo(f"\n💡 Risk Recommendations:")
        for i, rec in enumerate(recommendations[:3], 1):
            click.echo(f"  {i}. {rec}")
    
    # Save to file if requested
    if output:
        import json
        with open(output, 'w') as f:
            json.dump(result, f, indent=2, default=str)
        click.echo(f"\n💾 Results saved to: {output}")
    
    click.echo("="*50)


def display_technical_results(result, output: Optional[str]):
    """Display technical analysis results."""
    click.echo("\n" + "="*50)
    click.echo("TECHNICAL ANALYSIS RESULTS")
    click.echo("="*50)
    click.echo(f"Symbol: {result['symbol']}")
    click.echo(f"Timestamp: {result['timestamp']}")
    
    # Display technical analysis
    if 'technical_analysis' in result:
        tech = result['technical_analysis']
        click.echo(f"\n📈 Technical Analysis:")
        if 'rsi' in tech and tech['rsi']:
            click.echo(f"  RSI: {tech['rsi']:.2f}")
        if 'moving_averages' in tech:
            ma = tech['moving_averages']
            click.echo(f"  MA50: ${ma.get('MA50', 0):.2f}")
            click.echo(f"  MA200: ${ma.get('MA200', 0):.2f}")
    
    # Display trend analysis
    if 'trend_analysis' in result:
        trend = result['trend_analysis']
        click.echo(f"\n📊 Trend Analysis:")
        click.echo(f"  Direction: {trend.get('trend_direction', 'unknown')}")
        click.echo(f"  Strength: {trend.get('trend_strength', 0):.2f}")
        click.echo(f"  Volatility: {trend.get('volatility', 0):.1%}")
    
    # Save to file if requested
    if output:
        import json
        with open(output, 'w') as f:
            json.dump(result, f, indent=2, default=str)
        click.echo(f"\n💾 Results saved to: {output}")
    
    click.echo("="*50)


if __name__ == "__main__":
    cli() 