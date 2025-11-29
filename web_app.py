"""
AdGenius Web Application

Flask-based web interface for running AdGenius ad generation pipeline
and viewing outputs from all agents.
"""

import os
import sys
import json
from datetime import datetime
from typing import Dict, Any, List
from flask import Flask, render_template, request, jsonify, Response, stream_with_context, send_from_directory
from flask_cors import CORS
import queue
import threading

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from main import AdGeniusOrchestrator

app = Flask(__name__)
CORS(app)

# Store job results and status
jobs = {}
job_queue = queue.Queue()


def extract_first_prompt(prompts: Any) -> str:
    """
    Extract the first valid prompt from various data structures.

    Handles:
    - List of strings
    - List of dicts with 'prompt' or 'text' keys
    - Dict with 'prompt' or 'text' key
    - Plain string

    Returns:
        First valid prompt or None
    """
    if isinstance(prompts, list) and len(prompts) > 0:
        first = prompts[0]
        if isinstance(first, dict):
            return first.get("prompt") or first.get("text") or str(first)
        elif isinstance(first, str):
            return first
        else:
            return str(first)
    elif isinstance(prompts, dict):
        return prompts.get("prompt") or prompts.get("text") or str(prompts)
    elif isinstance(prompts, str):
        return prompts

    return None


class JobManager:
    """Manages ad generation jobs and their status."""

    def __init__(self):
        self.jobs = {}
        self.status_queues = {}

    def create_job(self, job_id: str, user_id: str, viewing_history: List[str], config: Dict[str, Any]):
        """Create a new ad generation job."""
        self.jobs[job_id] = {
            "id": job_id,
            "user_id": user_id,
            "viewing_history": viewing_history,
            "config": config,
            "status": "queued",
            "progress": 0,
            "started_at": None,
            "completed_at": None,
            "error": None,
            "console_logs": [],  # Capture console output
            "results": {
                "insights": None,
                "segments": None,
                "prompts": None,
                "videos": None,
                "final_output": None
            }
        }
        self.status_queues[job_id] = queue.Queue()

    def add_log(self, job_id: str, message: str, level: str = "info"):
        """Add a console log message."""
        if job_id not in self.jobs:
            return

        timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        log_entry = {
            "timestamp": timestamp,
            "level": level,
            "message": message
        }

        self.jobs[job_id]["console_logs"].append(log_entry)

        # Also send via status queue for real-time updates
        if job_id in self.status_queues:
            try:
                self.status_queues[job_id].put({
                    "type": "log",
                    "log": log_entry
                })
            except:
                pass

    def update_job_status(self, job_id: str, status: str, progress: int = None, data: Dict[str, Any] = None):
        """Update job status and notify listeners."""
        if job_id not in self.jobs:
            return

        job = self.jobs[job_id]
        job["status"] = status

        if progress is not None:
            job["progress"] = progress

        if status == "running" and job["started_at"] is None:
            job["started_at"] = datetime.now().isoformat()

        if status in ["completed", "failed"]:
            job["completed_at"] = datetime.now().isoformat()

        if data:
            for key, value in data.items():
                if key in job["results"]:
                    job["results"][key] = value
                else:
                    job[key] = value

        # Notify status listeners
        if job_id in self.status_queues:
            try:
                self.status_queues[job_id].put({
                    "type": "status",
                    "status": status,
                    "progress": job["progress"],
                    "data": data or {}
                })
            except:
                pass

    def add_agent_step(self, job_id: str, agent_step: Dict[str, Any]):
        """Add an agent step update in real-time."""
        print(f"[JobManager] add_agent_step called for job {job_id}, agent: {agent_step.get('agent')}")  # Debug

        if job_id not in self.jobs:
            print(f"[JobManager] Job {job_id} not found!")  # Debug
            return

        # Initialize agent_steps if not exists
        if "agent_steps" not in self.jobs[job_id]["results"]:
            self.jobs[job_id]["results"]["agent_steps"] = []
            print(f"[JobManager] Initialized agent_steps array for job {job_id}")  # Debug

        # Add the agent step
        self.jobs[job_id]["results"]["agent_steps"].append(agent_step)
        print(f"[JobManager] Agent step added to job. Total steps: {len(self.jobs[job_id]['results']['agent_steps'])}")  # Debug

        # Send real-time update
        if job_id in self.status_queues:
            try:
                self.status_queues[job_id].put({
                    "type": "agent_step",
                    "step": agent_step
                })
                print(f"[JobManager] Agent step sent to SSE queue for job {job_id}")  # Debug
            except Exception as e:
                print(f"[JobManager] Error sending to SSE queue: {e}")  # Debug
        else:
            print(f"[JobManager] No status queue found for job {job_id}")  # Debug

    def get_job(self, job_id: str) -> Dict[str, Any]:
        """Get job details."""
        return self.jobs.get(job_id)

    def get_status_queue(self, job_id: str) -> queue.Queue:
        """Get status update queue for a job."""
        return self.status_queues.get(job_id)


