import os
from faster_whisper import WhisperModel

input_folder = "downloads"
output_folder = "transcripts"
os.makedirs(output_folder, exist_ok=True)

def transcribe_all():
    model = WhisperModel("medium", device="cpu")

    audio_files = [
        f for f in os.listdir(input_folder)
        if f.lower().endswith((".mp3", ".wav", ".flac", ".m4a", ".ogg"))
    ]

    total_files = len(audio_files)
    print(f"Found {total_files} audio files.\n")

    for idx, file in enumerate(audio_files, 1):
        base_name = os.path.splitext(file)[0]
        output_path = os.path.join(output_folder, base_name + ".txt")

        if os.path.exists(output_path):
            print(f"[{idx}/{total_files}] Skipping {file} — transcript already exists.")
            continue

        audio_path = os.path.join(input_folder, file)
        print(f"[{idx}/{total_files}] Transcribing: {file} ...")

        try:
            segments, info = model.transcribe(audio_path)
            full_text = "\n".join(segment.text.strip() for segment in segments if segment.text.strip())

            with open(output_path, "w", encoding="utf-8") as f:
                f.write(full_text)

            print(f"[{idx}/{total_files}] Done: {file}\n")

        except Exception as e:
            print(f"[{idx}/{total_files}] Error processing {file}: {e}\n")


if __name__ == "__main__":
    transcribe_all()
