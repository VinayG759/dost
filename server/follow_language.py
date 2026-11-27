"""For users whose language is "auto" (decision 2: blind users and students
speak their own language): speech-to-text detects the language of each
sentence, and this tells the voice to speak that language from then on.
Claude already answers in the language it hears; the voice must match it.
"""

from loguru import logger

from pipecat.frames.frames import Frame, TranscriptionFrame, TTSUpdateSettingsFrame
from pipecat.processors.frame_processor import FrameDirection, FrameProcessor
from pipecat.services.sarvam.tts import SarvamTTSService


class FollowLanguage(FrameProcessor):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.current = None

    async def process_frame(self, frame: Frame, direction: FrameDirection):
        await super().process_frame(frame, direction)
        if isinstance(frame, TranscriptionFrame) and frame.language and frame.language != self.current:
            logger.info(f"LANGUAGE now {frame.language}")
            self.current = frame.language
            await self.push_frame(TTSUpdateSettingsFrame(
                delta=SarvamTTSService.Settings(language=frame.language)))
        await self.push_frame(frame, direction)
