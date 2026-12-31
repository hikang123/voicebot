# 미니 프로젝트 1 · 다온 음성 비서

마이크 녹음 → Whisper 한국어 받아쓰기 → 대화형 AI → gTTS 한국어 음성 출력.
한국 시각으로 대화를 표시하고 최근 6회 대화를 답변에 반영합니다.

## Windows 10·11에서 실행

1. [Windows용 Python](https://www.python.org/downloads/windows/)에서 Python 3.12 64비트와 Python Launcher를 설치합니다.
2. [프로젝트 ZIP 다운로드](https://github.com/hikang123/voicebot/archive/refs/heads/main.zip) 후 **모두 압축 풀기**를 선택합니다.
3. 압축을 푼 폴더에서 **start_windows.bat**을 더블클릭합니다. 인터넷 연결이 필요합니다.
4. 실행기가 같은 폴더에 `donga` 가상환경을 만들고 패키지 설치와 테스트를 진행합니다. 브라우저가 열리지 않으면 콘솔에 표시된 로컬 주소를 엽니다.
5. 체험 모드에서 동작을 확인합니다. 종료할 때 실행 창에서 Ctrl+C를 누릅니다.

기본 녹음기는 FFmpeg 없이 작동합니다. 수업용 녹음기를 쓰려면 PowerShell에서 아래 명령으로 설치 후 터미널과 VS Code를 다시 열고 실행합니다.

```powershell
winget install --id Gyan.FFmpeg --exact --source winget
ffmpeg -version
ffprobe -version
```

보안 설정이나 PowerShell 실행 정책을 변경할 필요가 없습니다. VS Code에서는 `donga\Scripts\python.exe`를 선택합니다. 기존 환경이 호환되지 않으면 ZIP을 새 폴더에 풀어 다시 실행합니다.

## macOS에서 실행

Python 3.12 권장. 터미널에서 프로젝트 폴더로 이동한 뒤 아래 명령을 실행합니다.
실행 스크립트가 donga를 자동 생성합니다. 설치하려면 인터넷 연결이 필요합니다.

```sh
bash 실행.command
```

수동으로 시작하려면 새 폴더에서 최초 한 번만 `python3.12 -m venv donga`로 생성합니다.

```sh
source donga/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run c2_voicebot.py
```

VS Code에서 Python: Select Interpreter를 열어 donga/bin/python을 선택합니다.
Windows PowerShell은 `py -3.12 -m venv donga`와 `.\donga\Scripts\Activate.ps1`을 사용합니다.
수업 예제 녹음기는 FFmpeg가 필요합니다. macOS에서는 `brew install ffmpeg`로 설치할 수 있습니다.
Python 3.12에는 audioop가 포함되므로 audioop-lts는 3.13 이상에서만 설치됩니다.

## 시연

1. 체험 모드에서 질문을 입력하고 전송하면 고정 예시 답변이 표시됩니다.
2. AI 대화를 선택하고 본인 API 키를 입력합니다. 이 모드에서는 비용이 발생할 수 있습니다.
3. 마이크 권한을 허용하고 60초 이내로 녹음한 뒤 멈추고 전송합니다.
4. 받아쓴 문장과 답변, 한국 시각을 확인하고 오디오를 재생하거나 MP3로 저장합니다.
5. 후속 질문을 입력해 문맥을 확인합니다. 대화 초기화로 이력을 비웁니다.
6. 수업 예제 녹음기를 켜면 streamlit-audiorecorder를 사용합니다. 기본 녹음기는 st.audio_input입니다.

실제 음성과 대화는 OpenAI로, 음성 합성용 답변은 Google로 전송됩니다.
로컬에서만 필요하면 .env에 본인 OPENAI_API_KEY를 설정합니다. 실제 키, 개인 녹음, .env, donga 폴더는 공유하지 마세요.
공개 배포에서는 운영자 키를 연결하지 말고 사용자별 입력을 사용하세요. 신뢰하는 서버에서만 키를 입력하세요.

## 배포 설정

GitHub 저장소 voicebot · 브랜치 main · 시작 파일 c2_voicebot.py · Python 3.12.
Streamlit Community Cloud에서 GitHub 저장소를 연결하고 위 설정으로 배포합니다.
수업 표기 package.txt와 클라우드가 읽는 packages.txt에 동일하게 ffmpeg를 기재했습니다.
배포 후 HTTPS 주소에서 마이크 권한을 확인합니다.

## 테스트

`python -m unittest -v`는 외부 호출을 모의 객체로 대체합니다. 실제 API 및 마이크는 시연 절차로 따로 확인합니다.