job_manager = JobManager()


def extract_agent_reasoning(result: Any) -> List[Dict[str, Any]]:
    """
    Extract agent reasoning and execution steps from the result.

    Parses Strands framework output to show agent thinking process.
    """
    steps = []

    # Check if result is a SwarmResult or MultiAgentResult from Strands
    if hasattr(result, 'results') and hasattr(result, 'status'):
        # This is a MultiAgentResult (SwarmResult inherits from this)
        # results is a dict of {agent_name: NodeResult}
        for agent_name, node_result in result.results.items():
            # Get the status from the node result
            status = "completed"
            if hasattr(node_result, 'status'):
                status_value = str(node_result.status).lower()
                if 'completed' in status_value:
                    status = "completed"
                elif 'failed' in status_value:
                    status = "failed"
                elif 'pending' in status_value:
                    status = "in-progress"

            # Extract the agent's output message
            reasoning = ""
            if hasattr(node_result, 'result'):
                agent_result = node_result.result

                # AgentResult has a message attribute
                if hasattr(agent_result, 'message'):
                    message = agent_result.message

                    # Message is a dict with 'content' array
                    if isinstance(message, dict) and 'content' in message:
                        content_array = message.get('content', [])
                        text_parts = []

                        for item in content_array:
                            if isinstance(item, dict) and 'text' in item:
                                text_parts.append(item.get('text', ''))

                        reasoning = '\n'.join(text_parts)
                    elif hasattr(message, 'get'):
                        # Message might be an object with get() method
                        content_array = message.get('content', [])
                        if content_array:
                            text_parts = []
                            for item in content_array:
                                if isinstance(item, dict) and 'text' in item:
                                    text_parts.append(item.get('text', ''))
                            reasoning = '\n'.join(text_parts)
                    elif isinstance(message, str):
                        reasoning = message

                # Fallback: use AgentResult's __str__ method
                if not reasoning and agent_result is not None:
                    # Try to use the __str__ method which extracts text content
                    reasoning = str(agent_result).strip()

            if reasoning:
                steps.append({
                    "agent": agent_name,
                    "status": status,
                    "reasoning": reasoning.strip(),
                    "type": "reasoning"
                })

    # Fallback: Try to extract from dict structure
    elif isinstance(result, dict):
        # Look for execution trace or logs
        if "execution_trace" in result:
            for trace in result["execution_trace"]:
                steps.append({
                    "agent": trace.get("agent", "unknown"),
                    "status": trace.get("status", "completed"),
                    "reasoning": trace.get("output", ""),
                    "type": "reasoning"
                })

        # Look for agent_outputs
        if "agent_outputs" in result:
            for agent_name, output in result["agent_outputs"].items():
                steps.append({
                    "agent": agent_name,
                    "status": "completed",
                    "reasoning": str(output) if not isinstance(output, str) else output,
                    "type": "output"
                })

    return steps


