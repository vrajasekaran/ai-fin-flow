"""
Performance optimization utilities for FinFlow AI Agents.

This module provides caching, connection pooling, and other optimization
techniques to improve the performance of the multi-agent system.
"""

import asyncio
import functools
import hashlib
import json
import time
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Union

import redis
from loguru import logger


class CacheManager:
    """
    Cache manager for optimizing agent performance.
    
    Provides caching for:
    - API responses
    - Analysis results
    - Financial data
    - Agent outputs
    """
    
    def __init__(self, redis_url: str = "redis://localhost:6379"):
        """Initialize cache manager."""
        self.redis_url = redis_url
        self.redis_client = None
        self._connect_redis()
        
        # Cache configuration
        self.default_ttl = 3600  # 1 hour
        self.cache_prefixes = {
            "financial_data": "fin_data",
            "analysis_results": "analysis",
            "agent_outputs": "agent",
            "api_responses": "api",
            "vector_search": "vector"
        }
        
        logger.info("CacheManager initialized")
    
    def _connect_redis(self):
        """Connect to Redis."""
        try:
            self.redis_client = redis.from_url(self.redis_url, decode_responses=True)
            self.redis_client.ping()
            logger.info("Connected to Redis cache")
        except Exception as e:
            logger.warning(f"Redis connection failed: {e}. Using in-memory cache.")
            self.redis_client = None
    
    def _generate_cache_key(self, prefix: str, identifier: str, **kwargs) -> str:
        """Generate a cache key."""
        # Create a hash of additional parameters
        param_hash = hashlib.md5(json.dumps(kwargs, sort_keys=True).encode()).hexdigest()[:8]
        return f"{prefix}:{identifier}:{param_hash}"
    
    async def get(self, prefix: str, identifier: str, **kwargs) -> Optional[Any]:
        """Get value from cache."""
        if not self.redis_client:
            return None
        
        try:
            key = self._generate_cache_key(prefix, identifier, **kwargs)
            value = self.redis_client.get(key)
            
            if value:
                logger.debug(f"Cache hit for key: {key}")
                return json.loads(value)
            else:
                logger.debug(f"Cache miss for key: {key}")
                return None
                
        except Exception as e:
            logger.error(f"Cache get error: {e}")
            return None
    
    async def set(self, prefix: str, identifier: str, value: Any, ttl: int = None, **kwargs):
        """Set value in cache."""
        if not self.redis_client:
            return
        
        try:
            key = self._generate_cache_key(prefix, identifier, **kwargs)
            ttl = ttl or self.default_ttl
            
            self.redis_client.setex(
                key,
                ttl,
                json.dumps(value, default=str)
            )
            
            logger.debug(f"Cached value for key: {key} (TTL: {ttl}s)")
            
        except Exception as e:
            logger.error(f"Cache set error: {e}")
    
    async def delete(self, prefix: str, identifier: str, **kwargs):
        """Delete value from cache."""
        if not self.redis_client:
            return
        
        try:
            key = self._generate_cache_key(prefix, identifier, **kwargs)
            self.redis_client.delete(key)
            logger.debug(f"Deleted cache key: {key}")
            
        except Exception as e:
            logger.error(f"Cache delete error: {e}")
    
    async def clear_prefix(self, prefix: str):
        """Clear all keys with a specific prefix."""
        if not self.redis_client:
            return
        
        try:
            pattern = f"{prefix}:*"
            keys = self.redis_client.keys(pattern)
            
            if keys:
                self.redis_client.delete(*keys)
                logger.info(f"Cleared {len(keys)} cache keys with prefix: {prefix}")
            
        except Exception as e:
            logger.error(f"Cache clear error: {e}")
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        if not self.redis_client:
            return {"status": "disabled"}
        
        try:
            info = self.redis_client.info()
            return {
                "status": "connected",
                "total_keys": info.get("db0", {}).get("keys", 0),
                "memory_usage": info.get("used_memory_human", "N/A"),
                "hit_rate": info.get("keyspace_hits", 0) / max(info.get("keyspace_misses", 1), 1)
            }
        except Exception as e:
            logger.error(f"Cache stats error: {e}")
            return {"status": "error", "error": str(e)}


