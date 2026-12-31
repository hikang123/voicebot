import sys
import unittest
from unittest.mock import MagicMock, patch

from c2_voicebot import answer, speak, timestamp, transcribe


class VoicebotTests(unittest.TestCase):
    def test_korean_transcription(self):
        client = MagicMock()
        call = client.audio.transcriptions.create
        call.return_value.text = " 안녕하세요 "
        self.assertEqual(transcribe(client, b"test"), "안녕하세요")
        call.assert_called_once_with(model="whisper-1",
                                     file=("question.wav", b"test", "audio/wav"), language="ko")

    def test_context(self):
        client = MagicMock()
        call = client.chat.completions.create
        call.return_value.choices[0].message.content = " 답변 "
        history = [("user", "10:00", str(i)) for i in range(18)]
        self.assertEqual(answer(client, history, "질문"), "답변")
        messages = call.call_args.kwargs["messages"]
        self.assertEqual(len(messages), 14)
        self.assertEqual(messages[1]["content"], "6")
        self.assertEqual(messages[-1], {"role": "user", "content": "질문"})
        self.assertEqual(len(history), 18)

    def test_speech(self):
        module = MagicMock()
        module.gTTS.return_value.write_to_fp.side_effect = lambda buf: buf.write(b"mock")
        with patch.dict(sys.modules, {"gtts": module}):
            self.assertEqual(speak("안녕하세요"), b"mock")
        self.assertEqual(module.gTTS.call_args.kwargs["lang"], "ko")

    def test_clock(self):
        self.assertRegex(timestamp(), r"^[0-2][0-9]:[0-5][0-9]$")


if __name__ == "__main__":
    unittest.main()
