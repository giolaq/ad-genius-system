# AdGenius Architecture

## System Overview

AdGenius is a multi-agent AI system built on the Anthropic Strands framework that orchestrates 5 specialized AI agents to create personalized video advertisements.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         Web Interface                            │
│                     (templates/index.html)                       │
└────────────────────────────────┬────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                       Flask Web App                              │
│                      (web_app.py)                                │
│                                                                   │
│  • Job Management (JobManager class)                             │
│  • REST API Endpoints                                            │
│  • Server-Sent Events (SSE) streaming                            │
│  • Background job execution                                      │
└────────────────────────────────┬────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Orchestration Layer                           │
│                     (main.py)                                    │
│                                                                   │
│  Mode Selection:                                                 │
│  ┌──────────────────┐         ┌──────────────────┐              │
│  │  Swarm Mode      │         │  Graph Mode      │              │
│  │  (ad_swarm.py)   │         │  (production_    │              │
│  │                  │         │   graph.py)      │              │
│  │ • Autonomous     │         │ • Structured     │              │
│  │ • Dynamic flow   │         │ • Fixed pipeline │              │
│  │ • Real-time SSE  │         │ • Deterministic  │              │
│  └──────────────────┘         └──────────────────┘              │
└────────────────────────────────┬────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                        Agent Pipeline                            │
│                      (agents/ directory)                         │
│                                                                   │
│  1. Viewer Analytics Agent                                       │
│     ├─ Analyzes viewing patterns                                │
│     ├─ Builds psychological persona                             │
│     └─ Tools: analyze_viewing_patterns, build_viewer_persona    │
│                                                                   │
│  2. Content Recommender Agent                                    │
│     ├─ Finds matching content                                   │
│     ├─ Calculates affinity scores                               │
│     └─ Tools: recommend_content, search_catalog                 │
│                                                                   │
│  3. Ad Strategist Agent                                          │
│     ├─ Designs creative concepts                                │
│     ├─ Defines messaging & visual approach                      │
│     └─ Tools: create_ad_concepts                                │
│                                                                   │
│  4. Prompt Generator Agent                                       │
│     ├─ Converts concepts to video prompts                       │
│     ├─ Adds technical specifications                            │
│     └─ Tools: generate_video_prompts                            │
│                                                                   │
│  5. Video Generator Agent (Optional)                             │
│     ├─ Generates actual video files                             │
│     ├─ Downloads and stores locally                             │
│     └─ Tools: generate_video_from_prompt (Wavespeed API)        │
└────────────────────────────────┬────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                       Tools & Services                           │
│                      (tools/ directory)                          │
│                                                                   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ catalog_tools.py                                         │   │
│  │ • Fetch content catalog from remote API                 │   │
│  │ • In-memory caching (1-hour TTL)                         │   │
│  │ • Search and filter capabilities                        │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ persona_builder.py                                       │   │
│  │ • Pattern analysis (frequency, diversity, quality)      │   │
│  │ • Archetype identification (5 types)                    │   │
│  │ • Psychological profiling                               │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ prompt_templates.py                                      │   │
│  │ • Video prompt engineering templates                    │   │
│  │ • Style and format guidelines                           │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ nova_reel_tools.py                                       │   │
│  │ • Wavespeed AI API integration                          │   │
│  │ • Video generation & polling                            │   │
│  │ • Download management                                   │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                    External Services                             │
│                                                                   │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────┐   │
│  │  AWS Bedrock     │  │  Content Catalog │  │  Wavespeed   │   │
│  │  (Claude 3.5     │  │  API             │  │  AI API      │   │
│  │   Sonnet)        │  │  (Remote)        │  │  (Optional)  │   │
│  └──────────────────┘  └──────────────────┘  └──────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

## Data Flow

### 1. Request Initiation
```
User Input (Web UI)
  ↓
POST /api/generate
  ↓
JobManager creates job
  ↓
Background thread starts execution
```

