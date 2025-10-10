import os
import json
import openpyxl


def import_json_to_excel(excel_path="Звіт прослуханих розмов.xlsx", analysis_folder="analysis"):
    # Загружаем или создаём Excel
    if os.path.exists(excel_path):
        wb = openpyxl.load_workbook(excel_path)
        ws = wb.active
        print(f"📘 Файл Excel найден: {excel_path}")
    else:
        raise FileNotFoundError(f"❌ Файл {excel_path} не найден. Создайте шаблон перед импортом.")

    # Получаем уже существующие строки (для защиты от дубликатов)
    existing = set()
    for row in ws.iter_rows(min_row=3, values_only=True):  # пропускаем заголовки
        if row and row[0] and row[4]:
            existing.add((str(row[0]).strip(), str(row[4]).strip()))

    # Находим все JSON-файлы в analysis/
    json_files = [f for f in os.listdir(analysis_folder) if f.endswith(".json")]
    print(f"📂 Найдено JSON файлов: {len(json_files)}")

    added = 0
    skipped = 0

    for file in json_files:
        path = os.path.join(analysis_folder, file)
        with open(path, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)["data"]
            except Exception as e:
                print(f"⚠️ Ошибка при чтении {file}: {e}")
                continue

        ident = data["Ідентифікація"]
        script = data["Скрипт"]
        car = data["Інформація про автомобіль"]
        dop = data["ДОП продажі"]
        info = data["Інфо"]
        res = data["Результат"]

        # Проверка на дубликат
        key = (ident["Дата"], ident["Ім’я менеджера"])
        if key in existing:
            print(f"⏩ Пропущено (уже есть): {file}")
            skipped += 1
            continue

        # Комбинированное название авто
        car_full = " ".join(
            filter(
                lambda x: x != "—",
                [car.get("Марка", "—"), car.get("Модель/Кузов", "—")]
            )
        ).strip()

        # Формирование строки
        row = [
            ident["Дата"],                                # Дата
            ident["Тип звернення"],                       # Тип звернення
            ident["Номер телефону"],                      # Номер телефону
            ident["Філія"],                               # Філія
            ident["Ім’я менеджера"],                      # Менеджер
            script["Початок розмови"],                    # Початок розмови, представлення
            car_full,                                     # Кузов (бренд + модель)
            car["Рік"],                                   # Рік
            car["Пробіг"],                                # Пробіг
            dop["Пропозиція про комплексну діагностику"], # Пропозиція про комплексну діагностику
            dop["Дізнався які роботи робилися раніше"],   # Дізнався які роботи робилися раніше
            script["Запис на сервіс, Дата"],              # Запис на сервіс, Дата
            script["Завершення розмови"],                 # Завершення розмови прощання
            info["Яка робота з топ 100 робіт"],           # Яка робота з топ 100
            info["Чи дотримувався всіх інструкцій з топ 100 робіт"],  # Дотримувався
            info["Яких рекомендацій менеджер не дотримувався з топ 100 робіт"], # Рекомендації
            res["Коментар"],                              # Результат - Коментар
            res["Дата"],                                  # Результат - Дата
            res["Тип звернення"],                         # Результат - Тип звернення
            res["Запчастини"],                            # Результат - Запчастини
        ]

        ws.append(row)
        existing.add(key)
        added += 1
        print(f"✅ Добавлено: {file}")

    wb.save(excel_path)
    print(f"\n🎯 Готово! Добавлено {added}, пропущено {skipped}.\n")


if __name__ == "__main__":
    import_json_to_excel()
