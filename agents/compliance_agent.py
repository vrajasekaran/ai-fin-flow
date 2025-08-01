"""
Compliance Agent for FinFlow AI Agents.

This agent ensures regulatory compliance, monitors for bias and fairness,
maintains audit trails, and provides governance oversight for all financial analysis.
"""

import asyncio
from datetime import datetime
from typing import Any, Dict, List, Optional

from loguru import logger

from agents.base_agent import BaseAgent
from core.models import ComplianceCheck


class ComplianceAgent(BaseAgent):
    """
    Compliance Agent for regulatory compliance and governance oversight.
    
    This agent:
    - Ensures regulatory compliance (SEC, FINRA, etc.)
    - Monitors for bias and fairness in analysis
    - Maintains comprehensive audit trails
    - Provides governance oversight
    - Validates data quality and integrity
    """
    
    def __init__(self):
        """Initialize the Compliance Agent."""
        super().__init__(
            name="ComplianceAgent",
            description="Ensures regulatory compliance and maintains audit trails"
        )
        
        # Initialize compliance rules and regulations
        self.compliance_rules = self._initialize_compliance_rules()
        self.audit_trail = []
        
        logger.info("ComplianceAgent initialized successfully")
    
    async def process(self, **kwargs) -> Dict[str, Any]:
        """
        Main processing logic for the Compliance Agent.
        
        Args:
            symbol: Stock symbol analyzed
            research_data: Data from ResearchAgent
            analysis_data: Data from AnalysisAgent
            risk_data: Data from RiskAgent
            report_data: Data from ReportAgent
            compliance_level: Required compliance level
            regulatory_framework: Applicable regulatory framework
            
        Returns:
            Dict[str, Any]: Compliance check results and audit trail
        """
        symbol = kwargs.get("symbol", "").upper()
        research_data = kwargs.get("research_data", {})
        analysis_data = kwargs.get("analysis_data", {})
        risk_data = kwargs.get("risk_data", {})
        report_data = kwargs.get("report_data", {})
        compliance_level = kwargs.get("compliance_level", "standard")
        regulatory_framework = kwargs.get("regulatory_framework", "SEC")
        
        logger.info(f"Starting compliance check for {symbol} (level: {compliance_level})")
        
        # Validate input
        if not await self.validate_input(symbol=symbol, research_data=research_data):
            raise ValueError(f"Invalid input for compliance check: {symbol}")
        
        # Preprocess parameters
        processed_params = await self.preprocess(
            symbol=symbol,
            research_data=research_data,
            analysis_data=analysis_data,
            risk_data=risk_data,
            report_data=report_data,
            compliance_level=compliance_level,
            regulatory_framework=regulatory_framework
        )
        
        # Perform compliance checks
        results = {
            "symbol": symbol,
            "timestamp": datetime.now(),
            "compliance_level": compliance_level,
            "regulatory_framework": regulatory_framework
        }
        
        # Perform bias detection
        results["bias_detection"] = await self._detect_bias(
            symbol, research_data, analysis_data, risk_data, report_data
        )
        
        # Check regulatory compliance
        results["regulatory_compliance"] = await self._check_regulatory_compliance(
            symbol, research_data, analysis_data, risk_data, report_data, regulatory_framework
        )
        
        # Validate data quality
        results["data_quality"] = await self._validate_data_quality(
            symbol, research_data, analysis_data, risk_data, report_data
        )
        
        # Perform fairness assessment
        results["fairness_assessment"] = await self._assess_fairness(
            symbol, research_data, analysis_data, risk_data, report_data
        )
        
        # Generate audit trail
        results["audit_trail"] = await self._generate_audit_trail(
            symbol, research_data, analysis_data, risk_data, report_data
        )
        
        # Create compliance summary
        results["compliance_summary"] = await self._create_compliance_summary(results)
        
        # Postprocess results
        final_results = await self.postprocess(results)
        
        logger.info(f"Compliance check completed for {symbol}: {len(final_results)} compliance components")
        
        return final_results
    
    async def _detect_bias(self, symbol: str, research_data: Dict[str, Any], 
                          analysis_data: Dict[str, Any], risk_data: Dict[str, Any], 
                          report_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Detect bias in analysis and recommendations.
        
        Args:
            symbol: Stock symbol
            research_data: Research data
            analysis_data: Analysis data
            risk_data: Risk data
            report_data: Report data
            
        Returns:
            Dict[str, Any]: Bias detection results
        """
        try:
            logger.info(f"Detecting bias for {symbol}")
            
            bias_indicators = []
            bias_score = 0.0
            
            # Check for data source bias
            data_sources = research_data.get("data_sources", [])
            if len(data_sources) < 3:
                bias_indicators.append("Limited data sources may introduce bias")
                bias_score += 0.2
            
            # Check for temporal bias
            timestamp = research_data.get("timestamp")
            if timestamp:
                time_diff = datetime.now() - timestamp
                if time_diff.days > 7:
                    bias_indicators.append("Data may be outdated")
                    bias_score += 0.15
            
            # Check for confirmation bias in recommendations
            recommendations = analysis_data.get("recommendations", [])
            positive_recs = sum(1 for rec in recommendations if any(word in rec.lower() for word in ["buy", "positive", "bullish", "strong"]))
            negative_recs = sum(1 for rec in recommendations if any(word in rec.lower() for word in ["sell", "negative", "bearish", "weak"]))
            
            if positive_recs > negative_recs * 2:
                bias_indicators.append("Potential bullish bias in recommendations")
                bias_score += 0.25
            elif negative_recs > positive_recs * 2:
                bias_indicators.append("Potential bearish bias in recommendations")
                bias_score += 0.25
            
            # Check for risk assessment bias
            risk_metrics = risk_data.get("risk_metrics", {})
            if risk_metrics.get("risk_level", "Medium") == "Low" and risk_metrics.get("volatility", 0) > 0.3:
                bias_indicators.append("Risk assessment may be overly optimistic")
                bias_score += 0.2
            
            # Determine overall bias level
            bias_detected = bias_score > 0.3
            bias_level = "High" if bias_score > 0.6 else "Medium" if bias_score > 0.3 else "Low"
            
            return {
                "bias_detected": bias_detected,
                "bias_score": bias_score,
                "bias_level": bias_level,
                "bias_indicators": bias_indicators,
                "recommendations": [
                    "Use multiple data sources",
                    "Regularly update analysis",
                    "Balance positive and negative factors",
                    "Independent review of recommendations"
                ]
            }
            
        except Exception as e:
            logger.error(f"Error detecting bias for {symbol}: {str(e)}")
            return {
                "bias_detected": False,
                "bias_score": 0.0,
                "bias_level": "Unknown",
                "bias_indicators": ["Unable to assess bias"],
                "recommendations": ["Manual review recommended"]
            }
    
    async def _check_regulatory_compliance(self, symbol: str, research_data: Dict[str, Any], 
                                         analysis_data: Dict[str, Any], risk_data: Dict[str, Any], 
                                         report_data: Dict[str, Any], regulatory_framework: str) -> Dict[str, Any]:
        """
        Check regulatory compliance based on framework.
        
        Args:
            symbol: Stock symbol
            research_data: Research data
            analysis_data: Analysis data
            risk_data: Risk data
            report_data: Report data
            regulatory_framework: Regulatory framework to check
            
        Returns:
            Dict[str, Any]: Regulatory compliance results
        """
        try:
            logger.info(f"Checking regulatory compliance for {symbol} (framework: {regulatory_framework})")
            
            compliance_checks = []
            compliance_score = 0.0
            
            # SEC compliance checks
            if regulatory_framework == "SEC":
                # Check for material information disclosure
                if "material_events" not in research_data:
                    compliance_checks.append("Missing material events disclosure")
                    compliance_score -= 0.2
                
                # Check for insider trading compliance
                if "insider_trading" not in research_data:
                    compliance_checks.append("Missing insider trading analysis")
                    compliance_score -= 0.1
                
                # Check for fair disclosure
                if "fair_disclosure" not in research_data:
                    compliance_checks.append("Missing fair disclosure compliance")
                    compliance_score -= 0.15
            
            # FINRA compliance checks
            elif regulatory_framework == "FINRA":
                # Check for suitability analysis
                if "suitability" not in analysis_data:
                    compliance_checks.append("Missing suitability analysis")
                    compliance_score -= 0.2
                
                # Check for risk disclosure
                if "risk_disclosure" not in risk_data:
                    compliance_checks.append("Missing risk disclosure")
                    compliance_score -= 0.15
            
            # General compliance checks
            # Check for data accuracy
            if not research_data.get("data_verified", False):
                compliance_checks.append("Data accuracy not verified")
                compliance_score -= 0.1
            
            # Check for conflict of interest disclosure
            if "conflict_of_interest" not in report_data:
                compliance_checks.append("Missing conflict of interest disclosure")
                compliance_score -= 0.1
            
            # Check for disclaimer
            if "disclaimer" not in report_data:
                compliance_checks.append("Missing regulatory disclaimer")
                compliance_score -= 0.05
            
            # Calculate compliance score
            compliance_score = max(0.0, 1.0 + compliance_score)
            compliant = compliance_score >= 0.8
            
            return {
                "compliant": compliant,
                "compliance_score": compliance_score,
                "regulatory_framework": regulatory_framework,
                "compliance_checks": compliance_checks,
                "required_actions": [
                    "Add missing disclosures",
                    "Verify data accuracy",
                    "Include regulatory disclaimers",
                    "Conduct suitability analysis"
                ] if not compliant else ["No immediate actions required"]
            }
            
        except Exception as e:
            logger.error(f"Error checking regulatory compliance for {symbol}: {str(e)}")
            return {
                "compliant": False,
                "compliance_score": 0.0,
                "regulatory_framework": regulatory_framework,
                "compliance_checks": ["Unable to assess compliance"],
                "required_actions": ["Manual compliance review required"]
            }
    
    async def _validate_data_quality(self, symbol: str, research_data: Dict[str, Any], 
                                   analysis_data: Dict[str, Any], risk_data: Dict[str, Any], 
                                   report_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate data quality and integrity.
        
        Args:
            symbol: Stock symbol
            research_data: Research data
            analysis_data: Analysis data
            risk_data: Risk data
            report_data: Report data
            
        Returns:
            Dict[str, Any]: Data quality validation results
        """
        try:
            logger.info(f"Validating data quality for {symbol}")
            
            quality_checks = []
            quality_score = 0.0
            
            # Check data completeness
            required_fields = ["financial_data", "fundamental_data", "technical_analysis"]
            missing_fields = [field for field in required_fields if field not in research_data]
            
            if missing_fields:
                quality_checks.append(f"Missing required data fields: {missing_fields}")
                quality_score -= 0.2 * len(missing_fields)
            
            # Check data freshness
            timestamp = research_data.get("timestamp")
            if timestamp:
                time_diff = datetime.now() - timestamp
                if time_diff.days > 1:
                    quality_checks.append("Data may be stale")
                    quality_score -= 0.1
            
            # Check data consistency
            financial_data = research_data.get("financial_data", {})
            if financial_data:
                price = financial_data.get("price", 0)
                if price <= 0:
                    quality_checks.append("Invalid price data")
                    quality_score -= 0.3
            
            # Check for data anomalies
            if "anomalies" in research_data:
                quality_checks.append("Data anomalies detected")
                quality_score -= 0.2
            
            # Calculate quality score
            quality_score = max(0.0, 1.0 + quality_score)
            quality_acceptable = quality_score >= 0.7
            
            return {
                "quality_acceptable": quality_acceptable,
                "quality_score": quality_score,
                "quality_checks": quality_checks,
                "data_sources": research_data.get("data_sources", []),
                "data_timestamp": timestamp,
                "recommendations": [
                    "Update stale data",
                    "Verify data accuracy",
                    "Check for data anomalies",
                    "Use multiple data sources"
                ] if not quality_acceptable else ["Data quality acceptable"]
            }
            
        except Exception as e:
            logger.error(f"Error validating data quality for {symbol}: {str(e)}")
            return {
                "quality_acceptable": False,
                "quality_score": 0.0,
                "quality_checks": ["Unable to validate data quality"],
                "recommendations": ["Manual data review required"]
            }
    
    async def _assess_fairness(self, symbol: str, research_data: Dict[str, Any], 
                              analysis_data: Dict[str, Any], risk_data: Dict[str, Any], 
                              report_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Assess fairness in analysis and recommendations.
        
        Args:
            symbol: Stock symbol
            research_data: Research data
            analysis_data: Analysis data
            risk_data: Risk data
            report_data: Report data
            
        Returns:
            Dict[str, Any]: Fairness assessment results
        """
        try:
            logger.info(f"Assessing fairness for {symbol}")
            
            fairness_metrics = {}
            fairness_score = 0.0
            
            # Check for balanced analysis
            technical_weight = len(analysis_data.get("technical_analysis", {}))
            fundamental_weight = len(analysis_data.get("fundamental_analysis", {}))
            risk_weight = len(risk_data.get("risk_metrics", {}))
            
            total_weight = technical_weight + fundamental_weight + risk_weight
            if total_weight > 0:
                balance_score = min(technical_weight, fundamental_weight, risk_weight) / max(technical_weight, fundamental_weight, risk_weight)
                fairness_metrics["analysis_balance"] = balance_score
                fairness_score += balance_score * 0.3
            
            # Check for recommendation balance
            recommendations = analysis_data.get("recommendations", [])
            if recommendations:
                positive_count = sum(1 for rec in recommendations if any(word in rec.lower() for word in ["buy", "positive", "bullish"]))
                negative_count = sum(1 for rec in recommendations if any(word in rec.lower() for word in ["sell", "negative", "bearish"]))
                neutral_count = len(recommendations) - positive_count - negative_count
                
                total_recs = len(recommendations)
                if total_recs > 0:
                    recommendation_balance = 1 - abs(positive_count - negative_count) / total_recs
                    fairness_metrics["recommendation_balance"] = recommendation_balance
                    fairness_score += recommendation_balance * 0.4
            
            # Check for risk disclosure fairness
            risk_disclosure = risk_data.get("risk_metrics", {})
            if risk_disclosure:
                risk_level = risk_disclosure.get("risk_level", "Medium")
                if risk_level in ["High", "Very High"]:
                    fairness_metrics["risk_disclosure"] = 1.0
                    fairness_score += 0.3
                else:
                    fairness_metrics["risk_disclosure"] = 0.5
                    fairness_score += 0.15
            
            # Determine overall fairness
            fairness_level = "High" if fairness_score > 0.8 else "Medium" if fairness_score > 0.6 else "Low"
            
            return {
                "fairness_score": fairness_score,
                "fairness_level": fairness_level,
                "fairness_metrics": fairness_metrics,
                "fairness_indicators": [
                    "Balanced analysis approach",
                    "Diverse recommendation types",
                    "Comprehensive risk disclosure",
                    "Transparent methodology"
                ],
                "improvements": [
                    "Include more balanced perspectives",
                    "Add contrarian viewpoints",
                    "Enhance risk disclosure",
                    "Provide methodology transparency"
                ] if fairness_score < 0.7 else ["Fairness assessment acceptable"]
            }
            
        except Exception as e:
            logger.error(f"Error assessing fairness for {symbol}: {str(e)}")
            return {
                "fairness_score": 0.0,
                "fairness_level": "Unknown",
                "fairness_metrics": {},
                "fairness_indicators": ["Unable to assess fairness"],
                "improvements": ["Manual fairness review required"]
            }
    
    async def _generate_audit_trail(self, symbol: str, research_data: Dict[str, Any], 
                                  analysis_data: Dict[str, Any], risk_data: Dict[str, Any], 
                                  report_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Generate comprehensive audit trail.
        
        Args:
            symbol: Stock symbol
            research_data: Research data
            analysis_data: Analysis data
            risk_data: Risk data
            report_data: Report data
            
        Returns:
            List[Dict[str, Any]]: Audit trail entries
        """
        try:
            logger.info(f"Generating audit trail for {symbol}")
            
            audit_entries = []
            
            # Research phase audit
            audit_entries.append({
                "timestamp": datetime.now(),
                "phase": "Research",
                "action": "Data collection initiated",
                "data_sources": research_data.get("data_sources", []),
                "agent": "ResearchAgent",
                "status": "completed"
            })
            
            # Analysis phase audit
            audit_entries.append({
                "timestamp": datetime.now(),
                "phase": "Analysis",
                "action": "Technical and fundamental analysis completed",
                "analysis_types": list(analysis_data.keys()),
                "agent": "AnalysisAgent",
                "status": "completed"
            })
            
            # Risk assessment audit
            audit_entries.append({
                "timestamp": datetime.now(),
                "phase": "Risk Assessment",
                "action": "Risk metrics calculated",
                "risk_level": risk_data.get("risk_metrics", {}).get("risk_level", "Unknown"),
                "agent": "RiskAgent",
                "status": "completed"
            })
            
            # Report generation audit
            audit_entries.append({
                "timestamp": datetime.now(),
                "phase": "Report Generation",
                "action": "Comprehensive report generated",
                "report_type": report_data.get("report_type", "comprehensive"),
                "agent": "ReportAgent",
                "status": "completed"
            })
            
            # Compliance check audit
            audit_entries.append({
                "timestamp": datetime.now(),
                "phase": "Compliance",
                "action": "Compliance check completed",
                "compliance_status": "pending",
                "agent": "ComplianceAgent",
                "status": "completed"
            })
            
            # Store audit trail
            self.audit_trail.extend(audit_entries)
            
            return audit_entries
            
        except Exception as e:
            logger.error(f"Error generating audit trail for {symbol}: {str(e)}")
            return [{
                "timestamp": datetime.now(),
                "phase": "Error",
                "action": "Audit trail generation failed",
                "error": str(e),
                "agent": "ComplianceAgent",
                "status": "failed"
            }]
    
    async def _create_compliance_summary(self, compliance_results: Dict[str, Any]) -> ComplianceCheck:
        """
        Create comprehensive compliance summary.
        
        Args:
            compliance_results: All compliance check results
            
        Returns:
            ComplianceCheck: Compliance summary
        """
        try:
            logger.info("Creating compliance summary")
            
            # Extract bias detection results
            bias_detection = compliance_results.get("bias_detection", {})
            bias_detected = bias_detection.get("bias_detected", False)
            bias_score = bias_detection.get("bias_score", 0.0)
            
            # Extract regulatory compliance results
            regulatory_compliance = compliance_results.get("regulatory_compliance", {})
            regulatory_compliant = regulatory_compliance.get("compliant", False)
            
            # Extract fairness assessment results
            fairness_assessment = compliance_results.get("fairness_assessment", {})
            fairness_metrics = fairness_assessment.get("fairness_metrics", {})
            
            # Create compliance check
            compliance_check = ComplianceCheck(
                bias_detected=bias_detected,
                bias_score=bias_score,
                fairness_metrics=fairness_metrics,
                regulatory_compliance=regulatory_compliant,
                audit_trail=compliance_results.get("audit_trail", [])
            )
            
            return compliance_check
            
        except Exception as e:
            logger.error(f"Error creating compliance summary: {str(e)}")
            raise
    
    def _initialize_compliance_rules(self) -> Dict[str, Any]:
        """Initialize compliance rules and regulations."""
        return {
            "SEC": {
                "material_disclosure": True,
                "insider_trading": True,
                "fair_disclosure": True,
                "data_accuracy": True
            },
            "FINRA": {
                "suitability": True,
                "risk_disclosure": True,
                "conflict_disclosure": True,
                "data_verification": True
            },
            "General": {
                "bias_detection": True,
                "fairness_assessment": True,
                "audit_trail": True,
                "data_quality": True
            }
        }
    
    async def validate_input(self, **kwargs) -> bool:
        """
        Validate input parameters for the Compliance Agent.
        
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
        kwargs.setdefault("compliance_level", "standard")
        kwargs.setdefault("regulatory_framework", "SEC")
        
        return kwargs
    
    async def postprocess(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Postprocess compliance check results.
        
        Args:
            result: Raw compliance results
            
        Returns:
            Dict[str, Any]: Processed results
        """
        # Add metadata
        result["compliance_agent_version"] = "1.0.0"
        result["compliance_methods"] = ["Bias Detection", "Regulatory Compliance", "Data Quality", "Fairness Assessment"]
        result["processing_time"] = self.execution_time
        
        # Add compliance summary
        if "compliance_summary" in result:
            compliance_summary = result["compliance_summary"]
            result["compliance_status"] = {
                "overall_compliant": compliance_summary.regulatory_compliance,
                "bias_detected": compliance_summary.bias_detected,
                "fairness_score": np.mean(list(compliance_summary.fairness_metrics.values())) if compliance_summary.fairness_metrics else 0.0,
                "audit_entries": len(compliance_summary.audit_trail)
            }
        
        return result


# Export the agent
__all__ = ["ComplianceAgent"] 