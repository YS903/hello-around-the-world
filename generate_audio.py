
import json
import hashlib
import time
from pathlib import Path
from gtts import gTTS

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "content.json"
AUDIO_DIR = ROOT / "audio"

AUDIO_DIR.mkdir(exist_ok=True)

with open(DATA_PATH, "r", encoding="utf-8") as f:
    data = json.load(f)


def file_hash(text):
    return hashlib.sha256(
        str(text).encode("utf-8")
    ).hexdigest()


texts = set()

# 단어와 예문
for word in data["words"]:
    texts.add(word["word"])
    texts.add(word["example"])

# 장면별 전체 본문과 개별 문장
for scene in data["scenes"]:
    sentences = scene["sentences"]

    full_text = " ".join(
        sentence[0] for sentence in sentences
    )

    texts.add(full_text)

    for sentence in sentences:
        texts.add(sentence[0])


texts = sorted(texts)

print(f"총 {len(texts)}개의 음성 파일을 생성합니다.")

for index, text in enumerate(texts, 1):
    filename = file_hash(text) + ".mp3"
    output_path = AUDIO_DIR / filename

    if output_path.exists():
        print(f"[{index}/{len(texts)}] 이미 존재함")
        continue

    try:
        tts = gTTS(
            text=text,
            lang="en",
            tld="com"
        )

        tts.save(str(output_path))

        print(f"[{index}/{len(texts)}] 생성 완료: {text}")

        time.sleep(0.3)

    except Exception as e:
        print(f"[오류] {text}")
        print(e)


print("음성 파일 생성 작업이 끝났습니다.")