### 2. Agent Execution (Graph Mode)
```
User ID + Viewing History
  ↓
[Viewer Analytics Agent]
  ├─ Calls: analyze_viewing_patterns()
  ├─ Calls: build_viewer_persona()
  └─ Output: Viewer Persona Object
      ↓
[Content Recommender Agent]
  ├─ Input: Viewer Persona
  ├─ Calls: fetch_catalog(), recommend_content()
  └─ Output: Top 3 Content Recommendations
      ↓
[Ad Strategist Agent]
  ├─ Input: Persona + Recommendations
  ├─ Calls: create_ad_concepts()
  └─ Output: 3 Ad Concepts with visual/messaging strategy
      ↓
[Prompt Generator Agent]
  ├─ Input: Ad Concepts
  ├─ Calls: generate_video_prompts()
  └─ Output: Video Generation Prompts (with A/B variants)
      ↓
[Video Generator Agent] (if enabled)
  ├─ Input: Video Prompts
  ├─ Calls: generate_video_from_prompt() → Wavespeed API
  ├─ Polls for completion
  ├─ Downloads video file
  └─ Output: Video URL + local file path
```

### 3. Real-Time Updates (Swarm Mode)
```
Agent Execution
  ↓
StreamingAgentHook.after_invocation()
  ↓
Extracts agent name, reasoning, outputs
  ↓
Formats update message
  ↓
Sends to SSE stream
  ↓
Frontend receives update
  ↓
Updates UI (agent cards, console logs, progress bar)
```

## Key Components

### Web Application (`web_app.py`)

**Responsibilities**:
- HTTP request handling
- Job lifecycle management
- Real-time streaming via SSE
- Video file serving
- Result parsing and presentation

**Key Classes**:
- `JobManager`: Tracks all jobs, status, logs, and results
- `extract_first_prompt()`: Extracts video prompts from agent outputs

**API Endpoints**:
```
POST   /api/generate           → Start new job
GET    /api/job/{id}           → Get job status & results
GET    /api/job/{id}/stream    → SSE stream of updates
GET    /generated_videos/{id}  → Download video file
```

### Orchestration Layer (`main.py`)

**Responsibilities**:
- Mode selection (Swarm vs Graph)
- Agent initialization
- Pipeline execution
- Hook management

**Classes**:
- `AdGeniusOrchestrator`: Main entry point, manages execution flow
- `AdProductionGraph` (in `production_graph.py`): LangGraph-based pipeline
- `Ad`GeniusSwarm` (in `ad_swarm.py`): Strands-based autonomous collaboration

### Agents (`agents/` directory)

Each agent is a specialized Claude 3.5 Sonnet instance with:
- **System Prompt**: Defines role, capabilities, guidelines
- **Tools**: Functions the agent can invoke
- **Handoff Targets** (Swarm mode): Other agents it can transfer to

**Agent Creation Pattern**:
```python
def create_<agent>_agent():
    return Agent(
        name="agent_name",
        model=get_<agent>_model(),
        instruction=SYSTEM_PROMPT,
        tools=[tool1, tool2, ...],
        handoff_agents=[next_agent]  # Swarm only
    )
```

### Tools (`tools/` directory)

**Tool Decorator**:
```python
from strands import tool

@tool
def my_tool(param: str) -> dict:
    """Tool description for the agent"""
    # Implementation
    return result
