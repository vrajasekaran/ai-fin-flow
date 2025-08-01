# FinFlow AI Agents API Documentation

This document provides comprehensive documentation for the FinFlow AI Agents API endpoints, including request/response formats, authentication, and usage examples.

## Table of Contents

1. [Overview](#overview)
2. [Authentication](#authentication)
3. [Base URL](#base-url)
4. [Endpoints](#endpoints)
5. [Data Models](#data-models)
6. [Error Handling](#error-handling)
7. [Rate Limiting](#rate-limiting)
8. [Examples](#examples)

## Overview

The FinFlow AI Agents API provides a comprehensive multi-agent financial analysis platform. The API orchestrates multiple specialized agents to perform various types of financial analysis:

- **ResearchAgent**: Gathers financial data from multiple sources
- **AnalysisAgent**: Performs technical and fundamental analysis
- **RiskAgent**: Assesses portfolio risks and calculates risk metrics
- **ReportAgent**: Generates comprehensive reports and summaries
- **ComplianceAgent**: Ensures regulatory compliance and bias detection

## Authentication

Currently, the API uses API key authentication. Include your API key in the request headers:

```bash
curl -H "Authorization: Bearer YOUR_API_KEY" \
     -H "Content-Type: application/json" \
     http://localhost:8000/api/v1/analyze
```

## Base URL

- **Development**: `http://localhost:8000`
- **Production**: `https://your-domain.com`

## Endpoints

### 1. Health Check

**GET** `/health`

Check the health status of the API.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00Z",
  "version": "1.0.0",
  "workflow_status": {
    "workflow_id": "uuid",
    "status": "idle",
    "current_step": 0,
    "total_steps": 5,
    "progress": 0.0
  }
}
```

### 2. Comprehensive Analysis

**POST** `/api/v1/analyze`

Perform comprehensive financial analysis using all agents.

**Request Body:**
```json
{
  "symbol": "AAPL",
  "analysis_type": "comprehensive",
  "include_risk_assessment": true,
  "include_technical_analysis": true,
  "include_fundamental_analysis": true,
  "timeframe": "1y",
  "custom_parameters": {
    "risk_tolerance": "medium",
    "investment_horizon": "long_term"
  }
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "report_id": "AAPL_analysis_20240115_103000",
    "symbol": "AAPL",
    "financial_data": {
      "price": 150.25,
      "change": 2.50,
      "change_percent": 1.67,
      "volume": 1000000,
      "market_cap": 2500000000000
    },
    "technical_indicators": {
      "rsi": 65.5,
      "macd": {
        "macd_line": 2.5,
        "signal_line": 1.8,
        "histogram": 0.7
      },
      "moving_averages": {
        "MA20": 148.0,
        "MA50": 145.0,
        "MA200": 140.0
      }
    },
    "risk_metrics": {
      "var_95": -0.025,
      "volatility": 0.18,
      "sharpe_ratio": 1.2,
      "risk_level": "medium"
    },
    "recommendations": [
      "Strong buy recommendation based on technical indicators",
      "Fundamental analysis shows undervaluation",
      "Consider position sizing based on risk assessment"
    ],
    "summary": "AAPL shows strong technical momentum with positive fundamental indicators...",
    "generated_at": "2024-01-15T10:30:00Z"
  },
  "message": "Analysis completed successfully for AAPL",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### 3. Quick Analysis

**POST** `/api/v1/quick-analyze`

Perform quick analysis using only Research and Analysis agents.

**Request Body:**
```json
{
  "symbol": "AAPL"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "symbol": "AAPL",
    "timestamp": "2024-01-15T10:30:00Z",
    "research_data": {
      "financial_data": {
        "price": 150.25,
        "change_percent": 1.67
      }
    },
    "analysis_data": {
      "technical_analysis": {
        "rsi": 65.5
      },
      "recommendations": [
        "Buy AAPL based on technical indicators"
      ]
    },
    "summary": "Quick analysis completed for AAPL"
  },
  "message": "Quick analysis completed for AAPL",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### 4. Risk Analysis

**POST** `/api/v1/risk-analyze`

Perform risk-only analysis using Research and Risk agents.

**Request Body:**
```json
{
  "symbol": "AAPL",
  "portfolio_data": {
    "holdings": [
      {"symbol": "AAPL", "quantity": 100, "cost_basis": 140.0},
      {"symbol": "MSFT", "quantity": 50, "cost_basis": 280.0}
    ],
    "risk_tolerance": "medium",
    "investment_horizon": "long_term"
  }
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "symbol": "AAPL",
    "timestamp": "2024-01-15T10:30:00Z",
    "risk_data": {
      "risk_metrics": {
        "var_95": -0.025,
        "var_99": -0.035,
        "volatility": 0.18,
        "sharpe_ratio": 1.2,
        "max_drawdown": -0.15,
        "risk_level": "medium"
      },
      "portfolio_risk": {
        "portfolio_var": -0.020,
        "concentration_risk": 0.65,
        "correlation_risk": 0.45
      },
      "risk_recommendations": [
        "Consider diversifying portfolio to reduce concentration risk",
        "Monitor volatility and adjust position sizes accordingly",
        "Set stop-loss orders at 5% below current price"
      ]
    },
    "summary": "Risk analysis completed for AAPL"
  },
  "message": "Risk analysis completed for AAPL",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### 5. Technical Analysis

**POST** `/api/v1/technical-analyze`

Perform technical analysis using Research and Analysis agents.

**Request Body:**
```json
{
  "symbol": "AAPL"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "symbol": "AAPL",
    "timestamp": "2024-01-15T10:30:00Z",
    "technical_analysis": {
      "rsi": 65.5,
      "macd": {
        "macd_line": 2.5,
        "signal_line": 1.8,
        "histogram": 0.7
      },
      "bollinger_bands": {
        "upper": [155.0, 154.5, 154.0],
        "middle": [150.0, 149.5, 149.0],
        "lower": [145.0, 144.5, 144.0]
      },
      "moving_averages": {
        "MA20": 148.0,
        "MA50": 145.0,
        "MA200": 140.0
      }
    },
    "trend_analysis": {
      "trend_direction": "upward",
      "trend_strength": 0.75,
      "volatility": 0.18,
      "momentum": 0.05,
      "support_levels": [145.0, 140.0, 135.0],
      "resistance_levels": [155.0, 160.0, 165.0]
    },
    "summary": "Technical analysis completed for AAPL"
  },
  "message": "Technical analysis completed for AAPL",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### 6. Agent Status

**GET** `/api/v1/agents/status`

Get the status of all agents and workflow.

**Response:**
```json
{
  "success": true,
  "data": {
    "workflow_id": "uuid",
    "status": "idle",
    "current_step": 0,
    "total_steps": 5,
    "progress": 0.0,
    "estimated_completion": null,
    "agent_statuses": {
      "ResearchAgent": "idle",
      "AnalysisAgent": "idle",
      "RiskAgent": "idle",
      "ReportAgent": "idle",
      "ComplianceAgent": "idle"
    }
  },
  "message": "Agent status retrieved successfully",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### 7. Get Report

**GET** `/api/v1/reports/{report_id}`

Retrieve a specific analysis report.

**Response:**
```json
{
  "success": true,
  "data": {
    "report_id": "AAPL_analysis_20240115_103000",
    "symbol": "AAPL",
    "financial_data": {
      "price": 150.25,
      "change": 2.50,
      "change_percent": 1.67
    },
    "technical_indicators": {
      "rsi": 65.5
    },
    "recommendations": [
      "Buy AAPL based on technical indicators"
    ],
    "summary": "AAPL shows strong technical momentum...",
    "generated_at": "2024-01-15T10:30:00Z"
  },
  "message": "Report AAPL_analysis_20240115_103000 retrieved successfully",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### 8. List Reports

**GET** `/api/v1/reports`

List all available analysis reports.

**Response:**
```json
{
  "success": true,
  "data": {
    "reports": [
      {
        "report_id": "AAPL_analysis_20240115_103000",
        "symbol": "AAPL",
        "generated_at": "2024-01-15T10:30:00Z",
        "summary": "AAPL shows strong technical momentum with positive fundamental indicators..."
      },
      {
        "report_id": "MSFT_analysis_20240115_102000",
        "symbol": "MSFT",
        "generated_at": "2024-01-15T10:20:00Z",
        "summary": "MSFT demonstrates solid fundamentals with moderate technical signals..."
      }
    ],
    "total": 2
  },
  "message": "Retrieved 2 reports",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### 9. Delete Report

**DELETE** `/api/v1/reports/{report_id}`

Delete a specific analysis report.

**Response:**
```json
{
  "success": true,
  "message": "Report AAPL_analysis_20240115_103000 deleted successfully",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### 10. Reset Workflow

**POST** `/api/v1/reset`

Reset the workflow and all agents.

**Response:**
```json
{
  "success": true,
  "message": "Workflow reset successfully",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### 11. Get Configuration

**GET** `/api/v1/config`

Get current configuration settings.

**Response:**
```json
{
  "success": true,
  "data": {
    "openai_model": "gpt-4-turbo-preview",
    "max_agent_retries": 3,
    "agent_timeout": 300,
    "batch_size": 10,
    "enable_opentelemetry": true,
    "mlflow_experiment_name": "finance-gpt-agents"
  },
  "message": "Configuration retrieved successfully",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

## Data Models

### AnalysisRequest

```json
{
  "symbol": "string (required)",
  "analysis_type": "comprehensive|technical|fundamental|risk|quick",
  "include_risk_assessment": "boolean (default: true)",
  "include_technical_analysis": "boolean (default: true)",
  "include_fundamental_analysis": "boolean (default: true)",
  "timeframe": "string (default: '1y')",
  "custom_parameters": "object (optional)"
}
```

### AnalysisReport

```json
{
  "report_id": "string",
  "symbol": "string",
  "financial_data": "FinancialData object",
  "technical_indicators": "TechnicalIndicators object",
  "risk_metrics": "RiskMetrics object",
  "financial_ratios": "FinancialRatios object",
  "recommendations": ["string array"],
  "summary": "string",
  "generated_at": "datetime",
  "agent_results": ["AgentResult array"]
}
```

### FinancialData

```json
{
  "symbol": "string",
  "price": "number",
  "change": "number",
  "change_percent": "number",
  "volume": "integer",
  "market_cap": "number",
  "pe_ratio": "number (optional)",
  "dividend_yield": "number (optional)",
  "beta": "number (optional)",
  "timestamp": "datetime"
}
```

### TechnicalIndicators

```json
{
  "rsi": "number (optional)",
  "macd": {
    "macd_line": "number",
    "signal_line": "number",
    "histogram": "number"
  },
  "bollinger_bands": {
    "upper": ["number array"],
    "middle": ["number array"],
    "lower": ["number array"]
  },
  "moving_averages": {
    "MA20": "number",
    "MA50": "number",
    "MA200": "number"
  },
  "support_resistance": {
    "resistance": "number",
    "support": "number",
    "current": "number"
  }
}
```

### RiskMetrics

```json
{
  "var_95": "number (optional)",
  "var_99": "number (optional)",
  "volatility": "number (optional)",
  "sharpe_ratio": "number (optional)",
  "max_drawdown": "number (optional)",
  "risk_level": "low|medium|high|very_high"
}
```

## Error Handling

The API returns consistent error responses:

```json
{
  "success": false,
  "message": "Error description",
  "error": "Detailed error information",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### Common Error Codes

- **400 Bad Request**: Invalid request parameters
- **404 Not Found**: Report or resource not found
- **422 Validation Error**: Request validation failed
- **500 Internal Server Error**: Server-side error
- **503 Service Unavailable**: Service temporarily unavailable

## Rate Limiting

The API implements rate limiting to ensure fair usage:

- **Free Tier**: 100 requests per hour
- **Pro Tier**: 1000 requests per hour
- **Enterprise Tier**: Custom limits

Rate limit headers are included in responses:

```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1642233600
```

## Examples

### Python Example

```python
import requests
import json

# Comprehensive analysis
url = "http://localhost:8000/api/v1/analyze"
payload = {
    "symbol": "AAPL",
    "analysis_type": "comprehensive",
    "include_risk_assessment": True,
    "include_technical_analysis": True,
    "include_fundamental_analysis": True,
    "timeframe": "1y"
}

headers = {
    "Content-Type": "application/json",
    "Authorization": "Bearer YOUR_API_KEY"
}

response = requests.post(url, json=payload, headers=headers)
result = response.json()

if result["success"]:
    print(f"Analysis completed for {result['data']['symbol']}")
    print(f"Recommendations: {result['data']['recommendations']}")
else:
    print(f"Error: {result['message']}")
```

### JavaScript Example

```javascript
// Comprehensive analysis
const url = 'http://localhost:8000/api/v1/analyze';
const payload = {
    symbol: 'AAPL',
    analysis_type: 'comprehensive',
    include_risk_assessment: true,
    include_technical_analysis: true,
    include_fundamental_analysis: true,
    timeframe: '1y'
};

const headers = {
    'Content-Type': 'application/json',
    'Authorization': 'Bearer YOUR_API_KEY'
};

fetch(url, {
    method: 'POST',
    headers: headers,
    body: JSON.stringify(payload)
})
.then(response => response.json())
.then(result => {
    if (result.success) {
        console.log(`Analysis completed for ${result.data.symbol}`);
        console.log(`Recommendations: ${result.data.recommendations}`);
    } else {
        console.error(`Error: ${result.message}`);
    }
})
.catch(error => console.error('Request failed:', error));
```

### cURL Example

```bash
# Comprehensive analysis
curl -X POST "http://localhost:8000/api/v1/analyze" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -d '{
    "symbol": "AAPL",
    "analysis_type": "comprehensive",
    "include_risk_assessment": true,
    "include_technical_analysis": true,
    "include_fundamental_analysis": true,
    "timeframe": "1y"
  }'

# Quick analysis
curl -X POST "http://localhost:8000/api/v1/quick-analyze" \
  -H "Content-Type: application/json" \
  -d '{"symbol": "AAPL"}'

# Get agent status
curl -X GET "http://localhost:8000/api/v1/agents/status" \
  -H "Authorization: Bearer YOUR_API_KEY"
```

## SDKs and Libraries

### Python SDK

```python
from finance_gpt_agents import FinFlow AIClient

client = FinFlow AIClient(api_key="YOUR_API_KEY")

# Comprehensive analysis
result = client.analyze(
    symbol="AAPL",
    analysis_type="comprehensive",
    include_risk_assessment=True
)

# Quick analysis
result = client.quick_analyze(symbol="AAPL")

# Risk analysis
result = client.risk_analyze(
    symbol="AAPL",
    portfolio_data={"holdings": [...]}
)
```

### JavaScript SDK

```javascript
import { FinFlow AIClient } from 'finance-gpt-agents';

const client = new FinFlow AIClient('YOUR_API_KEY');

// Comprehensive analysis
const result = await client.analyze({
    symbol: 'AAPL',
    analysis_type: 'comprehensive',
    include_risk_assessment: true
});

// Quick analysis
const result = await client.quickAnalyze('AAPL');
```

## Support

For API support and questions:

- **Documentation**: [https://docs.finance-gpt-agents.com](https://docs.finance-gpt-agents.com)
- **GitHub**: [https://github.com/yourusername/finance-gpt-agents](https://github.com/yourusername/finance-gpt-agents)
- **Email**: support@finance-gpt-agents.com
- **Discord**: [https://discord.gg/finance-gpt-agents](https://discord.gg/finance-gpt-agents)

## Changelog

### v1.0.0 (2024-01-15)
- Initial API release
- Comprehensive analysis endpoint
- Quick analysis endpoint
- Risk analysis endpoint
- Technical analysis endpoint
- Agent status monitoring
- Report management
- Performance optimization features 