def parse_agent_outputs(result: Dict[str, Any]) -> Dict[str, Any]:
    """
    Parse agent outputs into structured format for better display.

    Extracts persona, recommendations, ad concepts, and prompts from the result.
    Handles both direct mappings and Strands multiagent result structures.
    """
    parsed = {
        "persona": None,
        "recommendations": None,
        "ad_concepts": None,
        "prompts": None,
        "videos": None,
        "insights": None
    }

    # Handle different result structures
    if isinstance(result, dict):
        # Check if this is a Strands multiagent result
        if result.get("type") == "multiagent_result" and "results" in result:
            # Extract tool call outputs from agent conversation histories
            agent_results = result.get("results", {})

            # Look for tool calls in each agent's message content
            for agent_name, agent_data in agent_results.items():
                if not isinstance(agent_data, dict):
                    continue

                agent_result = agent_data.get("result", {})
                if agent_result.get("type") == "exception":
                    continue  # Skip failed agents

                message = agent_result.get("message", {})
                content = message.get("content", [])

                # Search through content blocks for tool use results
                for block in content:
                    if isinstance(block, dict):
                        # Check for tool_use blocks
                        if block.get("type") == "tool_use":
                            tool_name = block.get("name", "")
                            tool_input = block.get("input", {})

                            # Map tool names to parsed fields
                            if "persona" in tool_name.lower() or agent_name == "viewer_analytics_agent":
                                if "persona" in tool_input:
                                    parsed["persona"] = tool_input["persona"]
                            elif "recommend" in tool_name.lower() or agent_name == "content_recommender_agent":
                                if "recommendations" in tool_input:
                                    parsed["recommendations"] = tool_input["recommendations"]
                            elif "ad" in tool_name.lower() or "concept" in tool_name.lower() or agent_name == "ad_strategist_agent":
                                if "ad_concepts" in tool_input or "concepts" in tool_input:
                                    parsed["ad_concepts"] = tool_input.get("ad_concepts") or tool_input.get("concepts")
                            elif "prompt" in tool_name.lower() or agent_name == "prompt_generator_agent":
                                if "prompts" in tool_input or "video_prompts" in tool_input:
                                    parsed["prompts"] = tool_input.get("video_prompts") or tool_input.get("prompts")
                            elif "video" in tool_name.lower() or agent_name == "video_generator_agent":
                                if "videos" in tool_input:
                                    parsed["videos"] = tool_input["videos"]

        # Also try direct mappings (for Graph mode or other result structures)
        if not parsed["persona"]:
            parsed["persona"] = result.get("persona") or result.get("viewer_persona") or result.get("viewer_profile")
        if not parsed["recommendations"]:
            parsed["recommendations"] = result.get("recommendations") or result.get("content_recommendations")
        if not parsed["ad_concepts"]:
            parsed["ad_concepts"] = result.get("ad_concepts") or result.get("creative_concepts") or result.get("ad_strategies")
        if not parsed["prompts"]:
            parsed["prompts"] = result.get("video_prompts") or result.get("ad_prompts") or result.get("prompts")
        if not parsed["videos"]:
            parsed["videos"] = result.get("videos") or result.get("generated_videos")
        if not parsed["insights"]:
            parsed["insights"] = result.get("insights") or result.get("viewer_insights") or result.get("analysis")

        # Try to extract from nested structures
        if not parsed["persona"] and "analysis" in result:
            analysis = result["analysis"]
            if isinstance(analysis, dict):
                parsed["persona"] = analysis.get("persona") or analysis.get("profile")

        # FALLBACK: Extract prompts from agent text content if no structured data found
        # This handles cases where agents describe prompts in conversation instead of using tools
        if not parsed["prompts"] and result.get("type") == "multiagent_result":
            agent_results = result.get("results", {})

            # DEBUG: Log what agent names are available
            with open("video_gen_debug.log", "a") as f:
                f.write(f"\n{datetime.now()}: [PROMPT EXTRACTION ATTEMPT]\n")
                f.write(f"  - Available agent names: {list(agent_results.keys())}\n")

            # Try multiple agent names (Graph mode uses different names than Swarm mode)
            # IMPORTANT: Check video_generation FIRST as it contains the actual video prompts
            prompt_agent_names = [
                "video_generation",       # Graph mode - has actual video prompts (CHECK FIRST!)
                "video_generator_agent",  # Swarm video gen
                "prompt_generation",      # Graph mode - has conversational text about prompts
                "prompt_generator_agent"  # Swarm mode
            ]

            for agent_name in prompt_agent_names:
                if parsed["prompts"]:  # Already found prompts
                    break

                agent_data = agent_results.get(agent_name, {})

                # DEBUG: Log agent processing
                with open("video_gen_debug.log", "a") as f:
                    f.write(f"  - Checking agent: {agent_name}\n")
                    f.write(f"    - Agent exists: {bool(agent_data)}\n")
                    f.write(f"    - Status: {agent_data.get('status') if agent_data else 'N/A'}\n")

                if not agent_data or agent_data.get("status") != "completed":
                    continue

                agent_result = agent_data.get("result", {})
                message = agent_result.get("message", {})
                content = message.get("content", [])

                # Extract text from content blocks
                prompt_text_parts = []
                for block in content:
                    # CRITICAL FIX: Block structure is {"text": "..."} NOT {"type": "text", "text": "..."}
                    if isinstance(block, dict) and "text" in block:
                        text = block.get("text", "")
                        # For video_generation and prompt_generation nodes, take ALL text
                        # The filter was too restrictive and missing content
                        if agent_name in ["video_generation", "prompt_generation"]:
                            prompt_text_parts.append(text)
                        # For other agents, filter for prompt-related content
                        elif any(keyword in text.lower() for keyword in ["prompt", "resolution", "duration", "parameter", "video", "generation"]):
                            prompt_text_parts.append(text)

                # Combine all prompt-related text
                full_text = "\n".join(prompt_text_parts)

                # DEBUG: Log extraction attempt
                with open("video_gen_debug.log", "a") as f:
                    f.write(f"    - Text blocks found: {len(prompt_text_parts)}\n")
                    f.write(f"    - Combined text length: {len(full_text)}\n")
                    if full_text:
                        f.write(f"    - Text preview: {full_text[:200]}...\n")

                # If we have substantial text content with video generation info, use it
                if full_text and len(full_text) > 100:
                    # Try to parse out individual prompts from the text
                    import re
                    prompts_list = []

                    # Pattern 1: Look for prompts in various formats
                    # Format A: - Prompt: "text"
                    # Format B: Prompt Processing: "text"
                    # Format C: Prompt: "text"
                    prompt_pattern = r'(?:-\s*)?(?:Prompt(?:\s+Processing)?:)\s*["\u201c\u201d]([^"\u201c\u201d]+)["\u201c\u201d]'
                    prompt_matches = re.findall(prompt_pattern, full_text, re.IGNORECASE | re.DOTALL)

                    # DEBUG: Log regex results
                    with open("video_gen_debug.log", "a") as f:
                        f.write(f"    - Regex pattern used: {prompt_pattern}\n")
                        f.write(f"    - Prompts found by regex: {len(prompt_matches)}\n")
                        if prompt_matches:
                            for i, pm in enumerate(prompt_matches):
                                f.write(f"      - Prompt {i+1} preview: {pm[:100]}...\n")

                    if prompt_matches:
                        # Found explicit prompts
                        for i, prompt_text in enumerate(prompt_matches):
                            prompts_list.append({
                                "text": prompt_text.strip(),
                                "variant": f"Extracted Prompt {i+1}",
                                "source": f"{agent_name}_prompt_extraction"
                            })

                    # Pattern 2: Look for variant descriptions if no explicit prompts found
                    if not prompts_list and ("variant" in full_text.lower() or "version" in full_text.lower()):
                        # Try to find variant sections
                        variant_sections = re.split(r'(VARIANT [A-Z]|Variant [A-Z]|VERSION [A-Z]|Version [A-Z])', full_text, flags=re.IGNORECASE)

                        current_variant = None
                        for section in variant_sections:
                            if re.match(r'(variant|version)\s+[a-z]', section.strip(), re.IGNORECASE):
                                current_variant = section.strip()
                            elif current_variant and len(section.strip()) > 50:
                                # This section belongs to the current variant
                                prompts_list.append({
                                    "text": section.strip()[:500],  # First 500 chars
                                    "variant": current_variant,
                                    "source": f"{agent_name}_variant_extraction"
                                })

                    # If still no prompts found, use the whole text as a single prompt
                    if not prompts_list:
                        prompts_list = [{
                            "text": full_text[:1000],  # First 1000 chars to avoid too much data
                            "source": f"{agent_name}_conversation",
                            "note": "Extracted from agent conversation - contains video generation descriptions"
                        }]

                    parsed["prompts"] = prompts_list

    return parsed


