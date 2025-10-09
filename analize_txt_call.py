import os
import json
from text_cleaner import load_and_clean_text
from transformers import pipeline
import torch  # для перевірки наявності GPU

# Папки
INPUT_FOLDER = "transcripts"
OUTPUT_FOLDER = "analysis_results"
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# Промпт для аналізу
PROMPT = (
    "Проаналізуй цей текст та виділи ключові дані за наступними пунктами:\n"
    "Дата дзвінка. Тип звернення. Менеджер. Початок розмови/привітання, "
    "Чи дізнався менеджер кузов автомобіля, рік автомобіля, пробіг, "
    "Пропозиція про комплексну діагностику, Дізнався які роботи робилися раніше, "
    "Запис на сервіс Дата зустрічі, Завершення розмови прощання, "
    "Яка робота з топ 100, Результат, Запчастини, Коментар.\n"
    "Текст: "
)

def analyze_text_file(file_path, chunk_size=500):
    """
    Аналізує текстовий файл за допомогою ІІ, створює JSON з результатом.
    """
    # Завантажуємо та очищуємо текст
    raw_text = load_and_clean_text(file_path)
    if not raw_text.strip():
        print(f"Файл {file_path} порожній після очищення.")
        return

    # Розбиваємо на чанки
    chunks = [raw_text[i:i+chunk_size] for i in range(0, len(raw_text), chunk_size)]

    # Визначаємо пристрій: GPU, якщо є, інакше CPU
    device = 0 if torch.cuda.is_available() else -1
    print(f"Використовується пристрій: {'GPU' if device==0 else 'CPU'}")

    # Ініціалізація моделі (text2text-generation)
    analyzer = pipeline("text2text-generation", model="google/flan-t5-large", device=device)

    analysis_result = []
    for idx, chunk in enumerate(chunks, 1):
        print(f"Обробляємо чанк {idx}/{len(chunks)} ...")
        try:
            # Генерація тексту з обмеженням max_new_tokens
            response = analyzer(PROMPT + chunk, max_new_tokens=400, do_sample=False)[0]['generated_text']
            analysis_result.append(response)
        except Exception as e:
            print(f"Помилка при аналізі чанка {idx}: {e}")

    # Зберігаємо результат
    base_name = os.path.splitext(os.path.basename(file_path))[0]
    output_path = os.path.join(OUTPUT_FOLDER, base_name + "_analysis.json")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump({file_path: analysis_result}, f, ensure_ascii=False, indent=4)

    print(f"Аналіз файлу {file_path} завершено. Результат збережено у {output_path}")
    return output_path


if __name__ == "__main__":
    txt_files = [os.path.join(INPUT_FOLDER, f) for f in os.listdir(INPUT_FOLDER) if f.endswith(".txt")]
    for txt_file in txt_files:
        analyze_text_file(txt_file)