class ConnectionPool:
    """
    Connection pool for managing external API connections.
    
    Optimizes connection reuse and provides connection pooling
    for external API calls.
    """
    
    def __init__(self, max_connections: int = 10):
        """Initialize connection pool."""
        self.max_connections = max_connections
        self.active_connections = 0
        self.connection_semaphore = asyncio.Semaphore(max_connections)
        self.connection_times = {}
        
        logger.info(f"ConnectionPool initialized with max {max_connections} connections")
    
    async def acquire_connection(self, identifier: str = "default") -> bool:
        """Acquire a connection from the pool."""
        try:
            await self.connection_semaphore.acquire()
            self.active_connections += 1
            self.connection_times[identifier] = time.time()
            
            logger.debug(f"Acquired connection: {identifier} (active: {self.active_connections})")
            return True
            
        except Exception as e:
            logger.error(f"Connection acquisition error: {e}")
            return False
    
    def release_connection(self, identifier: str = "default"):
        """Release a connection back to the pool."""
        try:
            self.active_connections = max(0, self.active_connections - 1)
            
            if identifier in self.connection_times:
                duration = time.time() - self.connection_times[identifier]
                logger.debug(f"Released connection: {identifier} (duration: {duration:.2f}s)")
                del self.connection_times[identifier]
            
            self.connection_semaphore.release()
            
        except Exception as e:
            logger.error(f"Connection release error: {e}")
    
    def get_pool_stats(self) -> Dict[str, Any]:
        """Get connection pool statistics."""
        return {
            "max_connections": self.max_connections,
            "active_connections": self.active_connections,
            "available_connections": self.max_connections - self.active_connections,
            "utilization": self.active_connections / self.max_connections
        }


