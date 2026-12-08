"""Speech synthesis provider adapters."""

from supra.services.speech_synthesizers.edge import EdgeTtsSynthesizer
from supra.services.speech_synthesizers.gemini import GeminiTtsSynthesizer

__all__ = ["EdgeTtsSynthesizer", "GeminiTtsSynthesizer"]
