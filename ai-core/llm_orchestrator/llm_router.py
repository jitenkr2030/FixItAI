import asyncio
import json
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime

# Try to import z-ai-web-dev-sdk, fallback to mock if not available
try:
    from z_ai_web_dev_sdk import ZAI
    ZAI_AVAILABLE = True
except ImportError:
    ZAI_AVAILABLE = False
    logging.warning("z-ai-web-dev-sdk not available, using mock LLM service")

class LLMOrchestrator:
    """Orchestrator for LLM operations and prompt management"""
    
    def __init__(self):
        self.zai = None
        self.initialized = False
        self.prompt_templates = self._load_prompt_templates()
        
    async def initialize(self):
        """Initialize the LLM service"""
        if ZAI_AVAILABLE:
            try:
                self.zai = await ZAI.create()
                self.initialized = True
                logging.info("LLM service initialized successfully")
            except Exception as e:
                logging.error(f"Failed to initialize LLM service: {e}")
                self.initialized = False
        else:
            logging.warning("z-ai-web-dev-sdk not available, using mock LLM service")
            self.initialized = False
    
    def _load_prompt_templates(self) -> Dict[str, str]:
        """Load prompt templates for different analysis types"""
        return {
            "issue_diagnosis": """
You are FixItAI, an expert technical support AI assistant. Analyze the following issue and provide a detailed diagnosis:

Issue Description: {issue_description}

System Information: {system_info}

Screenshot Context: {screenshot_context}

Please provide:
1. Problem identification
2. Root cause analysis
3. Recommended solution steps
4. Confidence level (1-10)
5. Estimated time to fix
6. Issue category

Format your response as JSON with the following structure:
{{
    "problem": "Clear problem statement",
    "root_cause": "Detailed root cause analysis",
    "solution": ["Step 1", "Step 2", "Step 3"],
    "confidence": 8,
    "estimated_time": "5-10 minutes",
    "category": "network|driver|software|hardware|system"
}}
""",
            
            "error_analysis": """
You are FixItAI, an expert in analyzing error messages and system issues. Analyze the following error information:

Error Message: {error_message}
System Context: {system_context}
Screenshot Elements: {screenshot_elements}

Provide:
1. Error type classification
2. Likely causes
3. Immediate troubleshooting steps
4. Long-term solutions
5. Prevention recommendations

Format as JSON:
{{
    "error_type": "error_classification",
    "causes": ["cause1", "cause2"],
    "immediate_steps": ["step1", "step2"],
    "long_term_solutions": ["solution1", "solution2"],
    "prevention": ["prevention1", "prevention2"],
    "severity": "low|medium|high|critical"
}}
""",
            
            "fix_recommendation": """
You are FixItAI, recommending automated fixes for system issues. Based on the diagnosis:

Problem: {problem}
Root Cause: {root_cause}
System Type: {system_type}
User Skill Level: {user_skill_level}

Recommend appropriate automated fixes:
1. Fix priority order
2. Risk assessment for each fix
3. Expected outcomes
4. Rollback options

Format as JSON:
{{
    "recommended_fixes": [
        {{
            "fix_id": "fix_identifier",
            "name": "Human-readable name",
            "description": "What this fix does",
            "priority": 1,
            "risk_level": "low|medium|high",
            "estimated_time": "time_estimate",
            "success_probability": 0.85,
            "rollback_available": true
        }}
    ],
    "overall_risk_assessment": "low|medium|high",
    "user_consent_required": true
}}
""",
            
            "system_health_check": """
You are FixItAI, performing a comprehensive system health analysis. Analyze the following system metrics:

Performance Metrics: {performance_metrics}
System Information: {system_info}
Recent Issues: {recent_issues}
User Reports: {user_reports}

Provide:
1. Overall system health score (1-100)
2. Critical issues requiring immediate attention
3. Recommended maintenance actions
4. Performance optimization suggestions
5. Long-term health recommendations

Format as JSON:
{{
    "health_score": 85,
    "critical_issues": ["issue1", "issue2"],
    "maintenance_actions": ["action1", "action2"],
    "optimization_suggestions": ["suggestion1", "suggestion2"],
    "long_term_recommendations": ["recommendation1", "recommendation2"],
    "analysis_summary": "Overall system health assessment"
}}
"""
        }
    
    async def analyze_issue(self, 
                          issue_description: str,
                          system_info: Dict[str, Any] = None,
                          screenshot_context: str = None) -> Dict[str, Any]:
        """
        Analyze an issue using LLM
        
        Args:
            issue_description: Description of the issue
            system_info: System information dictionary
            screenshot_context: Context from screenshot analysis
            
        Returns:
            Analysis result dictionary
        """
        try:
            if not self.initialized:
                return await self._mock_issue_analysis(issue_description, system_info, screenshot_context)
            
            # Prepare prompt
            prompt = self.prompt_templates["issue_diagnosis"].format(
                issue_description=issue_description,
                system_info=json.dumps(system_info or {}, indent=2),
                screenshot_context=screenshot_context or "No screenshot available"
            )
            
            # Call LLM
            completion = await self.zai.chat.completions.create({
                "messages": [
                    {
                        "role": "system",
                        "content": "You are FixItAI, an expert technical support AI assistant that provides accurate, actionable diagnoses for computer issues."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": 0.3,
                "max_tokens": 1000
            })
            
            response_text = completion.choices[0]?.message?.content
            
            if not response_text:
                raise ValueError("No response from LLM")
            
            # Parse JSON response
            try:
                result = json.loads(response_text)
                return result
            except json.JSONDecodeError:
                # If response is not valid JSON, create structured response
                return {
                    "problem": "Issue detected",
                    "root_cause": response_text,
                    "solution": ["Contact support for detailed assistance"],
                    "confidence": 7,
                    "estimated_time": "Unknown",
                    "category": "general"
                }
                
        except Exception as e:
            logging.error(f"LLM issue analysis failed: {e}")
            return await self._mock_issue_analysis(issue_description, system_info, screenshot_context)
    
    async def analyze_error(self,
                          error_message: str,
                          system_context: Dict[str, Any] = None,
                          screenshot_elements: List[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Analyze an error message using LLM
        
        Args:
            error_message: The error message to analyze
            system_context: System context information
            screenshot_elements: Elements detected in screenshot
            
        Returns:
            Error analysis result dictionary
        """
        try:
            if not self.initialized:
                return await self._mock_error_analysis(error_message, system_context, screenshot_elements)
            
            # Prepare prompt
            prompt = self.prompt_templates["error_analysis"].format(
                error_message=error_message,
                system_context=json.dumps(system_context or {}, indent=2),
                screenshot_elements=json.dumps(screenshot_elements or [], indent=2)
            )
            
            # Call LLM
            completion = await self.zai.chat.completions.create({
                "messages": [
                    {
                        "role": "system",
                        "content": "You are FixItAI, an expert in analyzing error messages and system issues."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": 0.3,
                "max_tokens": 800
            })
            
            response_text = completion.choices[0]?.message?.content
            
            if not response_text:
                raise ValueError("No response from LLM")
            
            # Parse JSON response
            try:
                result = json.loads(response_text)
                return result
            except json.JSONDecodeError:
                return {
                    "error_type": "unknown",
                    "causes": ["Unknown error"],
                    "immediate_steps": ["Restart system"],
                    "long_term_solutions": ["Contact support"],
                    "prevention": ["Regular maintenance"],
                    "severity": "medium"
                }
                
        except Exception as e:
            logging.error(f"LLM error analysis failed: {e}")
            return await self._mock_error_analysis(error_message, system_context, screenshot_elements)
    
    async def recommend_fixes(self,
                            problem: str,
                            root_cause: str,
                            system_type: str = "windows",
                            user_skill_level: str = "intermediate") -> Dict[str, Any]:
        """
        Recommend fixes for a diagnosed problem
        
        Args:
            problem: The identified problem
            root_cause: The root cause of the problem
            system_type: Type of system (windows, linux, macos)
            user_skill_level: User's technical skill level
            
        Returns:
            Fix recommendations dictionary
        """
        try:
            if not self.initialized:
                return await self._mock_fix_recommendation(problem, root_cause, system_type, user_skill_level)
            
            # Prepare prompt
            prompt = self.prompt_templates["fix_recommendation"].format(
                problem=problem,
                root_cause=root_cause,
                system_type=system_type,
                user_skill_level=user_skill_level
            )
            
            # Call LLM
            completion = await self.zai.chat.completions.create({
                "messages": [
                    {
                        "role": "system",
                        "content": "You are FixItAI, recommending automated fixes for system issues."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": 0.3,
                "max_tokens": 1000
            })
            
            response_text = completion.choices[0]?.message?.content
            
            if not response_text:
                raise ValueError("No response from LLM")
            
            # Parse JSON response
            try:
                result = json.loads(response_text)
                return result
            except json.JSONDecodeError:
                return {
                    "recommended_fixes": [
                        {
                            "fix_id": "general_fix",
                            "name": "General System Fix",
                            "description": "General system troubleshooting",
                            "priority": 1,
                            "risk_level": "medium",
                            "estimated_time": "30 minutes",
                            "success_probability": 0.7,
                            "rollback_available": true
                        }
                    ],
                    "overall_risk_assessment": "medium",
                    "user_consent_required": true
                }
                
        except Exception as e:
            logging.error(f"LLM fix recommendation failed: {e}")
            return await self._mock_fix_recommendation(problem, root_cause, system_type, user_skill_level)
    
    async def analyze_system_health(self,
                                 performance_metrics: Dict[str, Any],
                                 system_info: Dict[str, Any] = None,
                                 recent_issues: List[str] = None,
                                 user_reports: List[str] = None) -> Dict[str, Any]:
        """
        Analyze overall system health
        
        Args:
            performance_metrics: System performance metrics
            system_info: System information
            recent_issues: List of recent issues
            user_reports: List of user-reported problems
            
        Returns:
            System health analysis dictionary
        """
        try:
            if not self.initialized:
                return await self._mock_system_health_analysis(performance_metrics, system_info, recent_issues, user_reports)
            
            # Prepare prompt
            prompt = self.prompt_templates["system_health_check"].format(
                performance_metrics=json.dumps(performance_metrics, indent=2),
                system_info=json.dumps(system_info or {}, indent=2),
                recent_issues=json.dumps(recent_issues or [], indent=2),
                user_reports=json.dumps(user_reports or [], indent=2)
            )
            
            # Call LLM
            completion = await self.zai.chat.completions.create({
                "messages": [
                    {
                        "role": "system",
                        "content": "You are FixItAI, performing comprehensive system health analysis."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": 0.3,
                "max_tokens": 1000
            })
            
            response_text = completion.choices[0]?.message?.content
            
            if not response_text:
                raise ValueError("No response from LLM")
            
            # Parse JSON response
            try:
                result = json.loads(response_text)
                return result
            except json.JSONDecodeError:
                return {
                    "health_score": 75,
                    "critical_issues": ["System maintenance required"],
                    "maintenance_actions": ["Run system diagnostics"],
                    "optimization_suggestions": ["Clear temporary files"],
                    "long_term_recommendations": ["Regular system updates"],
                    "analysis_summary": "System health analysis completed"
                }
                
        except Exception as e:
            logging.error(f"LLM system health analysis failed: {e}")
            return await self._mock_system_health_analysis(performance_metrics, system_info, recent_issues, user_reports)
    
    # Mock methods for when LLM service is not available
    async def _mock_issue_analysis(self, issue_description: str, system_info: Dict[str, Any], screenshot_context: str) -> Dict[str, Any]:
        """Mock issue analysis"""
        await asyncio.sleep(0.2)  # Simulate processing time
        
        issue_lower = issue_description.lower()
        
        if "network" in issue_lower or "wifi" in issue_lower or "internet" in issue_lower:
            return {
                "problem": "Network connectivity issue detected",
                "root_cause": "Network adapter driver corruption or misconfiguration",
                "solution": ["Reset TCP/IP stack", "Update network drivers", "Check network settings"],
                "confidence": 8,
                "estimated_time": "5-10 minutes",
                "category": "network"
            }
        elif "slow" in issue_lower or "performance" in issue_lower:
            return {
                "problem": "System performance degradation",
                "root_cause": "High memory usage by background processes",
                "solution": ["Clear temporary files", "Disable startup programs", "Run system diagnostics"],
                "confidence": 7,
                "estimated_time": "15-30 minutes",
                "category": "performance"
            }
        else:
            return {
                "problem": "General system issue",
                "root_cause": "Unknown - requires further investigation",
                "solution": ["Run system diagnostics", "Check system logs", "Contact support"],
                "confidence": 6,
                "estimated_time": "30-60 minutes",
                "category": "general"
            }
    
    async def _mock_error_analysis(self, error_message: str, system_context: Dict[str, Any], screenshot_elements: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Mock error analysis"""
        await asyncio.sleep(0.15)  # Simulate processing time
        
        error_lower = error_message.lower()
        
        if "network" in error_lower or "connection" in error_lower:
            return {
                "error_type": "network_error",
                "causes": ["Network adapter issues", "DNS problems", "Firewall blocking"],
                "immediate_steps": ["Restart network adapter", "Flush DNS", "Check firewall settings"],
                "long_term_solutions": ["Update network drivers", "Configure firewall properly"],
                "prevention": ["Regular network maintenance", "Monitor network health"],
                "severity": "medium"
            }
        else:
            return {
                "error_type": "system_error",
                "causes": ["System file corruption", "Driver issues", "Hardware problems"],
                "immediate_steps": ["Restart system", "Run system diagnostics"],
                "long_term_solutions": ["Update system", "Check hardware"],
                "prevention": ["Regular system updates", "System health monitoring"],
                "severity": "medium"
            }
    
    async def _mock_fix_recommendation(self, problem: str, root_cause: str, system_type: str, user_skill_level: str) -> Dict[str, Any]:
        """Mock fix recommendation"""
        await asyncio.sleep(0.1)  # Simulate processing time
        
        return {
            "recommended_fixes": [
                {
                    "fix_id": "system_diagnostics",
                    "name": "System Diagnostics",
                    "description": "Run comprehensive system diagnostics",
                    "priority": 1,
                    "risk_level": "low",
                    "estimated_time": "10 minutes",
                    "success_probability": 0.9,
                    "rollback_available": true
                },
                {
                    "fix_id": "system_cleanup",
                    "name": "System Cleanup",
                    "description": "Clean temporary files and optimize system",
                    "priority": 2,
                    "risk_level": "low",
                    "estimated_time": "15 minutes",
                    "success_probability": 0.85,
                    "rollback_available": true
                }
            ],
            "overall_risk_assessment": "low",
            "user_consent_required": True
        }
    
    async def _mock_system_health_analysis(self, performance_metrics: Dict[str, Any], system_info: Dict[str, Any], recent_issues: List[str], user_reports: List[str]) -> Dict[str, Any]:
        """Mock system health analysis"""
        await asyncio.sleep(0.25)  # Simulate processing time
        
        return {
            "health_score": 78,
            "critical_issues": ["High memory usage", "Outdated drivers"],
            "maintenance_actions": ["Clear temporary files", "Update system drivers"],
            "optimization_suggestions": ["Disable unnecessary startup programs", "Defragment hard drive"],
            "long_term_recommendations": ["Regular system updates", "Monitor system performance"],
            "analysis_summary": "System is generally healthy but requires some maintenance"
        }
    
    def health_check(self) -> Dict[str, Any]:
        """Check health of LLM service"""
        return {
            "initialized": self.initialized,
            "available": self.initialized,
            "prompt_templates_count": len(self.prompt_templates),
            "zai_available": ZAI_AVAILABLE
        }