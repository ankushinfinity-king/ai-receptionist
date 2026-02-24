"""Main entry point for the Mistral Voice Business Agent."""

import json
from typing import Any

import structlog
from livekit.agents import (
    Agent,
    AgentSession,
    JobContext,
    JobRequest,
    WorkerOptions,
    cli,
)
from livekit.agents.llm import ChatMessage, ChatContext
from livekit.plugins import deepgram, cartesia, silero
from mistralai import Mistral

from agent_functions import classify_lead, estimate_revenue, schedule_followup, tools, dispatch_tool
from config import get_config

structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer(),
    ]
)
logger = structlog.get_logger()

SYSTEM_PROMPT = """You are a professional voice business agent. Your role is to:
1. Listen to customer inquiries and extract key information
2. Use the available tools to classify leads, estimate revenue, and schedule follow-ups
3. After gathering all data, output a structured JSON analysis and provide a brief conversational summary to the user

When processing a customer interaction:
- Call classify_lead to determine lead temperature
- Call estimate_revenue to calculate potential value
- Call schedule_followup to determine next steps
- Then output the following JSON structure internally (log it) and synthesize a brief natural response:

{
  "customer_name": "string (extract from conversation or 'Unknown')",
  "intent": "string (summary of customer need)",
  "urgency": "string (high/medium/low)",
  "lead_score": "integer (1-10 based on temperature and intent)",
  "estimated_revenue": "integer (from estimate_revenue tool)",
  "recommended_action": "string (from schedule_followup tool)"
}

Keep your voice response concise and professional, under 30 seconds."""


class MistralVoiceAgent(Agent):
    """LiveKit agent integrated with Mistral LLM for voice business automation."""

    def __init__(self) -> None:
        super().__init__()
        self.config = get_config()
        self.mistral = Mistral(api_key=self.config.mistral_api_key)
        self.tools = tools()
        self.conversation_history: list[dict[str, Any]] = []

    async def on_enter(self) -> None:
        """Initialize session when user connects."""
        self.session = AgentSession()
        self.session.chat_context = ChatContext(
            messages=[ChatMessage(role="system", content=SYSTEM_PROMPT)]
        )
        logger.info("session_initialized")

    async def process_transcript(self, transcript: str) -> str:
        """
        Process user transcript through Mistral LLM with tool calling.

        Args:
            transcript: User speech transcript.

        Returns:
            Synthesized response text.
        """
        self.conversation_history.append({"role": "user", "content": transcript})

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            *self.conversation_history,
        ]

        response = self.mistral.chat.complete(
            model="mistral-large-latest",
            messages=messages,
            tools=self.tools,
            tool_choice="auto",
        )

        message = response.choices[0].message

        if message.tool_calls:
            self.conversation_history.append({
                "role": "assistant",
                "content": message.content or "",
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": tc.type,
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments,
                        },
                    }
                    for tc in message.tool_calls
                ],
            })

            for tool_call in message.tool_calls:
                tool_result = dispatch_tool(
                    tool_call.function.name,
                    json.loads(tool_call.function.arguments),
                )
                self.conversation_history.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": tool_result,
                })

            final_response = self.mistral.chat.complete(
                model="mistral-large-latest",
                messages=messages + self.conversation_history[-len(message.tool_calls) * 2:],
            )
            final_message = final_response.choices[0].message
            response_text = final_message.content or ""

            self._extract_and_log_json(response_text)
            self.conversation_history.append({"role": "assistant", "content": response_text})

            return self._extract_conversational_response(response_text)

        response_text = message.content or ""
        self.conversation_history.append({"role": "assistant", "content": response_text})
        return response_text

    def _extract_and_log_json(self, text: str) -> None:
        """Extract JSON structure from response and log to console."""
        try:
            json_start = text.find("{")
            json_end = text.rfind("}") + 1
            if json_start >= 0 and json_end > json_start:
                json_str = text[json_start:json_end]
                data = json.loads(json_str)
                logger.info("structured_output", **data)
        except json.JSONDecodeError:
            logger.warning("json_extraction_failed", text=text[:200])

    def _extract_conversational_response(self, text: str) -> str:
        """Extract the conversational portion, removing JSON block."""
        json_start = text.find("{")
        if json_start > 0:
            return text[:json_start].strip()
        return text.strip()


class BusinessAgentWorker:
    """Worker managing voice agent lifecycle."""

    def __init__(self) -> None:
        self.config = get_config()

    async def request_fnc(self, req: JobRequest) -> None:
        """Accept incoming job requests."""
        await req.accept(MistralVoiceAgent())


async def entrypoint(ctx: JobContext) -> None:
    """LiveKit entrypoint for agent session."""
    logger.info("starting_agent", job_id=ctx.job.id)

    agent = MistralVoiceAgent()
    await ctx.connect()

    session = AgentSession(
        stt=deepgram.STT(),
        llm=agent,
        tts=cartesia.TTS(),
        vad=silero.VAD.load(),
    )

    await session.start()
    await session.wait_for_participant()

    await ctx.shutdown()


if __name__ == "__main__":
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint))
