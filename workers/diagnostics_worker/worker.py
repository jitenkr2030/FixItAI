import asyncio
import json
import logging
import time
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
import aiohttp
import redis
from celery import Celery
from celery.schedules import crontab

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configure Celery
celery_app = Celery(
    'diagnostics_worker',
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
    task_time_limit=30 * 60,  # 30 minutes
    task_soft_time_limit=25 * 60,  # 25 minutes
    worker_prefetch_multiplier=1,
    task_acks_late=True,
)

class DiagnosticsWorker:
    """Worker for processing diagnostic tasks"""
    
    def __init__(self):
        self.hub_url = "http://localhost:8000"
        self.ai_core_url = "http://localhost:8001"
        self.redis_client = redis.Redis(host='localhost', port=6379, db=0)
        
    async def process_diagnosis_request(self, diagnosis_id: str, agent_id: str, issue_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process a diagnosis request from an agent
        
        Args:
            diagnosis_id: Unique identifier for the diagnosis
            agent_id: Agent ID that requested the diagnosis
            issue_data: Issue data including description and system info
            
        Returns:
            Diagnosis result
        """
        try:
            logger.info(f"Processing diagnosis request {diagnosis_id} for agent {agent_id}")
            
            # Update diagnosis status
            await self._update_diagnosis_status(diagnosis_id, "processing")
            
            # Extract issue information
            issue_description = issue_data.get("issue_description", "")
            system_info = issue_data.get("system_info", {})
            screenshot_data = issue_data.get("screenshot_data")
            
            # Step 1: Analyze screenshot if available
            vision_result = None
            ocr_result = None
            
            if screenshot_data:
                vision_result = await self._analyze_screenshot(screenshot_data)
                ocr_result = await self._extract_text_from_screenshot(screenshot_data)
            
            # Step 2: Perform AI-based analysis
            ai_analysis = await self._perform_ai_analysis(
                issue_description=issue_description,
                system_info=system_info,
                vision_result=vision_result,
                ocr_result=ocr_result
            )
            
            # Step 3: Correlate results and generate recommendations
            final_diagnosis = await self._correlate_results(
                ai_analysis=ai_analysis,
                vision_result=vision_result,
                ocr_result=ocr_result,
                system_info=system_info
            )
            
            # Step 4: Update diagnosis status and store results
            await self._update_diagnosis_status(diagnosis_id, "completed")
            await self._store_diagnosis_result(diagnosis_id, final_diagnosis)
            
            logger.info(f"Diagnosis {diagnosis_id} completed successfully")
            
            return {
                "diagnosis_id": diagnosis_id,
                "status": "completed",
                "result": final_diagnosis,
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Diagnosis processing failed for {diagnosis_id}: {str(e)}")
            await self._update_diagnosis_status(diagnosis_id, "failed")
            
            return {
                "diagnosis_id": diagnosis_id,
                "status": "failed",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }
    
    async def _analyze_screenshot(self, screenshot_data: str) -> Dict[str, Any]:
        """Analyze screenshot using AI vision services"""
        try:
            async with aiohttp.ClientSession() as session:
                payload = {
                    "image_data": screenshot_data,
                    "analysis_type": "error_detection"
                }
                
                async with session.post(
                    f"{self.ai_core_url}/vision/analyze",
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        logger.error(f"Vision analysis failed: {response.status}")
                        return {}
                        
        except Exception as e:
            logger.error(f"Screenshot analysis failed: {str(e)}")
            return {}
    
    async def _extract_text_from_screenshot(self, screenshot_data: str) -> Dict[str, Any]:
        """Extract text from screenshot using OCR"""
        try:
            async with aiohttp.ClientSession() as session:
                payload = {
                    "image_data": screenshot_data,
                    "languages": ["en"]
                }
                
                async with session.post(
                    f"{self.ai_core_url}/ocr/extract",
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        logger.error(f"OCR extraction failed: {response.status}")
                        return {}
                        
        except Exception as e:
            logger.error(f"OCR extraction failed: {str(e)}")
            return {}
    
    async def _perform_ai_analysis(self, 
                                 issue_description: str,
                                 system_info: Dict[str, Any],
                                 vision_result: Dict[str, Any] = None,
                                 ocr_result: Dict[str, Any] = None) -> Dict[str, Any]:
        """Perform AI-based analysis using LLM"""
        try:
            async with aiohttp.ClientSession() as session:
                # Prepare context for AI analysis
                screenshot_context = ""
                if vision_result:
                    screenshot_context += f"Vision Analysis: {json.dumps(vision_result)}\n"
                if ocr_result:
                    screenshot_context += f"OCR Text: {ocr_result.get('extracted_text', '')}\n"
                
                payload = {
                    "issue_description": issue_description,
                    "system_info": system_info,
                    "screenshot_context": screenshot_context
                }
                
                async with session.post(
                    f"{self.hub_url}/api/v1/diagnostics/analyze",
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=60)
                ) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        logger.error(f"AI analysis failed: {response.status}")
                        return {}
                        
        except Exception as e:
            logger.error(f"AI analysis failed: {str(e)}")
            return {}
    
    async def _correlate_results(self,
                                ai_analysis: Dict[str, Any],
                                vision_result: Dict[str, Any] = None,
                                ocr_result: Dict[str, Any] = None,
                                system_info: Dict[str, Any] = None) -> Dict[str, Any]:
        """Correlate results from different analysis methods"""
        
        correlated_result = {
            "primary_diagnosis": ai_analysis.get("problem", "Unknown issue"),
            "root_cause": ai_analysis.get("root_cause", "Unknown cause"),
            "confidence": ai_analysis.get("confidence", 0.5),
            "category": ai_analysis.get("category", "general"),
            "recommended_fixes": ai_analysis.get("recommended_fixes", []),
            "estimated_time": ai_analysis.get("estimated_time", "Unknown"),
            "evidence": {
                "ai_analysis": ai_analysis,
                "vision_analysis": vision_result,
                "ocr_analysis": ocr_result,
                "system_context": system_info
            },
            "correlation_score": self._calculate_correlation_score(
                ai_analysis, vision_result, ocr_result
            )
        }
        
        return correlated_result
    
    def _calculate_correlation_score(self,
                                   ai_analysis: Dict[str, Any],
                                   vision_result: Dict[str, Any] = None,
                                   ocr_result: Dict[str, Any] = None) -> float:
        """Calculate correlation score between different analysis methods"""
        score = 0.5  # Base score
        
        # Add points for vision analysis if available and relevant
        if vision_result and vision_result.get("error_detected"):
            score += 0.2
        
        # Add points for OCR analysis if available and relevant
        if ocr_result:
            ocr_text = ocr_result.get("extracted_text", "").lower()
            if any(keyword in ocr_text for keyword in ["error", "failed", "connection", "driver"]):
                score += 0.2
        
        # Add points for AI analysis confidence
        ai_confidence = ai_analysis.get("confidence", 0.5)
        score += (ai_confidence - 0.5) * 0.2
        
        return min(score, 1.0)  # Cap at 1.0
    
    async def _update_diagnosis_status(self, diagnosis_id: str, status: str) -> None:
        """Update diagnosis status in Redis"""
        try:
            status_data = {
                "diagnosis_id": diagnosis_id,
                "status": status,
                "timestamp": datetime.utcnow().isoformat()
            }
            
            self.redis_client.setex(
                f"diagnosis_status:{diagnosis_id}",
                3600,  # 1 hour TTL
                json.dumps(status_data)
            )
            
        except Exception as e:
            logger.error(f"Failed to update diagnosis status: {str(e)}")
    
    async def _store_diagnosis_result(self, diagnosis_id: str, result: Dict[str, Any]) -> None:
        """Store diagnosis result in Redis"""
        try:
            result_data = {
                "diagnosis_id": diagnosis_id,
                "result": result,
                "timestamp": datetime.utcnow().isoformat()
            }
            
            self.redis_client.setex(
                f"diagnosis_result:{diagnosis_id}",
                86400,  # 24 hours TTL
                json.dumps(result_data)
            )
            
        except Exception as e:
            logger.error(f"Failed to store diagnosis result: {str(e)}")
    
    async def process_pending_diagnoses(self) -> None:
        """Process all pending diagnosis requests"""
        try:
            # Get pending diagnoses from Redis
            pending_keys = self.redis_client.keys("diagnosis_pending:*")
            
            for key in pending_keys:
                try:
                    diagnosis_data = json.loads(self.redis_client.get(key))
                    
                    # Process the diagnosis
                    await self.process_diagnosis_request(
                        diagnosis_id=diagnosis_data["diagnosis_id"],
                        agent_id=diagnosis_data["agent_id"],
                        issue_data=diagnosis_data["issue_data"]
                    )
                    
                    # Remove from pending queue
                    self.redis_client.delete(key)
                    
                except Exception as e:
                    logger.error(f"Failed to process pending diagnosis {key}: {str(e)}")
                    
        except Exception as e:
            logger.error(f"Failed to process pending diagnoses: {str(e)}")
    
    async def cleanup_old_diagnoses(self) -> None:
        """Clean up old diagnosis records"""
        try:
            # Find diagnosis records older than 7 days
            cutoff_time = datetime.utcnow() - timedelta(days=7)
            
            # Get all diagnosis result keys
            result_keys = self.redis_client.keys("diagnosis_result:*")
            status_keys = self.redis_client.keys("diagnosis_status:*")
            
            for key in result_keys + status_keys:
                try:
                    data = json.loads(self.redis_client.get(key))
                    timestamp = datetime.fromisoformat(data["timestamp"])
                    
                    if timestamp < cutoff_time:
                        self.redis_client.delete(key)
                        logger.info(f"Cleaned up old diagnosis record: {key}")
                        
                except Exception as e:
                    logger.error(f"Failed to cleanup diagnosis record {key}: {str(e)}")
                    
        except Exception as e:
            logger.error(f"Failed to cleanup old diagnoses: {str(e)}")

# Celery tasks
@celery_app.task(bind=True)
def process_diagnosis_task(self, diagnosis_id: str, agent_id: str, issue_data: Dict[str, Any]):
    """Celery task for processing diagnosis requests"""
    worker = DiagnosticsWorker()
    
    try:
        # Run the async task in a sync context
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        result = loop.run_until_complete(
            worker.process_diagnosis_request(diagnosis_id, agent_id, issue_data)
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Celery diagnosis task failed: {str(e)}")
        return {
            "diagnosis_id": diagnosis_id,
            "status": "failed",
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat()
        }

@celery_app.task
def cleanup_old_diagnoses_task():
    """Celery task for cleaning up old diagnosis records"""
    worker = DiagnosticsWorker()
    
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        loop.run_until_complete(worker.cleanup_old_diagnoses())
        
        return {"status": "completed", "timestamp": datetime.utcnow().isoformat()}
        
    except Exception as e:
        logger.error(f"Celery cleanup task failed: {str(e)}")
        return {"status": "failed", "error": str(e)}

# Periodic tasks
celery_app.conf.beat_schedule = {
    'cleanup-old-diagnoses': {
        'task': 'diagnostics_worker.cleanup_old_diagnoses_task',
        'schedule': crontab(minute=0, hour=2),  # Daily at 2 AM
    },
}

if __name__ == "__main__":
    # Start the Celery worker
    celery_app.start()