def run_ad_generation(job_id: str, user_id: str, viewing_history: List[str], config: Dict[str, Any]):
    """Run ad generation in background thread."""
    import sys
    import io

    # Capture stdout and stderr
    old_stdout = sys.stdout
    old_stderr = sys.stderr
    captured_output = io.StringIO()

    try:
        # Redirect output
        sys.stdout = captured_output
        sys.stderr = captured_output

        job_manager.add_log(job_id, "🚀 Starting ad generation pipeline", "info")
        job_manager.add_log(job_id, f"User ID: {user_id}", "info")

        # IMPORTANT: Force Graph mode when video generation is enabled
        # Swarm mode doesn't preserve structured data (prompts) in final result
        # Graph mode has proper state management with deterministic data flow
        requested_mode = config.get("mode", "swarm")
        enable_video_gen = config.get("enable_video_generation", False)

        if enable_video_gen and requested_mode == "swarm":
            actual_mode = "graph"
            job_manager.add_log(job_id, "ℹ️ Video generation enabled - using Graph mode for structured data", "info")
        else:
            actual_mode = requested_mode

        job_manager.add_log(job_id, f"Mode: {actual_mode}", "info")
        job_manager.add_log(job_id, f"Viewing history: {len(viewing_history)} shows", "info")

        job_manager.update_job_status(job_id, "running", progress=0)

        # Create streaming hook for real-time updates (Swarm mode only)
        job_manager.add_log(job_id, "⚙️ Creating AI agents...", "info")
        job_manager.update_job_status(job_id, "running", progress=3)

        streaming_hook = None
        hooks = None
        if actual_mode == "swarm":
            from streaming_hook import create_streaming_hook
            streaming_hook = create_streaming_hook(job_manager, job_id)
            hooks = [streaming_hook]

        # Initialize orchestrator
        job_manager.add_log(job_id, "🔧 Configuring agent collaboration...", "info")
        job_manager.update_job_status(job_id, "running", progress=7)

        orchestrator = AdGeniusOrchestrator(
            mode=actual_mode,
            enable_video_generation=enable_video_gen,
            hooks=hooks
        )

        job_manager.update_job_status(job_id, "running", progress=10)
        job_manager.add_log(job_id, "✅ Agents ready - starting execution", "success")

        # Generate ads - get raw result first (don't convert to JSON yet)
        job_manager.add_log(job_id, "Starting agent pipeline...", "info")
        raw_result = orchestrator.generate_ads_for_user(
            user_id=user_id,
            viewing_history=viewing_history,
            output_format="dict"  # Get dict/object, not JSON string
        )

        # Capture any console output
        console_output = captured_output.getvalue()
        if console_output:
            for line in console_output.split('\n'):
                if line.strip():
                    job_manager.add_log(job_id, line, "debug")

        job_manager.update_job_status(job_id, "running", progress=90)

        # Extract agent reasoning from the raw result BEFORE converting to dict
        agent_steps = extract_agent_reasoning(raw_result)

        # Now convert to dict for the rest of the processing
        if isinstance(raw_result, str):
            try:
                result = json.loads(raw_result)
            except:
                result = {"raw_output": raw_result}
        elif not isinstance(raw_result, dict):
            # Convert SwarmResult or other objects to dict
            if hasattr(raw_result, 'to_dict'):
                result = raw_result.to_dict()
            else:
                result = {"raw_output": str(raw_result)}
        else:
            result = raw_result

        # Extract structured outputs from the result
        parsed_result = parse_agent_outputs(result)

        # DEBUG: Log the raw result structure to understand what keys are available
        with open("video_gen_debug.log", "a") as f:
            f.write(f"\n{datetime.now()}: [RAW RESULT STRUCTURE]\n")
            f.write(f"  - result type: {type(result)}\n")
            f.write(f"  - result keys: {list(result.keys()) if isinstance(result, dict) else 'N/A'}\n")
            f.write(f"  - full result: {json.dumps(result, indent=2, default=str)}\n")
            f.write(f"  - parsed_result: {parsed_result}\n\n")

        # Check if we should generate video from first prompt
        generated_videos = []
        prompts = parsed_result.get("prompts")

        # DEBUG: Log what we're checking (both to stdout and file)
        debug_msg = f"\n[VIDEO GEN DEBUG] Checking video generation conditions:\n"
        debug_msg += f"  - prompts exists: {bool(prompts)}\n"
        debug_msg += f"  - prompts value: {prompts}\n"
        debug_msg += f"  - enable_video_generation: {config.get('enable_video_generation', False)}\n"
        debug_msg += f"  - config keys: {list(config.keys())}\n"
        debug_msg += f"  - full config: {config}\n"
        print(debug_msg)
        with open("video_gen_debug.log", "a") as f:
            f.write(f"\n{datetime.now()}: {debug_msg}\n")

        # CRITICAL FIX: If video generation is enabled but no prompts extracted,
        # create a video prompt from the creative_strategy agent's output
        if not prompts and config.get("enable_video_generation", False):
            job_manager.add_log(job_id, "⚠️ No prompts extracted - creating prompt from creative strategy", "warning")

            # Extract creative strategy output (has rich visual descriptions perfect for video)
            agent_results = raw_result.get("results", {})
            creative_data = agent_results.get("creative_strategy", {})
            creative_result = creative_data.get("result", {})
            creative_message = creative_result.get("message", {})
            creative_content = creative_message.get("content", [])

            # Extract text from creative strategy
            creative_text = ""
            for block in creative_content:
                if isinstance(block, dict) and "text" in block:
                    creative_text = block.get("text", "")
                    break

            if creative_text:
                # Extract first ad concept visual description
                import re
                # Look for "Visual Approach:" section
                visual_match = re.search(r'Visual Approach:\s*\*\s*([^\n]+)', creative_text, re.IGNORECASE)
                messaging_match = re.search(r'Key Messaging:\s*\*\s*"([^"]+)"', creative_text, re.IGNORECASE)
                concept_match = re.search(r'Core Concept:\s*"([^"]+)"', creative_text, re.IGNORECASE)

                # Build video prompt from creative strategy elements
                prompt_parts = []
                if concept_match:
                    prompt_parts.append(concept_match.group(1))
                if visual_match:
                    # Get 2-3 visual approach bullet points
                    visual_section_start = creative_text.find("Visual Approach:")
                    visual_section_end = creative_text.find("- Key Messaging:", visual_section_start)
                    if visual_section_end == -1:
                        visual_section_end = visual_section_start + 300
                    visual_section = creative_text[visual_section_start:visual_section_end]
                    # Extract bullet points
                    visual_bullets = re.findall(r'\*\s*([^\n]+)', visual_section)
                    if visual_bullets:
                        prompt_parts.extend(visual_bullets[:3])  # Take first 3 bullets

                if prompt_parts:
                    video_prompt = ". ".join(prompt_parts) + ". Cinematic quality, professional production, 5 seconds."
                    prompts = [{"text": video_prompt, "source": "creative_strategy"}]
                    job_manager.add_log(job_id, f"📝 Created prompt from creative strategy: {video_prompt[:80]}...", "info")
                else:
                    # Fallback: use recommendations
                    recommendations = parsed_result.get("recommendations") or parsed_result.get("ad_concepts")
                    if recommendations:
                        first_rec = recommendations[0] if isinstance(recommendations, list) else recommendations
                        if isinstance(first_rec, dict):
                            title = first_rec.get("title") or first_rec.get("content_title") or "content"
                        else:
                            title = str(first_rec)[:50]
                        default_prompt = f"Create a professional video advertisement for {title}. Modern aesthetic, high quality production, engaging visuals, 5 seconds duration."
                        prompts = [{"text": default_prompt, "source": "auto_generated"}]
                        job_manager.add_log(job_id, f"📝 Auto-generated prompt for: {title}", "info")

        if prompts and config.get("enable_video_generation", False):
            try:
                # Early API key validation
                if not os.environ.get("WAVESPEED_API_KEY"):
                    job_manager.add_log(job_id, "⚠️ WAVESPEED_API_KEY not set - skipping video generation", "warning")
                    job_manager.add_log(job_id, "See VIDEO_GENERATION_SETUP.md for setup instructions", "info")
                else:
                    job_manager.add_log(job_id, "🎬 Starting video generation from first prompt...", "info")
                    job_manager.update_job_status(job_id, "running", progress=92)

                    # Extract and validate prompt
                    first_prompt = extract_first_prompt(prompts)

                    if not first_prompt:
                        job_manager.add_log(job_id, "⚠️ Could not extract valid prompt from results", "warning")
                    else:
                        job_manager.add_log(job_id, f"📝 Selected prompt: {first_prompt[:100]}...", "info")

                        # Define progress callback for real-time updates
                        def video_progress_callback(status: str, data: Dict):
                            """Stream video generation progress to UI."""
                            if status == "initializing":
                                job_manager.add_log(job_id, "📝 Validating prompt and parameters...", "info")
                            elif status == "api_request":
                                job_manager.add_log(job_id, "🌐 Sending request to Wavespeed API...", "info")
                            elif status == "polling":
                                elapsed = data.get("elapsed_seconds", 0)
                                poll_count = data.get("poll_count", 0)
                                current_status = data.get("status", "processing")
                                job_manager.add_log(
                                    job_id,
                                    f"⏳ Video generation in progress... (poll #{poll_count}, {elapsed}s elapsed, status: {current_status})",
                                    "info"
                                )
                                # Update progress bar based on elapsed time (estimate 2-3 minutes)
                                estimated_total = 180  # 3 minutes
                                progress_pct = min(98, 92 + int((elapsed / estimated_total) * 6))
                                job_manager.update_job_status(job_id, "running", progress=progress_pct)
                            elif status == "downloading":
                                job_manager.add_log(job_id, "⬇️ Downloading video file...", "info")
                            elif status == "completed":
                                job_manager.add_log(job_id, "✅ Video generation completed!", "success")

                        # Use agent-based generation with progress tracking
                        from agents.video_generator_agent import generate_video_with_agent

                        video_result = generate_video_with_agent(
                            prompts=first_prompt,
                            enable_download=True,
                            output_dir="generated_videos",
                            progress_callback=video_progress_callback
                        )

                        if video_result.get("success"):
                            videos = video_result.get("videos", [])
                            if videos:
                                for video in videos:
                                    if video.get("local_path"):
                                        job_manager.add_log(job_id, f"💾 Video saved to: {video['local_path']}", "success")
                                    if video.get("video_url"):
                                        job_manager.add_log(job_id, f"🔗 Video URL: {video['video_url']}", "info")
                                generated_videos = videos
                            else:
                                job_manager.add_log(job_id, "⚠️ Video generation succeeded but no videos returned", "warning")
                        else:
                            error_code = video_result.get("error_code", "UNKNOWN")
                            error_msg = video_result.get("error", "Unknown error")

                            # Specific error handling based on error code
                            if error_code == "MISSING_API_KEY":
                                job_manager.add_log(job_id, "⚠️ WAVESPEED_API_KEY not configured", "error")
                                job_manager.add_log(job_id, "See VIDEO_GENERATION_SETUP.md for setup instructions", "info")
                            elif error_code == "INVALID_PROMPT":
                                job_manager.add_log(job_id, f"⚠️ Invalid prompt: {error_msg}", "error")
                            elif error_code == "API_ERROR" or error_code == "API_CLIENT_ERROR":
                                job_manager.add_log(job_id, f"⚠️ Wavespeed API error: {error_msg}", "error")
                            elif error_code == "TIMEOUT":
                                job_manager.add_log(job_id, "⚠️ Video generation timed out (>5 minutes)", "error")
                            elif error_code == "RETRY_EXHAUSTED":
                                job_manager.add_log(job_id, "⚠️ Video generation failed after multiple retry attempts", "error")
                            else:
                                job_manager.add_log(job_id, f"⚠️ Video generation failed: {error_msg}", "error")

            except Exception as video_error:
                # Keep broad exception handler as last resort
                job_manager.add_log(job_id, f"⚠️ Unexpected video generation error: {str(video_error)}", "error")
                import logging
                logging.exception("Video generation exception:")

        # Extract individual agent outputs
        job_manager.add_log(job_id, "✅ Ad generation completed successfully!", "success")
        job_manager.update_job_status(
            job_id,
            "completed",
            progress=100,
            data={
                "results": {
                    "final_output": result,
                    "agent_steps": agent_steps,
                    "persona": parsed_result.get("persona"),
                    "recommendations": parsed_result.get("recommendations"),
                    "ad_concepts": parsed_result.get("ad_concepts"),
                    "prompts": parsed_result.get("prompts"),
                    "videos": generated_videos if generated_videos else parsed_result.get("videos"),
                    "insights": result.get("viewer_insights") or parsed_result.get("insights"),
                    "segments": result.get("segments")
                }
            }
        )

    except Exception as e:
        job_manager.add_log(job_id, f"❌ Error: {str(e)}", "error")
        job_manager.update_job_status(
            job_id,
            "failed",
            progress=0,
            data={"error": str(e)}
        )
    finally:
        # Restore stdout and stderr
        sys.stdout = old_stdout
        sys.stderr = old_stderr


