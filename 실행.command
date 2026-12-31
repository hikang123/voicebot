#!/bin/bash
set -e
cd "$(dirname "$0")"
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
if [[ ! -x donga/bin/python ]]; then
    if command -v python3.12 >/dev/null; then python3.12 -m venv donga; else python3 -m venv donga; fi
fi
source donga/bin/activate
python -m pip install -r requirements.txt
exec python -m streamlit run c2_voicebot.py --server.address localhost
