"""
Base agent class for FinFlow AI Agents.

This module provides the foundation for all agents in the system,
including common functionality, error handling, and logging.
"""

import asyncio
import time
import uuid
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Dict, List, Optional, Union

from loguru import logger
from pydantic import BaseModel

from config.settings import settings
from core.models import AgentResult, AgentStatus


class BaseAgent(ABC):
    """
    Base class for all agents in the FinFlow AI system.
    
    This class provides common functionality including:
    - Error handling and retries
    - Logging and monitoring
    - Result formatting
    - Performance tracking
    - Compliance checks
    """
    
    def __init__(self, name: str, description: str = ""):
        """
        Initialize the base agent.
        
        Args:
            name: Agent name
            description: Agent description
        """
        self.name = name
        self.description = description
        self.agent_id = str(uuid.uuid4())
        self.status = AgentStatus.IDLE
        self.start_time: Optional[datetime] = None
        self.end_time: Optional[datetime] = None
        self.execution_time: Optional[float] = None
        self.error_count = 0
        self.max_retries = settings.max_agent_retries
        self.timeout = settings.agent_timeout
        
        logger.info(f"Initialized agent: {self.name} (ID: {self.agent_id})")
    
    async def execute(self, **kwargs) -> AgentResult:
        """
        Execute the agent with error handling and retries.
        
        Args:
            **kwargs: Arguments to pass to the agent's process method
            
        Returns:
            AgentResult: Result of the agent execution
        """
        self.start_time = datetime.now()
        self.status = AgentStatus.RUNNING
        
        logger.info(f"Starting agent execution: {self.name}")
        
        try:
            # Execute the agent's main logic
            result_data = await self._execute_with_timeout(**kwargs)
            
            # Mark as completed
            self.status = AgentStatus.COMPLETED
            self.end_time = datetime.now()
            self.execution_time = (self.end_time - self.start_time).total_seconds()
            
            logger.info(f"Agent completed successfully: {self.name} (Time: {self.execution_time:.2f}s)")
            
            return AgentResult(
                agent_name=self.name,
                status=self.status,
                data=result_data,
                execution_time=self.execution_time,
                timestamp=self.end_time
            )
            
        except Exception as e:
            # Handle errors with retries
            return await self._handle_error(e, **kwargs)
    
    async def _execute_with_timeout(self, **kwargs) -> Dict[str, Any]:
        """
        Execute the agent with timeout protection.
        
        Args:
            **kwargs: Arguments for the agent
            
        Returns:
            Dict[str, Any]: Agent result data
            
        Raises:
            TimeoutError: If execution exceeds timeout
        """
        try:
            return await asyncio.wait_for(
                self.process(**kwargs),
                timeout=self.timeout
            )
        except asyncio.TimeoutError:
            raise TimeoutError(f"Agent {self.name} execution timed out after {self.timeout}s")
    
    async def _handle_error(self, error: Exception, **kwargs) -> AgentResult:
        """
        Handle agent execution errors with retry logic.
        
        Args:
            error: The exception that occurred
            **kwargs: Original arguments for retry
            
        Returns:
            AgentResult: Error result or retry result
        """
        self.error_count += 1
        error_msg = f"Agent {self.name} error: {str(error)}"
        logger.error(error_msg)
        
        # Check if we should retry
        if self.error_count <= self.max_retries:
            logger.warning(f"Retrying agent {self.name} (Attempt {self.error_count}/{self.max_retries})")
            
            # Wait before retry (exponential backoff)
            await asyncio.sleep(2 ** self.error_count)
            
            # Reset status and try again
            self.status = AgentStatus.RUNNING
            return await self.execute(**kwargs)
        
        # Max retries exceeded
        self.status = AgentStatus.FAILED
        self.end_time = datetime.now()
        self.execution_time = (self.end_time - self.start_time).total_seconds()
        
        logger.error(f"Agent {self.name} failed after {self.max_retries} retries")
        
        return AgentResult(
            agent_name=self.name,
            status=self.status,
            error=str(error),
            execution_time=self.execution_time,
            timestamp=self.end_time
        )
    
    @abstractmethod
    async def process(self, **kwargs) -> Dict[str, Any]:
        """
        Main processing logic for the agent.
        
        This method must be implemented by each agent subclass.
        
        Args:
            **kwargs: Input parameters for the agent
            
        Returns:
            Dict[str, Any]: Agent output data
        """
        pass
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get current agent status.
        
        Returns:
            Dict[str, Any]: Agent status information
        """
        return {
            "agent_id": self.agent_id,
            "name": self.name,
            "description": self.description,
            "status": self.status,
            "error_count": self.error_count,
            "execution_time": self.execution_time,
            "start_time": self.start_time,
            "end_time": self.end_time
        }
    
    def reset(self):
        """Reset agent state for reuse."""
        self.status = AgentStatus.IDLE
        self.start_time = None
        self.end_time = None
        self.execution_time = None
        self.error_count = 0
        logger.info(f"Reset agent: {self.name}")
    
    async def validate_input(self, **kwargs) -> bool:
        """
        Validate input parameters.
        
        Args:
            **kwargs: Input parameters to validate
            
        Returns:
            bool: True if input is valid
        """
        # Default implementation - subclasses can override
        return True
    
    async def preprocess(self, **kwargs) -> Dict[str, Any]:
        """
        Preprocess input data before main processing.
        
        Args:
            **kwargs: Raw input parameters
            
        Returns:
            Dict[str, Any]: Preprocessed data
        """
        # Default implementation - subclasses can override
        return kwargs
    
    async def postprocess(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Postprocess agent results.
        
        Args:
            result: Raw agent result
            
        Returns:
            Dict[str, Any]: Processed result
        """
        # Default implementation - subclasses can override
        return result
    
    def __str__(self) -> str:
        """String representation of the agent."""
        return f"{self.name} (ID: {self.agent_id}, Status: {self.status})"
    
    def __repr__(self) -> str:
        """Detailed string representation of the agent."""
        return f"<{self.__class__.__name__}(name='{self.name}', status='{self.status}')>"


class AgentConfig(BaseModel):
    """
    Configuration for agent initialization.
    
    Attributes:
        name: Agent name
        description: Agent description
        max_retries: Maximum retry attempts
        timeout: Execution timeout in seconds
        enabled: Whether the agent is enabled
    """
    name: str
    description: str = ""
    max_retries: int = 3
    timeout: int = 300
    enabled: bool = True


# Export classes
__all__ = ["BaseAgent", "AgentConfig"] 