```

**Caching Strategy**:
- Catalog: 1-hour in-memory cache
- Reduces API calls to remote catalog
- Automatic expiry and refresh

### Configuration (`config/bedrock_config.py`)

Centralized configuration for:
- AWS credentials (auto-loaded from CLI)
- Model IDs and parameters
- Catalog URL endpoint
- Orchestration settings

## Orchestration Modes Comparison

| Feature | Swarm Mode | Graph Mode |
|---------|------------|------------|
| **Flow** | Dynamic, agent-decided | Fixed, predefined |
| **Execution** | Non-deterministic | Deterministic |
| **Streaming** | Real-time SSE updates | Batch updates |
| **Best For** | Development, debugging | Production, batch |
| **Handoffs** | Agent-initiated | Pre-configured edges |
| **Predictability** | Lower | Higher |

## Streaming Architecture

### How Real-Time Updates Work

1. **Hook Registration**:
   ```python
   streaming_hook = StreamingAgentHook(callback=send_update)
   orchestrator = AdGeniusOrchestrator(hooks=[streaming_hook])
   ```

2. **Agent Invocation**:
   - Agent completes reasoning
   - `after_invocation()` hook fires
   - Extracts agent name, reasoning, tool calls, outputs

3. **Message Formatting**:
   ```python
   {
       "event": "agent_update",
       "agent": "analytics",
       "status": "completed",
       "reasoning": "...",
       "outputs": {...}
   }
   ```

4. **SSE Transmission**:
   - Flask streams via `/api/job/{id}/stream`
   - Frontend EventSource listens
   - UI updates in real-time

## Video Generation Workflow

### Prompt Extraction Strategy

**Problem**: Agents output conversational text, not structured prompts.

**Solution**: Extract from creative_strategy agent visual descriptions.

**Implementation** (`web_app.py:607-665`):
```python
1. Check if prompts extracted via regex
2. If not, fallback to creative_strategy agent
3. Parse "Core Concept" and "Visual Approach" sections
4. Combine into rich video prompt
5. Example output:
   "From PowerPoint to Paw-er Moves: Your Next Favorite Office Comedy.
    Split-screen comparing familiar presentation moments with new office scenarios.
    Warm, vibrant corporate aesthetic. Quick cuts between relatable office moments.
    Cinematic quality, professional production, 5 seconds."
```

### Wavespeed API Integration

**Flow**:
```
generate_video_from_prompt(prompt)
  ↓
POST https://api.wavespeed.ai/v1/predictions
  {
    "prompt": "...",
    "resolution": "1280*720",
    "duration": 5
  }
  ↓
Returns: {"id": "...", "status": "processing"}
  ↓
Poll every 5s: GET /predictions/{id}
  ↓
Status: "processing" → "completed"
  ↓
Download video from CDN URL
  ↓
Save to generated_videos/video_{timestamp}_{id}.mp4
```

## Error Handling

### Catalog Access Failures
- Retry with exponential backoff
- Fall back to cached data
- Log warning, continue with stale data

### Video Generation Failures
- Log detailed error from Wavespeed API
- Continue pipeline (video is optional)
- Present error to user with troubleshooting tips

### Agent Execution Failures
- Catch exceptions in orchestrator
- Mark job as failed
- Preserve partial results
- Return error details to user

## Performance Considerations

### Caching
- **Catalog**: 1-hour TTL, reduces API calls
- **No agent caching**: Each request is fresh

### Concurrency
- Web app uses threading for background jobs
- Single job per thread
- Multiple concurrent users supported

### Streaming
- SSE reduces polling overhead
- Updates sent only when available
- Connection kept alive with heartbeat

## Security

### AWS Credentials
- Loaded from AWS CLI configuration
- Environment variables as fallback
- Never stored in code

### API Keys
- Wavespeed API key via environment variable
- Not exposed to frontend
- Server-side only

### Input Validation
- User IDs sanitized
- Viewing history validated
- File paths restricted to `generated_videos/`

## Deployment

### Production Checklist
- [ ] Use Graph mode for deterministic execution
- [ ] Set up AWS credentials with IAM role (not keys)
- [ ] Configure proper CORS origins
- [ ] Use production WSGI server (not Flask dev server)
- [ ] Enable HTTPS
- [ ] Set up log rotation
- [ ] Monitor AWS Bedrock quota
- [ ] Implement rate limiting

### Scaling Considerations
- Each agent call is a Bedrock API request (cost)
- Video generation takes 2-3 minutes (latency)
- Consider async processing for large batches
- Implement job queuing (Celery, RQ)

## Future Enhancements

1. **Database Storage**
   - Persist jobs and results
   - Enable job history and analytics

2. **Authentication**
   - User accounts
   - API key authentication

3. **Batch Processing**
   - Process multiple users
   - Export results to CSV/JSON

4. **Advanced Video Generation**
   - Multiple video variants
   - Custom resolution/duration
   - Video editing capabilities

5. **Analytics Dashboard**
   - Job success rates
   - Agent performance metrics
   - Cost tracking

---

**Document Version**: 1.0
**Last Updated**: 2025-11-29
**Maintained By**: Development Team
