import os
import subprocess
from faster_whisper import WhisperModel
import torch
from transformers import pipeline
import re
import json
from datetime import datetime

INPUT_FOLDER = "downloads"
TRANSCRIPTS_FOLDER = "transcripts"
ANALYSIS_FOLDER = "analysis"

os.makedirs(TRANSCRIPTS_FOLDER, exist_ok=True)
os.makedirs(ANALYSIS_FOLDER, exist_ok=True)

# Проверка sentencepiece
try:
    import sentencepiece
except ImportError:
    raise ImportError("Пакет `sentencepiece` не знайдено. Встановіть: pip install sentencepiece")


def convert_to_wav(audio_path, wav_path):
    command = [
        "ffmpeg",
        "-y",
        "-i", audio_path,
        "-ar", "16000",
        "-ac", "1",
        wav_path
    ]
    subprocess.run(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)


def clean_text(text):
    text = re.sub(r"[^a-zA-Zа-яА-ЯіїєґІЇЄҐ0-9 .,;!?'\-\n]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def extract_field(patterns, text, default="невідомо"):
    for p in patterns:
        match = re.search(p, text, re.IGNORECASE)
        if match and match.group(1).strip():
            return match.group(1).strip()
    return default


def analyze_text(text):
    clean = clean_text(text.lower())

    manager = extract_field([r"менеджер(?:[^\w]+)([a-zа-яіїєґ'\- ]+)"], clean, default="невідомо")

    if "запис" in clean or "сервіс" in clean:
        request_type = "Запис на сервіс"
    elif "ремонт" in clean or "діагност" in clean:
        request_type = "Ремонт / діагностика"
    elif "питання" in clean or "ціна" in clean:
        request_type = "Консультація / уточнення"
    else:
        request_type = "Невідомо"

    complaint = extract_field(
        [r"проблем[аеио]\s*:?([^.]+)", r"тече\s+([^.]+)", r"не працю[єе]\s*([^.]+)"],
        clean,
        default="немає явної скарги",
    )

    car_info = {
        "Марка": extract_field([r"машин[аы] ([A-ZА-ЯЇЄҐa-zа-яіїєґ0-9]+)"], clean),
        "Рік": extract_field([r"(?:\b|[^0-9])(20\d{2}|19\d{2})(?:\b|[^0-9])"], clean),
        "Пробіг": extract_field([r"пробіг[:\s]+([\d ]{3,7})"], clean),
    }

    suggestion = extract_field([r"можемо записати(?: вас)? ([^.]+)", r"пропоную ([^.]+)"], clean, default="немає")
    result = "записаний" if "записав" in clean or "домовились" in clean else "невідомо"
    closing = extract_field([r"(дякую[^.]+)", r"(гарного дня[^.]+)", r"(до побачення[^.]+)"], clean, default="невідомо")

    return {
        "Менеджер": manager.title(),
        "Тип_звернення": request_type,
        "Інформація_про_авто": car_info,
        "Скарги_клієнта": complaint,
        "Пропозиція": suggestion,
        "Результат": result,
        "Завершення": closing,
    }


def translate_text(text, translator, chunk_size=400):
    chunks = [text[i:i + chunk_size] for i in range(0, len(text), chunk_size)]
    translated_chunks = []
    for idx, chunk in enumerate(chunks, 1):
        try:
            translated = translator(chunk, max_length=chunk_size)[0]['translation_text']
            translated_chunks.append(translated)
        except Exception as e:
            print(f"Помилка при перекладі чанку {idx}: {e}")
    return " ".join(translated_chunks)


def transcribe_translate_analyze():
    device_whisper = "cuda" if torch.cuda.is_available() else "cpu"
    device_translator = 0 if torch.cuda.is_available() else -1

    print(f"Whisper використовує пристрій: {device_whisper.upper()}")
    model = WhisperModel("medium", device=device_whisper)

    translator = pipeline("translation", model="Helsinki-NLP/opus-mt-ru-uk", device=device_translator)

    audio_files = [f for f in os.listdir(INPUT_FOLDER) if f.lower().endswith((".mp3", ".wav", ".flac", ".m4a", ".ogg", ".mp4"))]
    total_files = len(audio_files)
    print(f"Знайдено {total_files} аудіофайлів.\n")

    for idx, file in enumerate(audio_files, 1):
        base_name = os.path.splitext(file)[0]
        transcript_path = os.path.join(TRANSCRIPTS_FOLDER, base_name + ".txt")
        analysis_path = os.path.join(ANALYSIS_FOLDER, base_name + ".json")
        audio_path = os.path.join(INPUT_FOLDER, file)
        wav_path = os.path.join(INPUT_FOLDER, base_name + "_temp.wav")

        if os.path.exists(analysis_path):
            print(f"[{idx}/{total_files}] Пропускаємо {file} — аналіз вже є.")
            continue

        print(f"[{idx}/{total_files}] Обробка: {file} ...")

        try:
            convert_to_wav(audio_path, wav_path)

            segments, info = model.transcribe(wav_path)
            full_text = "\n".join(s.text.strip() for s in segments if s.text.strip())

            translated_text = translate_text(full_text, translator)

            analyzed_data = analyze_text(translated_text)

            result = {
                "meta": {
                    "file_name": file,
                    "analyzed_at": datetime.now().isoformat(timespec="seconds"),
                    "status": "success",
                },
                "data": analyzed_data,
            }

            # Save transcript and analysis
            with open(transcript_path, "w", encoding="utf-8") as f:
                f.write(translated_text)
            with open(analysis_path, "w", encoding="utf-8") as f:
                json.dump(result, f, ensure_ascii=False, indent=4)

            print(f"[{idx}/{total_files}] ✅ Готово: {file}\n")

        except Exception as e:
            print(f"[{idx}/{total_files}] Помилка обробки {file}: {e}\n")
        finally:
            if os.path.exists(wav_path):
                os.remove(wav_path)


if __name__ == "__main__":
    transcribe_translate_analyze()
