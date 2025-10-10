import os
import re
import json
from datetime import datetime, timedelta

CLEANED_FOLDER = "cleaned"
ANALYSIS_FOLDER = "analysis"
os.makedirs(ANALYSIS_FOLDER, exist_ok=True)


def extract_field(patterns, text, default="—"):
    """Ищет первый совпадающий шаблон в тексте"""
    for p in patterns:
        match = re.search(p, text, re.IGNORECASE)
        if match:
            # безопасно вернуть group(1) или весь матч
            val = match.group(1) if match.lastindex and match.group(1) else match.group(0)
            return val.strip()
    return default



def parse_car_info(text):
    text_lower = text.lower()
    # Марка
    brand = extract_field([r"\b(бмв|audi|toyota|mercedes|ford|volkswagen|nissan)\b"], text_lower, "—").title()
    # Модель или кузов
    model = extract_field([r"\b(?:модель|моделі|X\d{1,2})\s*(\w+)?", r"\b(X\d{1,2})\b"], text, "—")
    # Кузов
    body = extract_field([r"\b(\d{1,2}(?:-й|–й)?)\b"], text, "—")
    # Год
    year = extract_field([r"(\d{4})\s*-го\s*року"], text)
    # Пробег
    mileage = extract_field([r"пробіг.*?(\d{1,4})", r"(\d{1,4})\s*км"], text)
    return brand, model, body, year, mileage


def parse_service_date(text, file_date):
    # Ищем день и время в тексте
    day_match = re.search(r"(понеділок|вівторок|середа|четверг|п’ятниця|субота|неділя)", text.lower())
    time_match = re.search(r"(\d{1,2})(?:[:.]00)?", text)  # простая попытка найти часы
    if day_match:
        # Для упрощения — просто возвращаем день недели и час
        service_day = day_match.group(1)
        hour = int(time_match.group(1)) if time_match else 10
        service_date = f"{service_day}, {hour}:00"
        return service_date
    return "—"


def analyze_text(text: str, filename: str):
    text_lower = text.lower()

    # Дата звонка из имени файла
    file_date_match = re.search(r"(\d{4}-\d{2}-\d{2})_(\d{2})-(\d{2})", filename)
    if file_date_match:
        file_date = datetime(
            int(file_date_match.group(1)[:4]),
            int(file_date_match.group(1)[5:7]),
            int(file_date_match.group(1)[8:10]),
            int(file_date_match.group(2)),
            int(file_date_match.group(3))
        )
    else:
        file_date = datetime.now()

    date_from_file = file_date.strftime("%Y-%m-%d %H:%M")

    # Идентификация
    call_type = "Запис на сервіс" if "діагностика" in text_lower or "запис" in text_lower else "Інше"
    manager_name = extract_field([r"менеджер[^\w]+([а-яіїєґa-z'\- ]{2,20})"], text, "невідомо").title()

    # Начало и завершение
    start = "Да" if len(text.strip()) > 0 else "Ні"
    end = "Да" if re.search(r"(дякую|до побачення|гарного дня|спасибо|до свидания)", text_lower) else "Ні"

    # Автомобиль
    brand, model, body, year, mileage = parse_car_info(text)

    # Запись на сервис
    service_date = parse_service_date(text, file_date)

    # Доп. продажи
    offered_diagnostic = "Так" if "комплексна діагностика" in text_lower else "Ні"
    asked_past_work = "Так" if re.search(r"(робилося|раніше|останн(ій|я))", text_lower) else "Ні"

    # Дальнейшая коммуникация
    further_contact = "Так" if re.search(r"(телеграм|зателефонувати|зв'язок|вийду на зв'язок|скіну)", text_lower) else "Ні"

    # Результат
    result_type = "запис підтверджено" if "запис" in text_lower or "домов" in text_lower else "невідомо"

    return {
        "Ідентифікація": {
            "Дата": date_from_file,
            "Тип звернення": call_type,
            "Номер телефону": "—",
            "Філія": "—",
            "Ім’я менеджера": manager_name,
        },
        "Скрипт": {
            "Початок розмови": start,
            "Запис на сервіс, Дата": service_date,
            "Завершення розмови": end,
        },
        "Інформація про автомобіль": {
            "Марка": brand,
            "Модель": model,
            "Кузов": body,
            "Рік": year,
            "Пробіг": mileage,
        },
        "ДОП продажі": {
            "Пропозиція про комплексну діагностику": offered_diagnostic,
            "Дізнався які роботи робилися раніше": asked_past_work
        },
        "Інфо": {
            "Яка робота з топ 100 робіт": "—",
            "Чи дотримувався всіх інструкцій з топ 100 робіт": "—",
            "Яких рекомендацій менеджер не дотримувався з топ 100 робіт": "—"
        },
        "Результат": {
            "Дата": date_from_file,
            "Тип звернення": call_type,
            "Запчастини": "—",
            "Коментар": result_type,
            "Дальнейша комунікація": further_contact
        },
    }


def analyze_all_texts():
    txt_files = [f for f in os.listdir(CLEANED_FOLDER) if f.endswith(".txt")]
    print(f"🔍 Знайдено {len(txt_files)} очищених файлів.\n")

    for i, file in enumerate(txt_files, 1):
        with open(os.path.join(CLEANED_FOLDER, file), "r", encoding="utf-8") as f:
            text = f.read()

        analyzed = analyze_text(text, file)
        result = {
            "meta": {
                "file": file,
                "analyzed_at": datetime.now().isoformat(timespec="seconds"),
            },
            "data": analyzed,
        }

        out_path = os.path.join(ANALYSIS_FOLDER, file.replace(".txt", ".json"))
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=4)

        print(f"[{i}/{len(txt_files)}] ✅ Проаналізовано: {file}")

    print("\n✅ Усі файли оброблено!")


if __name__ == "__main__":
    analyze_all_texts()
