"""
Real-time streaming hook for agent execution updates.

This hook captures agent completions and streams them to the web UI.
"""

from strands.hooks import HookProvider, AfterInvocationEvent
from typing import Callable, Dict, Any


class StreamingAgentHook(HookProvider):
    """Hook that streams agent execution steps in real-time."""

    def __init__(self, callback: Callable[[Dict[str, Any]], None]):
        """
        Initialize the streaming hook.

        Args:
            callback: Function to call when an agent completes (receives agent_step dict)
        """
        self.callback = callback
        self.agent_counter = 0

    def after_invocation(self, event: AfterInvocationEvent) -> None:
        """Called after each agent invocation completes."""
        try:
            # Extract agent information
            agent_name = event.agent.name if hasattr(event.agent, 'name') else f"agent_{self.agent_counter}"
            self.agent_counter += 1

            print(f"[StreamingHook] Agent completed: {agent_name}")  # Debug log

            # Determine status based on stop reason
            status = "completed"
            if hasattr(event.result, 'stop_reason'):
                stop_reason = str(event.result.stop_reason).lower()
                if 'error' in stop_reason or 'failed' in stop_reason:
                    status = "failed"

            # Extract reasoning from the result
            reasoning = ""
            if hasattr(event.result, 'message'):
                message = event.result.message
                if isinstance(message, dict) and 'content' in message:
                    content_array = message.get('content', [])
                    text_parts = []
                    for item in content_array:
                        if isinstance(item, dict) and 'text' in item:
                            text_parts.append(item.get('text', ''))
                    reasoning = '\n'.join(text_parts)
                elif isinstance(message, str):
                    reasoning = message

            # Fallback: use str representation
            if not reasoning and event.result:
                reasoning = str(event.result).strip()

            # Create agent step
            agent_step = {
                "agent": agent_name,
                "status": status,
                "reasoning": reasoning[:2000] if reasoning else "Processing...",  # Limit size for streaming
                "type": "reasoning",
                "timestamp": event.timestamp if hasattr(event, 'timestamp') else None
            }

            print(f"[StreamingHook] Sending step to callback: {agent_name}, reasoning length: {len(agent_step['reasoning'])}")  # Debug log

            # Call the callback with the agent step
            self.callback(agent_step)

            print(f"[StreamingHook] Callback completed for: {agent_name}")  # Debug log

        except Exception as e:
            # Log error but don't break execution
            print(f"[StreamingHook] ERROR: {e}")
            import traceback
            traceback.print_exc()


def create_streaming_hook(job_manager, job_id: str) -> StreamingAgentHook:
    """
    Create a streaming hook that updates a specific job.

    Args:
        job_manager: JobManager instance
        job_id: Job ID to update

    Returns:
        StreamingAgentHook instance
    """
    def callback(agent_step: Dict[str, Any]):
        job_manager.add_agent_step(job_id, agent_step)

    return StreamingAgentHook(callback)