class PerformanceMonitor:
    """
    Performance monitoring and optimization.
    
    Tracks performance metrics and provides optimization recommendations.
    """
    
    def __init__(self):
        """Initialize performance monitor."""
        self.metrics = {
            "api_calls": {},
            "agent_execution_times": {},
            "cache_hit_rates": {},
            "error_rates": {},
            "memory_usage": []
        }
        self.start_time = time.time()
        
        logger.info("PerformanceMonitor initialized")
    
    def record_api_call(self, endpoint: str, duration: float, success: bool):
        """Record API call metrics."""
        if endpoint not in self.metrics["api_calls"]:
            self.metrics["api_calls"][endpoint] = {
                "total_calls": 0,
                "successful_calls": 0,
                "failed_calls": 0,
                "total_duration": 0,
                "avg_duration": 0,
                "min_duration": float('inf'),
                "max_duration": 0
            }
        
        metric = self.metrics["api_calls"][endpoint]
        metric["total_calls"] += 1
        metric["total_duration"] += duration
        
        if success:
            metric["successful_calls"] += 1
        else:
            metric["failed_calls"] += 1
        
        # Update statistics
        metric["avg_duration"] = metric["total_duration"] / metric["total_calls"]
        metric["min_duration"] = min(metric["min_duration"], duration)
        metric["max_duration"] = max(metric["max_duration"], duration)
    
    def record_agent_execution(self, agent_name: str, duration: float, success: bool):
        """Record agent execution metrics."""
        if agent_name not in self.metrics["agent_execution_times"]:
            self.metrics["agent_execution_times"][agent_name] = {
                "total_executions": 0,
                "successful_executions": 0,
                "failed_executions": 0,
                "total_duration": 0,
                "avg_duration": 0,
                "min_duration": float('inf'),
                "max_duration": 0
            }
        
        metric = self.metrics["agent_execution_times"][agent_name]
        metric["total_executions"] += 1
        metric["total_duration"] += duration
        
        if success:
            metric["successful_executions"] += 1
        else:
            metric["failed_executions"] += 1
        
        # Update statistics
        metric["avg_duration"] = metric["total_duration"] / metric["total_executions"]
        metric["min_duration"] = min(metric["min_duration"], duration)
        metric["max_duration"] = max(metric["max_duration"], duration)
    
    def record_cache_hit(self, cache_type: str, hit: bool):
        """Record cache hit/miss metrics."""
        if cache_type not in self.metrics["cache_hit_rates"]:
            self.metrics["cache_hit_rates"][cache_type] = {
                "hits": 0,
                "misses": 0,
                "hit_rate": 0
            }
        
        metric = self.metrics["cache_hit_rates"][cache_type]
        
        if hit:
            metric["hits"] += 1
        else:
            metric["misses"] += 1
        
        total = metric["hits"] + metric["misses"]
        metric["hit_rate"] = metric["hits"] / total if total > 0 else 0.0
    
    def record_error(self, error_type: str):
        """Record error metrics."""
        if error_type not in self.metrics["error_rates"]:
            self.metrics["error_rates"][error_type] = 0
        
        self.metrics["error_rates"][error_type] += 1
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get performance summary."""
        uptime = time.time() - self.start_time
        
        # Calculate overall statistics
        total_api_calls = sum(m["total_calls"] for m in self.metrics["api_calls"].values())
        total_agent_executions = sum(m["total_executions"] for m in self.metrics["agent_execution_times"].values())
        
        avg_api_duration = 0
        if total_api_calls > 0:
            total_api_duration = sum(m["total_duration"] for m in self.metrics["api_calls"].values())
            avg_api_duration = total_api_duration / total_api_calls
        
        avg_agent_duration = 0
        if total_agent_executions > 0:
            total_agent_duration = sum(m["total_duration"] for m in self.metrics["agent_execution_times"].values())
            avg_agent_duration = total_agent_duration / total_agent_executions
        
        return {
            "uptime_seconds": uptime,
            "uptime_human": str(timedelta(seconds=int(uptime))),
            "total_api_calls": total_api_calls,
            "total_agent_executions": total_agent_executions,
            "avg_api_duration": avg_api_duration,
            "avg_agent_duration": avg_agent_duration,
            "cache_hit_rates": self.metrics["cache_hit_rates"],
            "error_rates": self.metrics["error_rates"],
            "detailed_metrics": self.metrics
        }
    
    def get_optimization_recommendations(self) -> List[str]:
        """Get optimization recommendations based on metrics."""
        recommendations = []
        
        # Check API performance
        for endpoint, metrics in self.metrics["api_calls"].items():
            if metrics["avg_duration"] > 5.0:  # More than 5 seconds
                recommendations.append(f"Consider caching for slow API endpoint: {endpoint}")
            
            if metrics["failed_calls"] / metrics["total_calls"] > 0.1:  # More than 10% failure rate
                recommendations.append(f"High failure rate for API endpoint: {endpoint}")
        
        # Check agent performance
        for agent_name, metrics in self.metrics["agent_execution_times"].items():
            if metrics["avg_duration"] > 30.0:  # More than 30 seconds
                recommendations.append(f"Consider optimizing slow agent: {agent_name}")
            
            if metrics["failed_executions"] / metrics["total_executions"] > 0.05:  # More than 5% failure rate
                recommendations.append(f"High failure rate for agent: {agent_name}")
        
        # Check cache performance
        for cache_type, metrics in self.metrics["cache_hit_rates"].items():
            if metrics["hit_rate"] < 0.5:  # Less than 50% hit rate
                recommendations.append(f"Low cache hit rate for {cache_type}, consider adjusting cache strategy")
        
        # Check error rates
        total_errors = sum(self.metrics["error_rates"].values())
        if total_errors > 100:  # More than 100 errors
            recommendations.append("High error rate detected, review error handling and retry logic")
        
        return recommendations


def cache_result(prefix: str, ttl: int = 3600):
    """
    Decorator for caching function results.
    
    Args:
        prefix: Cache key prefix
        ttl: Time to live in seconds
    """
    def decorator(func):
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            # Create cache manager instance
            cache_manager = CacheManager()
            
            # Generate cache key from function name and arguments
            args_str = str(args) + str(sorted(kwargs.items()))
            cache_key = f"{func.__name__}:{hash(args_str)}"
            
            # Try to get from cache
            cached_result = await cache_manager.get(prefix, cache_key, **kwargs)
            if cached_result is not None:
                return cached_result
            
            # Execute function and cache result
            result = await func(*args, **kwargs)
            await cache_manager.set(prefix, cache_key, result, ttl, **kwargs)
            
            return result
        return wrapper
    return decorator


def monitor_performance(func):
    """
    Decorator for monitoring function performance.
    
    Records execution time and success/failure metrics.
    """
    @functools.wraps(func)
    async def wrapper(*args, **kwargs):
        monitor = PerformanceMonitor()
        start_time = time.time()
        
        try:
            result = await func(*args, **kwargs)
            duration = time.time() - start_time
            
            # Record successful execution
            monitor.record_agent_execution(func.__name__, duration, True)
            
            return result
            
        except Exception as e:
            duration = time.time() - start_time
            
            # Record failed execution
            monitor.record_agent_execution(func.__name__, duration, False)
            monitor.record_error(type(e).__name__)
            
            raise
    
    return wrapper


# Global instances
cache_manager = CacheManager()
connection_pool = ConnectionPool()
performance_monitor = PerformanceMonitor()


# Export classes and functions
__all__ = [
    "CacheManager",
    "ConnectionPool", 
    "PerformanceMonitor",
    "cache_result",
    "monitor_performance",
    "cache_manager",
    "connection_pool",
    "performance_monitor"
] 