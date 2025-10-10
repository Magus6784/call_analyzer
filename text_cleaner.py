import os
import re

TRANSCRIPTS_FOLDER = "transcripts"
CLEANED_FOLDER = "cleaned"

os.makedirs(CLEANED_FOLDER, exist_ok=True)


def clean_text(text: str) -> str:
    """Очищает текст после транскрипции и делает его более читабельным."""
    text = text.strip()

    # Нормализация пробелов и пунктуации
    text = re.sub(r'\s{2,}', ' ', text)
    text = re.sub(r'\s+([,.!?])', r'\1', text)
    text = re.sub(r'([,.!?])(?=\w)', r'\1 ', text)

    # Исправление типичных ошибок и искажений
    replacements = {
        r"\bспухи\b": "слухаю",
        r"\bбіллеска\b": "будь ласка",
        r"\bвитяна\b": "Віктор",
        r"\bвлагодити\b": "відремонтувати",
        r"\bсповний діагноз\b": "повна діагностика",
        r"\bкомплексні діагностику\b": "комплексну діагностику",
        r"\bдіагноз\b": "діагностика",
        r"\bпетрифлітова\b": "п’ятилітрова",
        r"\bза з вулиці\b": "з вулиці",
        r"\bвідлазки\b": "будь ласка",
        r"\bсередація\b": "середа",
        r"\bкошти\b": "коштує",
    }
    for pattern, repl in replacements.items():
        text = re.sub(pattern, repl, text, flags=re.IGNORECASE)

    # Убираем повторы слов и предложений
    text = re.sub(r'\b(\w+)( \1\b)+', r'\1', text, flags=re.IGNORECASE)
    text = re.sub(r'(\b[^.?!]+[.?!])(\s+\1)+', r'\1', text)

    # Делим на предложения и делаем первую букву заглавной
    sentences = re.split(r'(?<=[.?!])\s+', text)
    cleaned = []
    for s in sentences:
        s = s.strip()
        if s:
            s = s[0].upper() + s[1:] if len(s) > 1 else s.upper()
            cleaned.append(s)
    return " ".join(cleaned)


def clean_all_transcripts():
    txt_files = [f for f in os.listdir(TRANSCRIPTS_FOLDER) if f.endswith(".txt")]
    total = len(txt_files)
    print(f"🧹 Знайдено {total} файлів для очищення.\n")

    for i, file in enumerate(txt_files, 1):
        src_path = os.path.join(TRANSCRIPTS_FOLDER, file)
        out_path = os.path.join(CLEANED_FOLDER, file)

        with open(src_path, "r", encoding="utf-8") as f:
            raw_text = f.read()

        cleaned_text = clean_text(raw_text)

        with open(out_path, "w", encoding="utf-8") as f:
            f.write(cleaned_text)

        print(f"[{i}/{total}] ✅ Очищено: {file}")

    print("\n✅ Усі файли очищено!")


if __name__ == "__main__":
    clean_all_transcripts()
