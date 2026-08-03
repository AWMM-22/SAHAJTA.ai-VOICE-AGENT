import asyncio
import logging
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

SYSTEM_PROMPT_PATH = Path(__file__).resolve().parent / "prompts" / "system_prompt.txt"


def load_system_prompt() -> str:
    if not SYSTEM_PROMPT_PATH.exists():
        logger.warning(f"System prompt not found at {SYSTEM_PROMPT_PATH}")
        return "You are a helpful AI voice assistant."
    return SYSTEM_PROMPT_PATH.read_text(encoding="utf-8").strip()


async def start_bot_webrtc():
    from pipecat.pipeline.pipeline import Pipeline
    from pipecat.pipeline.runner import PipelineRunner
    from pipecat.pipeline.task import PipelineParams, PipelineTask
    from pipecat.services.sarvam import SarvamSTTService, SarvamLLMService
    from pipecat.services.cartesia import CartesiaTTSService
    from pipecat.transports.services.daily import DailyParams, DailyTransport
    from pipecat.processors.aggregators.openai_llm_context import OpenAILLMContext

    sarvam_api_key = os.getenv("SARVAM_API_KEY", "")
    if not sarvam_api_key:
        logger.error("SARVAM_API_KEY not set in environment")
        sys.exit(1)

    system_prompt = load_system_prompt()
    logger.info(f"Loaded system prompt ({len(system_prompt)} chars)")

    transport = DailyTransport(
        params=DailyParams(
            room_url=os.getenv("DAILY_ROOM_URL", ""),
            api_key=os.getenv("DAILY_API_KEY", ""),
        )
    )

    stt = SarvamSTTService(
        api_key=sarvam_api_key,
        language="hi-IN",
    )

    llm = SarvamLLMService(
        api_key=sarvam_api_key,
        model="sarvam-105b",
        reasoning_effort="low",
    )

    tts = CartesiaTTSService(
        api_key=os.getenv("CARTESIA_API_KEY", ""),
        voice_id="default",
    )

    context = OpenAILLMContext(
        messages=[
            {"role": "system", "content": system_prompt},
        ]
    )

    pipeline = Pipeline(
        [
            transport.input(),
            stt,
            context,
            llm,
            tts,
            transport.output(),
        ]
    )

    task = PipelineTask(
        pipeline,
        PipelineParams(
            allow_interruptions=True,
            enable_metrics=True,
        ),
    )

    runner = PipelineRunner()
    await runner.run(task)


async def start_bot_twilio():
    from pipecat.pipeline.pipeline import Pipeline
    from pipecat.pipeline.runner import PipelineRunner
    from pipecat.pipeline.task import PipelineParams, PipelineTask
    from pipecat.services.sarvam import SarvamSTTService, SarvamLLMService
    from pipecat.services.cartesia import CartesiaTTSService
    from pipecat.transports.services.twilio import TwilioTransport, TwilioParams
    from pipecat.processors.aggregators.openai_llm_context import OpenAILLMContext

    sarvam_api_key = os.getenv("SARVAM_API_KEY", "")
    if not sarvam_api_key:
        logger.error("SARVAM_API_KEY not set in environment")
        sys.exit(1)

    system_prompt = load_system_prompt()
    logger.info(f"Loaded system prompt ({len(system_prompt)} chars)")

    transport = TwilioTransport(
        params=TwilioParams(
            account_sid=os.getenv("TWILIO_ACCOUNT_SID", ""),
            auth_token=os.getenv("TWILIO_AUTH_TOKEN", ""),
            twilio_phone=os.getenv("TWILIO_PHONE_NUMBER", ""),
        )
    )

    stt = SarvamSTTService(
        api_key=sarvam_api_key,
        language="hi-IN",
    )

    llm = SarvamLLMService(
        api_key=sarvam_api_key,
        model="sarvam-105b",
        reasoning_effort="low",
    )

    tts = CartesiaTTSService(
        api_key=os.getenv("CARTESIA_API_KEY", ""),
        voice_id="default",
    )

    context = OpenAILLMContext(
        messages=[
            {"role": "system", "content": system_prompt},
        ]
    )

    pipeline = Pipeline(
        [
            transport.input(),
            stt,
            context,
            llm,
            tts,
            transport.output(),
        ]
    )

    task = PipelineTask(
        pipeline,
        PipelineParams(
            allow_interruptions=True,
            enable_metrics=True,
        ),
    )

    runner = PipelineRunner()
    await runner.run(task)


if __name__ == "__main__":
    transport_type = sys.argv[1] if len(sys.argv) > 1 else "-t"
    transport_value = sys.argv[2] if len(sys.argv) > 2 else "webrtc"

    if transport_type == "-t":
        if transport_value == "webrtc":
            asyncio.run(start_bot_webrtc())
        elif transport_value == "twilio":
            asyncio.run(start_bot_twilio())
        else:
            print(f"Unknown transport: {transport_value}")
            print("Usage: python bot.py -t webrtc|twilio")
            sys.exit(1)
    else:
        print("Usage: python bot.py -t webrtc|twilio")
        sys.exit(1)
