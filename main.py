import downoald_calls
import calls_transcribe
import text_cleaner
import analize_txt_call
import import_json_to_exsel


def main():
    print("📥 Starting download...")
    downoald_calls.download_all()  # 1️⃣ Скачивание звонков

    print("🎧 Starting transcription...")
    calls_transcribe.transcribe_all()  # 2️⃣ Расшифровка аудио

    print("🧹 Cleaning transcripts...")
    text_cleaner.clean_all_transcripts()  # 3️⃣ Очистка текста

    print("📝 Analyzing texts...")
    analize_txt_call.analyze_all_texts()  # 4️⃣ Анализ и создание JSON

    print("📊 Importing JSON to Excel...")
    import_json_to_exsel.import_json_to_excel(
        excel_path="Звіт прослуханих розмов.xlsx",
        analysis_folder="analysis"
    )  # 5️⃣ Импорт результатов анализа

    print("✅ All tasks completed successfully.")


if __name__ == "__main__":
    main()
