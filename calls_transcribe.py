import os
from faster_whisper import WhisperModel
from tqdm import tqdm


def transcribe_all(audio_folder="downloads", transcripts_folder="transcripts",
                   model_size="medium", device="cpu"):
    """
    Транскрибує всі аудіофайли з вказаної папки та зберігає результати у вигляді .txt.
    Підтримуються формати .mp3 та .mp4.
    """

    os.makedirs(transcripts_folder, exist_ok=True)

    # Ініціалізація моделі
    print(f"🔹 Завантаження моделі Whisper ({model_size})...")
    model = WhisperModel(model_size, device=device, compute_type="int8")

    # Пошук аудіофайлів
    audio_files = [
        f for f in os.listdir(audio_folder)
        if f.lower().endswith((".mp3", ".mp4"))
    ]

    if not audio_files:
        print("⚠️ У папці немає аудіофайлів для обробки.")
        return

    print(f"🎧 Знайдено {len(audio_files)} аудіофайлів для транскрипції.\n")

    # Обробка кожного файлу
    for file in tqdm(audio_files, desc="Transcribing"):
        audio_path = os.path.join(audio_folder, file)
        out_path = os.path.join(
            transcripts_folder, os.path.splitext(file)[0] + ".txt"
        )

        if os.path.exists(out_path):
            print(f"⏩ Пропускаємо {file} — транскрипт вже існує.")
            continue

        try:
            segments, _ = model.transcribe(audio_path, language="uk", beam_size=5)
            text = " ".join([segment.text.strip() for segment in segments])

            with open(out_path, "w", encoding="utf-8") as f:
                f.write(text)

        except Exception as e:
            print(f"❌ Помилка при обробці {file}: {e}")

    print("\n✅ Усі файли транскрибовано!")


if __name__ == "__main__":
    # Якщо файл запущено безпосередньо — виконуємо транскрипцію
    transcribe_all()
