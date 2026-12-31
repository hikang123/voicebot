"""동아 AI랩 미니 프로젝트 1 · 음성 비서."""
import io
import os
from datetime import datetime, timedelta, timezone
from shutil import which

PROMPT = "한국어 음성 비서입니다. 질문에 정확하고 친절하게, 읽기 좋은 세 문장 이내로 답하세요."
LIMIT = 60


def timestamp():
    return datetime.now(timezone(timedelta(hours=9), "KST")).strftime("%H:%M")


def transcribe(client, data):
    return client.audio.transcriptions.create(
        model="whisper-1", file=("question.wav", data, "audio/wav"), language="ko"
    ).text.strip()


def answer(client, history, question):
    messages = [{"role": "system", "content": PROMPT}]
    messages.extend({"role": role, "content": text} for role, _, text in history[-12:])
    messages.append({"role": "user", "content": question})
    result = client.chat.completions.create(
        model="gpt-4o-mini", messages=messages, max_tokens=350
    )
    return (result.choices[0].message.content or "").strip()


def speak(text):
    from gtts import gTTS
    buf = io.BytesIO()
    gTTS(text=text, lang="ko", timeout=12).write_to_fp(buf)
    return buf.getvalue()


def main():
    import streamlit as st
    from openai import OpenAI
    from dotenv import load_dotenv

    st.set_page_config(page_title="다온 | 음성 비서", page_icon="🎙️")
    load_dotenv(override=False)
    state = st.session_state
    state.setdefault("turn", 0)
    state.setdefault("chat", [])
    state.setdefault("mode", "체험")
    state.setdefault("mp3", None)

    def reset():
        state.turn += 1
        state.chat = []
        state.tts_error = False
        state.mp3 = None

    with st.sidebar:
        st.header("대화 설정")
        mode = st.radio("사용 모드", ["체험", "AI 대화"], key="mode", on_change=reset)
        if mode == "AI 대화":
            key = os.getenv("OPENAI_API_KEY", "").strip()
            if not key:
                key = st.text_input("내 OpenAI API 키", type="password",
                                    key="secret_" + str(state.get("generation", 0))).strip()
            st.caption("전송 시 음성·질문 및 최근 대화가 OpenAI로 전달됩니다. API 요금이 발생할 수 있습니다.")
            voice = st.checkbox("답변을 음성으로 듣기", True)
            if voice:
                st.caption("답변 텍스트가 Google 음성 합성 서비스로 전송됩니다.")
            if st.button("대화와 입력한 키 지우기"):
                state.generation = state.get("generation", 0) + 1
                reset()
                st.rerun()
        if st.button("대화 초기화", use_container_width=True):
            reset()
            st.rerun()
        st.caption("동아 AI랩 · 미니 프로젝트 1")

    st.title("다온, 음성 비서")
    st.caption("질문을 녹음하거나 직접 입력하세요. 대화 시각은 한국 시간입니다.")
    if mode == "체험":
        st.info("체험 모드는 예시 답변만 표시합니다. 실제 음성 인식과 합성은 AI 대화 모드에서 사용할 수 있습니다.")
    else:
        st.caption("녹음을 멈춘 뒤 전송을 눌러 주세요. 한 번에 최대 60초까지 가능합니다.")

    for role, when, text in state.chat:
        with st.chat_message(role):
            st.caption(("나" if role == "user" else "다온") + " · " + when)
            st.text(text)
    if state.get("tts_error"):
        st.warning("음성 합성에 실패해 글로만 답변합니다.")
    if state.mp3 and mode == "AI 대화" and voice:
        st.audio(state.mp3, format="audio/mp3")
        st.download_button("답변 MP3 저장", state.mp3, "daon.mp3", "audio/mpeg")

    turn = str(state.turn)
    data = None
    if mode == "AI 대화":
        available = bool(which("ffmpeg") and which("ffprobe"))
        if not available:
            st.caption("FFmpeg가 없어 기본 녹음기를 사용합니다. 마이크 녹음은 그대로 가능합니다.")
        legacy = available and st.checkbox("수업 예제 녹음기 사용 (FFmpeg 필요)", key="legacy")
        if legacy:
            from audiorecorder import audiorecorder
            clip = audiorecorder("녹음 시작", "녹음 종료", key="rec_" + turn)
            if len(clip) > LIMIT * 1000:
                st.warning("60초 이내로 다시 녹음하세요.")
            elif len(clip):
                buf = io.BytesIO()
                clip.set_channels(1).set_frame_rate(16000).export(buf, format="wav")
                data = buf.getvalue()
                st.audio(data, format="audio/wav")
        else:
            audio = st.audio_input("질문 녹음", key="audio_" + turn)
            if audio:
                import wave
                try:
                    raw = audio.getvalue()
                    with wave.open(io.BytesIO(raw)) as wav:
                        duration = wav.getnframes() / wav.getframerate()
                    if 0 < duration <= LIMIT and len(raw) <= 24000000:
                        data = raw
                    else:
                        st.warning("60초 이내로 다시 녹음하세요.")
                except (wave.Error, EOFError, ZeroDivisionError):
                    st.warning("녹음 파일을 읽지 못했습니다. 다시 녹음하세요.")

    question = st.text_input("직접 입력", placeholder="예: 오늘 공부 계획을 세워 줘",
                             key="question_" + turn, max_chars=1500).strip()
    if not st.button("전송", type="primary", use_container_width=True):
        return
    if question and data:
        st.warning("녹음과 텍스트 중 하나만 남겨 주세요.")
        return
    if not question and not data:
        st.warning("질문을 입력하거나 녹음하세요.")
        return
    when = timestamp()
    if mode == "체험":
        reply = "체험용 예시입니다. 오늘은 25분 동안 한 가지 주제를 공부하고 5분 쉬어 보세요."
    else:
        if not key:
            st.warning("사이드바에 본인의 API 키를 입력하세요.")
            return
        try:
            client = OpenAI(api_key=key, timeout=40, max_retries=0)
            if data:
                with st.spinner("녹음을 글로 옮기고 있어요."):
                    question = transcribe(client, data)
                if not question:
                    st.warning("인식된 말이 없습니다. 다시 녹음하세요.")
                    return
            with st.spinner("답변을 준비하고 있어요."):
                reply = answer(client, state.chat, question)
            if not reply:
                st.warning("응답이 비어 있습니다. 다시 시도하세요.")
                return
        except Exception:
            st.error("요청을 완료하지 못했습니다. API 키, 사용 한도와 연결을 확인하세요.")
            return
    state.chat.extend([("user", when, question), ("assistant", timestamp(), reply)])
    state.mp3 = None
    state.tts_error = False
    if mode == "AI 대화" and voice:
        try:
            with st.spinner("답변을 음성으로 바꾸고 있어요."):
                state.mp3 = speak(reply)
        except Exception:
            state.tts_error = True
    state.turn += 1
    st.rerun()


if __name__ == "__main__":
    main()