@app.route('/')
def index():
    """Serve the main web interface."""
    return render_template('index.html')


@app.route('/test')
def test_page():
    """Serve test page for debugging."""
    return render_template('test.html')


@app.route('/api/generate', methods=['POST'])
def generate_ads():
    """Start ad generation job."""
    data = request.json

    user_id = data.get('user_id', f"user_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
    viewing_history = data.get('viewing_history', [])
    config = {
        "mode": data.get('mode', 'swarm'),
        "enable_video_generation": data.get('enable_video_generation', False)
    }

    if not viewing_history:
        return jsonify({"error": "viewing_history is required"}), 400

    # Create job
    job_id = f"job_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
    job_manager.create_job(job_id, user_id, viewing_history, config)

    # Start background thread
    thread = threading.Thread(
        target=run_ad_generation,
        args=(job_id, user_id, viewing_history, config)
    )
    thread.daemon = True
    thread.start()

    return jsonify({
        "job_id": job_id,
        "status": "queued"
    })


@app.route('/api/job/<job_id>', methods=['GET'])
def get_job_status(job_id: str):
    """Get job status and results."""
    job = job_manager.get_job(job_id)

    if not job:
        return jsonify({"error": "Job not found"}), 404

    return jsonify(job)


@app.route('/api/job/<job_id>/stream')
def stream_job_status(job_id: str):
    """Stream job status updates via Server-Sent Events."""
    job = job_manager.get_job(job_id)

    if not job:
        return jsonify({"error": "Job not found"}), 404

    def generate():
        status_queue = job_manager.get_status_queue(job_id)

        # Send initial status
        yield f"data: {json.dumps({'status': job['status'], 'progress': job['progress']})}\n\n"

        # Stream updates
        while True:
            try:
                update = status_queue.get(timeout=30)
                yield f"data: {json.dumps(update)}\n\n"

                if update.get("status") in ["completed", "failed"]:
                    break
            except queue.Empty:
                # Send heartbeat
                yield f": heartbeat\n\n"

    return Response(
        stream_with_context(generate()),
        mimetype='text/event-stream',
        headers={
            'Cache-Control': 'no-cache',
            'X-Accel-Buffering': 'no'
        }
    )


@app.route('/api/jobs', methods=['GET'])
def list_jobs():
    """List all jobs."""
    return jsonify({
        "jobs": list(job_manager.jobs.values())
    })


@app.route('/api/config', methods=['GET'])
def get_config():
    """Get application configuration."""
    return jsonify({
        "wavespeed_api_configured": bool(os.environ.get("WAVESPEED_API_KEY")),
        "aws_configured": bool(os.environ.get("AWS_REGION")),
        "available_modes": ["swarm", "graph"]
    })


@app.route('/api/catalog/random', methods=['GET'])
def get_random_catalog_items():
    """Get random catalog items for viewing history."""
    import requests
    import random

    count = int(request.args.get('count', 5))

    try:
        # Fetch catalog
        response = requests.get("https://giolaq.github.io/scrap-tv-feed/catalog.json", timeout=10)
        response.raise_for_status()
        catalog = response.json()

        items = catalog.get("items", [])
        if not items:
            return jsonify({"error": "No items in catalog"}), 404

        # Get random sample
        sample_count = min(count, len(items))
        random_items = random.sample(items, sample_count)

        return jsonify({
            "items": random_items,
            "count": len(random_items)
        })
    except Exception as e:
        return jsonify({"error": f"Failed to fetch catalog: {str(e)}"}), 500


@app.route('/api/catalog/items', methods=['GET'])
def get_catalog_items_api():
    """Get all catalog items."""
    import requests

    try:
        # Fetch catalog
        response = requests.get("https://giolaq.github.io/scrap-tv-feed/catalog.json", timeout=10)
        response.raise_for_status()
        catalog = response.json()

        items = catalog.get("items", [])

        return jsonify({
            "items": items,
            "count": len(items),
            "version": catalog.get("catalog_version", "unknown")
        })
    except Exception as e:
        return jsonify({"error": f"Failed to fetch catalog: {str(e)}"}), 500


@app.route('/api/videos', methods=['GET'])
def list_videos():
    """List all generated videos."""
    videos_dir = os.path.join(os.path.dirname(__file__), 'generated_videos')

    if not os.path.exists(videos_dir):
        return jsonify({"videos": [], "count": 0})

    videos = []
    for filename in os.listdir(videos_dir):
        if filename.endswith('.mp4'):
            filepath = os.path.join(videos_dir, filename)
            stat = os.stat(filepath)
            videos.append({
                "filename": filename,
                "url": f"/api/videos/{filename}",
                "size": stat.st_size,
                "created": datetime.fromtimestamp(stat.st_mtime).isoformat()
            })

    # Sort by creation time, newest first
    videos.sort(key=lambda x: x['created'], reverse=True)

    return jsonify({"videos": videos, "count": len(videos)})


@app.route('/api/videos/<filename>', methods=['GET'])
def serve_video(filename):
    """Serve a video file from the generated_videos directory."""
    videos_dir = os.path.join(os.path.dirname(__file__), 'generated_videos')

    # Security: prevent directory traversal
    if '..' in filename or '/' in filename or '\\' in filename:
        return jsonify({"error": "Invalid filename"}), 400

    # Check if file exists
    filepath = os.path.join(videos_dir, filename)
    if not os.path.exists(filepath):
        return jsonify({"error": "Video not found"}), 404

    return send_from_directory(videos_dir, filename, mimetype='video/mp4')


if __name__ == '__main__':
    print("=" * 80)
    print("AdGenius Web Application")
    print("=" * 80)
    print()

    # Report configuration status
    print("Checking configuration...")

    aws_region = os.environ.get("AWS_REGION")
    aws_access_key = os.environ.get("AWS_ACCESS_KEY_ID")
    wavespeed_api_key = os.environ.get("WAVESPEED_API_KEY")

    if aws_region:
        print(f"✓ AWS_REGION: {aws_region}")
    else:
        print("⚠️  AWS_REGION not set")
        print("   Fix: aws configure")
        print("   Or: export AWS_REGION=us-east-1")

    if aws_access_key:
        print("✓ AWS credentials configured")
    else:
        print("⚠️  AWS_ACCESS_KEY_ID not set")
        print("   Fix: aws configure")
        print("   Or: export AWS_ACCESS_KEY_ID=your-key")

    if wavespeed_api_key:
        print("✓ WAVESPEED_API_KEY configured")
    else:
        print("ℹ️  WAVESPEED_API_KEY not set (video generation disabled)")

    print()
    print("Starting web server...")
    print("Open your browser to: http://localhost:5000")
    print()
    print("Press Ctrl+C to stop")
    print("=" * 80)
    print()

    app.run(host='0.0.0.0', port=5000, debug=True, threaded=True)
