import downoald_calls
import calls_transcribe

def main():
    print("📥 Starting download...")
    downoald_calls.download_all()   # вызываем функцию из download_audio.py

    print("🎧 Starting transcription...")
    calls_transcribe.transcribe_all()  # вызываем функцию из transcribe_audio.py

    print("✅ All tasks completed.")

if __name__ == "__main__":
    main()
