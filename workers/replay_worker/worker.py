import asyncio
import json
import logging
import time
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Tuple
import aiohttp
import redis
from celery import Celery
import uuid

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configure Celery
celery_app = Celery(
    'replay_worker',
    broker='redis://localhost:6379/0',
    backend='redis://localhost:6379/1'
)

# Celery configuration
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=60 * 60,  # 60 minutes
    task_soft_time_limit=55 * 60,  # 55 minutes
    worker_prefetch_multiplier=1,
    task_acks_late=True,
)

class ReplayWorker:
    """Worker for replaying and analyzing fix executions"""
    
    def __init__(self):
        self.hub_url = "http://localhost:8000"
        self.ai_core_url = "http://localhost:8001"
        self.redis_client = redis.Redis(host='localhost', port=6379, db=0)
        
    async def replay_fix_execution(self, execution_id: str) -> Dict[str, Any]:
        """
        Replay a fix execution for analysis and learning
        
        Args:
            execution_id: ID of the fix execution to replay
            
        Returns:
            Replay analysis result
        """
        try:
            logger.info(f"Starting replay for fix execution {execution_id}")
            
            # Get execution data
            execution_data = await self._get_execution_data(execution_id)
            if not execution_data:
                raise ValueError(f"Execution data not found for {execution_id}")
            
            # Create replay session
            replay_session_id = str(uuid.uuid4())
            await self._create_replay_session(replay_session_id, execution_id)
            
            # Step 1: Analyze original execution context
            context_analysis = await self._analyze_execution_context(execution_data)
            
            # Step 2: Simulate the fix execution
            simulation_result = await self._simulate_fix_execution(execution_data)
            
            # Step 3: Compare expected vs actual results
            comparison_result = await self._compare_results(
                execution_data, simulation_result, context_analysis
            )
            
            # Step 4: Generate insights and recommendations
            insights = await self._generate_insights(
                execution_data, simulation_result, comparison_result
            )
            
            # Step 5: Store replay results
            replay_result = {
                "replay_session_id": replay_session_id,
                "original_execution_id": execution_id,
                "context_analysis": context_analysis,
                "simulation_result": simulation_result,
                "comparison_result": comparison_result,
                "insights": insights,
                "timestamp": datetime.utcnow().isoformat()
            }
            
            await self._store_replay_result(replay_session_id, replay_result)
            
            logger.info(f"Replay completed for execution {execution_id}")
            
            return replay_result
            
        except Exception as e:
            logger.error(f"Replay failed for execution {execution_id}: {str(e)}")
            return {
                "replay_session_id": None,
                "original_execution_id": execution_id,
                "status": "failed",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }
    
    async def _get_execution_data(self, execution_id: str) -> Optional[Dict[str, Any]]:
        """Get execution data from hub"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f"{self.hub_url}/api/v1/fixes/execution/{execution_id}",
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        logger.error(f"Failed to get execution data: {response.status}")
                        return None
                        
        except Exception as e:
            logger.error(f"Failed to fetch execution data: {str(e)}")
            return None
    
    async def _create_replay_session(self, replay_session_id: str, execution_id: str) -> None:
        """Create a replay session"""
        try:
            session_data = {
                "replay_session_id": replay_session_id,
                "original_execution_id": execution_id,
                "status": "running",
                "start_time": datetime.utcnow().isoformat()
            }
            
            self.redis_client.setex(
                f"replay_session:{replay_session_id}",
                3600,  # 1 hour TTL
                json.dumps(session_data)
            )
            
        except Exception as e:
            logger.error(f"Failed to create replay session: {str(e)}")
    
    async def _analyze_execution_context(self, execution_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze the context of the original execution"""
        try:
            # Extract system information from execution data
            system_info = execution_data.get("system_info", {})
            fix_details = execution_data.get("fix_details", {})
            
            context_analysis = {
                "system_platform": system_info.get("os", {}).get("name", "unknown"),
                "system_version": system_info.get("os", {}).get("version", "unknown"),
                "fix_category": fix_details.get("category", "unknown"),
                "fix_risk_level": fix_details.get("risk_level", "unknown"),
                "execution_timestamp": execution_data.get("start_time"),
                "execution_duration": self._calculate_duration(execution_data),
                "success_status": execution_data.get("status") == "completed",
                "error_occurred": execution_data.get("error_message") is not None
            }
            
            # Analyze environmental factors
            environmental_factors = await self._analyze_environmental_factors(system_info)
            context_analysis["environmental_factors"] = environmental_factors
            
            return context_analysis
            
        except Exception as e:
            logger.error(f"Failed to analyze execution context: {str(e)}")
            return {}
    
    async def _analyze_environmental_factors(self, system_info: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze environmental factors that might have affected the execution"""
        try:
            factors = {
                "system_load": self._assess_system_load(system_info),
                "network_stability": self._assess_network_stability(system_info),
                "disk_space": self._assess_disk_space(system_info),
                "memory_usage": self._assess_memory_usage(system_info)
            }
            
            return factors
            
        except Exception as e:
            logger.error(f"Failed to analyze environmental factors: {str(e)}")
            return {}
    
    def _assess_system_load(self, system_info: Dict[str, Any]) -> str:
        """Assess system load at time of execution"""
        performance = system_info.get("performance", {})
        cpu_usage = performance.get("cpu_usage", 0)
        
        if cpu_usage > 80:
            return "high"
        elif cpu_usage > 50:
            return "medium"
        else:
            return "low"
    
    def _assess_network_stability(self, system_info: Dict[str, Any]) -> str:
        """Assess network stability"""
        network = system_info.get("network", {})
        latency = network.get("latency", 0)
        
        if latency > 100:
            return "unstable"
        elif latency > 50:
            return "moderate"
        else:
            return "stable"
    
    def _assess_disk_space(self, system_info: Dict[str, Any]) -> str:
        """Assess available disk space"""
        hardware = system_info.get("hardware", {})
        disk_usage = hardware.get("disk_usage", 0)
        
        if disk_usage > 90:
            return "critical"
        elif disk_usage > 70:
            return "low"
        else:
            "adequate"
    
    def _assess_memory_usage(self, system_info: Dict[str, Any]) -> str:
        """Assess memory usage"""
        performance = system_info.get("performance", {})
        memory_usage = performance.get("memory_usage", 0)
        
        if memory_usage > 90:
            return "critical"
        elif memory_usage > 70:
            return "high"
        else:
            return "normal"
    
    def _calculate_duration(self, execution_data: Dict[str, Any]) -> float:
        """Calculate execution duration in seconds"""
        start_time = execution_data.get("start_time")
        end_time = execution_data.get("end_time")
        
        if start_time and end_time:
            start = datetime.fromisoformat(start_time)
            end = datetime.fromisoformat(end_time)
            return (end - start).total_seconds()
        
        return 0.0
    
    async def _simulate_fix_execution(self, execution_data: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate the fix execution in a controlled environment"""
        try:
            fix_id = execution_data.get("fix_id")
            parameters = execution_data.get("parameters", {})
            
            simulation_result = {
                "simulation_id": str(uuid.uuid4()),
                "fix_id": fix_id,
                "parameters": parameters,
                "steps_executed": [],
                "execution_log": [],
                "resource_usage": {},
                "side_effects": [],
                "success": True,
                "duration": 0.0,
                "timestamp": datetime.utcnow().isoformat()
            }
            
            # Simulate each step of the fix
            fix_steps = self._get_fix_steps(fix_id)
            start_time = time.time()
            
            for step in fix_steps:
                step_result = await self._simulate_step(step, parameters)
                simulation_result["steps_executed"].append(step_result)
                simulation_result["execution_log"].append(f"Executed step: {step}")
                
                # Check for failures
                if not step_result["success"]:
                    simulation_result["success"] = False
                    simulation_result["execution_log"].append(f"Step failed: {step_result['error']}")
                    break
            
            simulation_result["duration"] = time.time() - start_time
            
            # Simulate resource usage
            simulation_result["resource_usage"] = {
                "cpu_usage": 45 + (time.time() % 20),  # Simulated CPU usage
                "memory_usage": 30 + (time.time() % 15),  # Simulated memory usage
                "disk_io": 100 + (time.time() % 50),  # Simulated disk I/O
                "network_io": 50 + (time.time() % 30)  # Simulated network I/O
            }
            
            # Simulate potential side effects
            simulation_result["side_effects"] = self._simulate_side_effects(fix_id)
            
            return simulation_result
            
        except Exception as e:
            logger.error(f"Failed to simulate fix execution: {str(e)}")
            return {
                "simulation_id": str(uuid.uuid4()),
                "fix_id": execution_data.get("fix_id"),
                "success": False,
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }
    
    def _get_fix_steps(self, fix_id: str) -> List[str]:
        """Get steps for a specific fix"""
        fix_steps = {
            "network-reset": [
                "Backup network configuration",
                "Reset TCP/IP stack",
                "Reset Winsock catalog",
                "Flush DNS cache",
                "Renew DHCP lease",
                "Restart network services"
            ],
            "driver-reinstall": [
                "Identify problematic driver",
                "Download latest driver version",
                "Uninstall current driver",
                "Install new driver",
                "Verify driver installation",
                "Restart affected services"
            ],
            "system-file-check": [
                "Run system file checker",
                "Scan for corrupted files",
                "Repair system files",
                "Verify system integrity",
                "Generate repair report"
            ],
            "malware-scan": [
                "Update malware definitions",
                "Scan system memory",
                "Scan system files",
                "Scan registry entries",
                "Quarantine detected threats",
                "Generate scan report"
            ]
        }
        
        return fix_steps.get(fix_id, ["Generic fix step"])
    
    async def _simulate_step(self, step: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate execution of a single step"""
        try:
            # Simulate processing time
            await asyncio.sleep(0.5 + (time.time() % 1.0))
            
            # Simulate success/failure based on step complexity
            success_probability = 0.95  # 95% success rate for simulation
            success = time.random() < success_probability
            
            return {
                "step": step,
                "success": success,
                "duration": 0.5 + (time.time() % 1.0),
                "error": None if success else f"Simulated failure in step: {step}"
            }
            
        except Exception as e:
            return {
                "step": step,
                "success": False,
                "duration": 0.0,
                "error": str(e)
            }
    
    def _simulate_side_effects(self, fix_id: str) -> List[str]:
        """Simulate potential side effects of a fix"""
        side_effects_map = {
            "network-reset": ["Temporary network disconnect", "DHCP lease renewal"],
            "driver-reinstall": ["Device restart required", "Temporary loss of functionality"],
            "system-file-check": ["System restart may be required", "Temporary performance impact"],
            "malware-scan": ["High resource usage", "Temporary system slowdown"]
        }
        
        return side_effects_map.get(fix_id, ["Unknown side effects"])
    
    async def _compare_results(self,
                              original_execution: Dict[str, Any],
                              simulation_result: Dict[str, Any],
                              context_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Compare original execution with simulation results"""
        try:
            comparison = {
                "execution_success_match": (
                    original_execution.get("status") == "completed"
                ) == simulation_result["success"],
                "duration_comparison": {
                    "original": self._calculate_duration(original_execution),
                    "simulated": simulation_result["duration"],
                    "difference": abs(
                        self._calculate_duration(original_execution) - simulation_result["duration"]
                    )
                },
                "resource_usage_comparison": {
                    "original": original_execution.get("resource_usage", {}),
                    "simulated": simulation_result["resource_usage"],
                    "significant_differences": []
                },
                "step_execution_comparison": {
                    "original_steps": len(original_execution.get("steps", [])),
                    "simulated_steps": len(simulation_result["steps_executed"]),
                    "step_success_rate": {
                        "original": self._calculate_step_success_rate(original_execution),
                        "simulated": self._calculate_simulation_step_success_rate(simulation_result)
                    }
                },
                "environmental_impact": self._assess_environmental_impact(
                    simulation_result, context_analysis
                )
            }
            
            return comparison
            
        except Exception as e:
            logger.error(f"Failed to compare results: {str(e)}")
            return {}
    
    def _calculate_step_success_rate(self, execution_data: Dict[str, Any]) -> float:
        """Calculate step success rate for original execution"""
        steps = execution_data.get("steps", [])
        if not steps:
            return 0.0
        
        successful_steps = sum(1 for step in steps if step.get("success", False))
        return successful_steps / len(steps)
    
    def _calculate_simulation_step_success_rate(self, simulation_result: Dict[str, Any]) -> float:
        """Calculate step success rate for simulation"""
        steps = simulation_result.get("steps_executed", [])
        if not steps:
            return 0.0
        
        successful_steps = sum(1 for step in steps if step.get("success", False))
        return successful_steps / len(steps)
    
    def _assess_environmental_impact(self,
                                   simulation_result: Dict[str, Any],
                                   context_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Assess environmental impact of the fix"""
        try:
            resource_usage = simulation_result.get("resource_usage", {})
            
            impact = {
                "cpu_impact": "high" if resource_usage.get("cpu_usage", 0) > 70 else "low",
                "memory_impact": "high" if resource_usage.get("memory_usage", 0) > 70 else "low",
                "disk_impact": "medium",  # Most fixes have some disk impact
                "network_impact": "low"   # Most fixes have minimal network impact
            }
            
            return impact
            
        except Exception as e:
            logger.error(f"Failed to assess environmental impact: {str(e)}")
            return {}
    
    async def _generate_insights(self,
                                original_execution: Dict[str, Any],
                                simulation_result: Dict[str, Any],
                                comparison_result: Dict[str, Any]) -> Dict[str, Any]:
        """Generate insights from the replay analysis"""
        try:
            insights = {
                "execution_consistency": self._assess_execution_consistency(comparison_result),
                "performance_analysis": self._analyze_performance(comparison_result),
                "risk_assessment": self._assess_risk(simulation_result, comparison_result),
                "recommendations": self._generate_recommendations(
                    original_execution, simulation_result, comparison_result
                ),
                "learning_opportunities": self._identify_learning_opportunities(
                    original_execution, simulation_result, comparison_result
                )
            }
            
            return insights
            
        except Exception as e:
            logger.error(f"Failed to generate insights: {str(e)}")
            return {}
    
    def _assess_execution_consistency(self, comparison_result: Dict[str, Any]) -> str:
        """Assess consistency between original and simulated execution"""
        if comparison_result.get("execution_success_match"):
            return "high"
        elif comparison_result["step_execution_comparison"]["step_success_rate"]["simulated"] > 0.8:
            return "medium"
        else:
            return "low"
    
    def _analyze_performance(self, comparison_result: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze performance differences"""
        duration_comp = comparison_result["duration_comparison"]
        
        return {
            "duration_efficiency": self._categorize_difference(
                duration_comp["difference"], duration_comp["original"]
            ),
            "resource_efficiency": self._assess_resource_efficiency(
                comparison_result["resource_usage_comparison"]
            )
        }
    
    def _categorize_difference(self, difference: float, original: float) -> str:
        """Categorize the difference between values"""
        if original == 0:
            return "unknown"
        
        ratio = difference / original
        if ratio < 0.1:
            return "excellent"
        elif ratio < 0.3:
            return "good"
        elif ratio < 0.5:
            return "fair"
        else:
            return "poor"
    
    def _assess_resource_efficiency(self, resource_comparison: Dict[str, Any]) -> str:
        """Assess resource usage efficiency"""
        # This is a simplified assessment
        return "moderate"  # Could be enhanced with more sophisticated analysis
    
    def _assess_risk(self, simulation_result: Dict[str, Any], comparison_result: Dict[str, Any]) -> Dict[str, Any]:
        """Assess risk level of the fix"""
        side_effects = simulation_result.get("side_effects", [])
        success_rate = comparison_result["step_execution_comparison"]["step_success_rate"]["simulated"]
        
        return {
            "risk_level": "low" if success_rate > 0.9 and len(side_effects) < 2 else "medium",
            "side_effect_count": len(side_effects),
            "reliability_score": success_rate
        }
    
    def _generate_recommendations(self,
                                original_execution: Dict[str, Any],
                                simulation_result: Dict[str, Any],
                                comparison_result: Dict[str, Any]) -> List[str]:
        """Generate recommendations based on replay analysis"""
        recommendations = []
        
        # Check for consistency issues
        if not comparison_result.get("execution_success_match"):
            recommendations.append("Investigate execution consistency issues")
        
        # Check performance
        performance = comparison_result["performance_analysis"]
        if performance["duration_efficiency"] in ["poor", "fair"]:
            recommendations.append("Optimize fix execution time")
        
        # Check resource usage
        resource_usage = simulation_result.get("resource_usage", {})
        if resource_usage.get("cpu_usage", 0) > 80:
            recommendations.append("Consider reducing CPU usage during fix execution")
        
        # Check side effects
        side_effects = simulation_result.get("side_effects", [])
        if len(side_effects) > 2:
            recommendations.append("Minimize side effects of fix execution")
        
        # Add general recommendations
        recommendations.append("Continue monitoring fix performance")
        recommendations.append("Consider implementing rollback verification")
        
        return recommendations
    
    def _identify_learning_opportunities(self,
                                        original_execution: Dict[str, Any],
                                        simulation_result: Dict[str, Any],
                                        comparison_result: Dict[str, Any]) -> List[str]:
        """Identify learning opportunities from the replay"""
        opportunities = []
        
        # Check for patterns in failures
        if not comparison_result.get("execution_success_match"):
            opportunities.append("Pattern: Execution inconsistency detected")
        
        # Check resource usage patterns
        resource_usage = simulation_result.get("resource_usage", {})
        if resource_usage.get("memory_usage", 0) > 70:
            opportunities.append("Pattern: High memory usage during execution")
        
        # Check timing patterns
        duration_comp = comparison_result["duration_comparison"]
        if duration_comp["difference"] > duration_comp["original"] * 0.5:
            opportunities.append("Pattern: Execution time variance detected")
        
        # Add general learning opportunities
        opportunities.append("Opportunity: Improve fix reliability")
        opportunities.append("Opportunity: Enhance error handling")
        opportunities.append("Opportunity: Optimize resource utilization")
        
        return opportunities
    
    async def _store_replay_result(self, replay_session_id: str, result: Dict[str, Any]) -> None:
        """Store replay result in Redis"""
        try:
            # Update session status
            session_data = {
                "replay_session_id": replay_session_id,
                "status": "completed",
                "end_time": datetime.utcnow().isoformat()
            }
            
            self.redis_client.setex(
                f"replay_session:{replay_session_id}",
                86400,  # 24 hours TTL
                json.dumps(session_data)
            )
            
            # Store replay result
            self.redis_client.setex(
                f"replay_result:{replay_session_id}",
                86400 * 7,  # 7 days TTL
                json.dumps(result)
            )
            
        except Exception as e:
            logger.error(f"Failed to store replay result: {str(e)}")
    
    async def batch_replay_executions(self, execution_ids: List[str]) -> List[Dict[str, Any]]:
        """Replay multiple fix executions in batch"""
        results = []
        
        for execution_id in execution_ids:
            try:
                result = await self.replay_fix_execution(execution_id)
                results.append(result)
            except Exception as e:
                logger.error(f"Batch replay failed for {execution_id}: {str(e)}")
                results.append({
                    "original_execution_id": execution_id,
                    "status": "failed",
                    "error": str(e),
                    "timestamp": datetime.utcnow().isoformat()
                })
        
        return results
    
    async def get_replay_statistics(self, days: int = 7) -> Dict[str, Any]:
        """Get statistics about replay operations"""
        try:
            cutoff_time = datetime.utcnow() - timedelta(days=days)
            
            # Get all replay results
            result_keys = self.redis_client.keys("replay_result:*")
            
            total_replays = 0
            successful_replays = 0
            failed_replays = 0
            avg_duration = 0.0
            consistency_scores = []
            
            for key in result_keys:
                try:
                    result_data = json.loads(self.redis_client.get(key))
                    timestamp = datetime.fromisoformat(result_data["timestamp"])
                    
                    if timestamp >= cutoff_time:
                        total_replays += 1
                        
                        if result_data.get("status") == "failed":
                            failed_replays += 1
                        else:
                            successful_replays += 1
                            
                            # Calculate consistency score
                            comparison = result_data.get("comparison_result", {})
                            if comparison.get("execution_success_match"):
                                consistency_scores.append(1.0)
                            else:
                                step_success = comparison.get("step_execution_comparison", {}).get("step_success_rate", {})
                                simulated_rate = step_success.get("simulated", 0.0)
                                consistency_scores.append(simulated_rate)
                            
                            # Add duration
                            duration = result_data.get("simulation_result", {}).get("duration", 0.0)
                            avg_duration += duration
                            
                except Exception as e:
                    logger.error(f"Failed to process replay result {key}: {str(e)}")
            
            # Calculate averages
            if successful_replays > 0:
                avg_duration /= successful_replays
                avg_consistency = sum(consistency_scores) / len(consistency_scores) if consistency_scores else 0.0
            else:
                avg_consistency = 0.0
            
            return {
                "period_days": days,
                "total_replays": total_replays,
                "successful_replays": successful_replays,
                "failed_replays": failed_replays,
                "success_rate": successful_replays / total_replays if total_replays > 0 else 0.0,
                "average_duration": avg_duration,
                "average_consistency_score": avg_consistency,
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Failed to get replay statistics: {str(e)}")
            return {}

# Celery tasks
@celery_app.task(bind=True)
def replay_fix_execution_task(self, execution_id: str):
    """Celery task for replaying fix executions"""
    worker = ReplayWorker()
    
    try:
        # Run the async task in a sync context
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        result = loop.run_until_complete(worker.replay_fix_execution(execution_id))
        
        return result
        
    except Exception as e:
        logger.error(f"Celery replay task failed: {str(e)}")
        return {
            "original_execution_id": execution_id,
            "status": "failed",
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat()
        }

@celery_app.task
def batch_replay_executions_task(execution_ids: List[str]):
    """Celery task for batch replaying fix executions"""
    worker = ReplayWorker()
    
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        results = loop.run_until_complete(worker.batch_replay_executions(execution_ids))
        
        return {
            "batch_id": str(uuid.uuid4()),
            "execution_count": len(execution_ids),
            "results": results,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Celery batch replay task failed: {str(e)}")
        return {
            "batch_id": str(uuid.uuid4()),
            "execution_count": len(execution_ids),
            "status": "failed",
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat()
        }

@celery_app.task
def get_replay_statistics_task(days: int = 7):
    """Celery task for getting replay statistics"""
    worker = ReplayWorker()
    
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        stats = loop.run_until_complete(worker.get_replay_statistics(days))
        
        return stats
        
    except Exception as e:
        logger.error(f"Celery statistics task failed: {str(e)}")
        return {
            "status": "failed",
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat()
        }

# Periodic tasks
celery_app.conf.beat_schedule = {
    'cleanup-old-replays': {
        'task': 'replay_worker.cleanup_old_replays_task',
        'schedule': crontab(minute=0, hour=3),  # Daily at 3 AM
    },
}

@celery_app.task
def cleanup_old_replays_task():
    """Clean up old replay records"""
    worker = ReplayWorker()
    
    try:
        cutoff_time = datetime.utcnow() - timedelta(days=30)  # Keep 30 days
        
        # Get all replay keys
        session_keys = worker.redis_client.keys("replay_session:*")
        result_keys = worker.redis_client.keys("replay_result:*")
        
        cleaned_count = 0
        
        for key in session_keys + result_keys:
            try:
                data = json.loads(worker.redis_client.get(key))
                timestamp = datetime.fromisoformat(data["timestamp"])
                
                if timestamp < cutoff_time:
                    worker.redis_client.delete(key)
                    cleaned_count += 1
                    
            except Exception as e:
                logger.error(f"Failed to cleanup replay record {key}: {str(e)}")
        
        return {
            "status": "completed",
            "cleaned_count": cleaned_count,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Celery cleanup task failed: {str(e)}")
        return {
            "status": "failed",
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat()
        }

if __name__ == "__main__":
    # Start the Celery worker
    celery_app.start()