# Конвертер единиц измерения
# Практическая работа 3: добавлены аргументы командной строки (argparse),
# обработка исключений через try-except и ведение журнала ошибок errors.log

import argparse
from datetime import datetime

# Таблица доступных преобразований: код -> (название для вывода, функция перевода)
CONVERSIONS = {
    "celsius-fahrenheit": ("Celsius -> Fahrenheit", lambda v: v * 9 / 5 + 32),
    "km-miles": ("Kilometers -> Miles", lambda v: v * 0.621371),
    "kg-pounds": ("Kilograms -> Pounds", lambda v: v * 2.20462),
    "m-feet": ("Meters -> Feet", lambda v: v * 3.28084),
    "liters-gallons": ("Liters -> Gallons", lambda v: v * 0.264172),
    "mb-gb": ("Megabytes -> Gigabytes", lambda v: v / 1024),
}


def log_error(exc, message):
    """Записывает ошибку в КОНЕЦ файла errors.log (режим append), не удаляя прежние записи."""
    with open("errors.log", "a", encoding="utf-8") as f:
        f.write(
            f"[{datetime.now():%Y-%m-%d %H:%M:%S}] {type(exc).__name__}:\n"
            f"{exc}\n"
            f"Message: {message}\n\n"
        )


def fail(exc, message):
    """Единая точка обработки ошибки: записываем в журнал и показываем пользователю понятное сообщение."""
    log_error(exc, message)
    print(f"Ошибка: {exc}")
    print("Подробности записаны в файл errors.log")


def convert(number, code):
    """Выполняет преобразование по его коду из таблицы CONVERSIONS."""
    _, func = CONVERSIONS[code]
    return func(number)


def run_cli(args):
    """Режим командной строки: python main.py 100 --conversion celsius-fahrenheit"""
    conversion = args.conversion

    # отсутствие обязательных данных
    if conversion is None:
        fail(ValueError("Не указан тип преобразования (--conversion)"),
             "Error while reading command line arguments.")
        return
    # некорректное значение аргумента --conversion
    if conversion not in CONVERSIONS:
        fail(ValueError(f"Неизвестный тип преобразования: '{conversion}'"),
             "Error while checking conversion type.")
        return
    # некорректная точность вывода
    if args.precision < 0:
        fail(ValueError("Количество знаков после запятой не может быть отрицательным"),
             "Error while checking precision value.")
        return

    # некорректное значение: пробуем превратить строку в число
    try:
        number = float(args.value)
    except ValueError:
        fail(ValueError("Некорректное значение аргумента"),
             "Error while converting input to float.")
        return

    # само преобразование (например, защита от деления на ноль)
    try:
        result = convert(number, conversion)
    except ZeroDivisionError:
        fail(ZeroDivisionError("Деление на ноль"),
             "Error while performing division.")
        return

    name, _ = CONVERSIONS[conversion]
    print(f"Input value: {number}")
    print(f"Conversion: {name}")
    print(f"Result: {round(result, args.precision)}")


def run_interactive():
    """Интерактивный режим — как в практических работах №1 и №2."""
    while True:
        print("=== Конвертер единиц ===")
        print("Выберите конвертер:")
        print("1. Градус Цельсия -> Градус Фаренгейта")
        print("2. Километры -> Мили")
        print("3. Килограммы -> Фунты")
        print("4. Метры -> Футы")
        print("5. Литры -> Галлоны")
        print("6. Мегабайты -> Гигабайты")

        try:
            choice = int(input("Ваш выбор: "))          # читаем выбор пользователя
        except ValueError:
            fail(ValueError("Введено не число"),
                 "Error while converting input to int.")
            continue

        if choice == 1:
            code, prompt, out = "celsius-fahrenheit", "Введите температуру в C: ", "{value} C = {result} F"
        elif choice == 2:
            code, prompt, out = "km-miles", "Введите расстояние в км: ", "{value} км = {result} миль"
        elif choice == 3:
            code, prompt, out = "kg-pounds", "Введите вес в кг: ", "{value} кг = {result} фунтов"
        elif choice == 4:
            code, prompt, out = "m-feet", "Введите длину в метрах: ", "{value} м = {result} футов"
        elif choice == 5:
            code, prompt, out = "liters-gallons", "Введите объём в литрах: ", "{value} л = {result} галлонов"
        elif choice == 6:
            code, prompt, out = "mb-gb", "Введите объём в Мбайт: ", "{value} Мбайт = {result} Гбайт"
        else:
            print("Неизвестный номер преобразования!")   # неизвестный пункт меню
            continue

        try:
            number = float(input(prompt))               # читаем исходное значение
            result = convert(number, code)              # выполняем преобразование
        except ValueError:
            fail(ValueError("Введено не число"),
                 "Error while converting input to float.")
            continue
        except ZeroDivisionError:
            fail(ZeroDivisionError("Деление на ноль"),
                 "Error while performing division.")
            continue

        print(out.format(value=number, result=round(result, 2)))

        # вопрос о продолжении: повторяем, пока не получим корректный ответ
        while True:
            answer = input("Выполнить ещё одно преобразование? (да/нет): ").strip().lower()
            if answer in ("да", "нет"):
                break
            print("Некорректный ответ! Введите 'да' или 'нет'.")

        if answer == "нет":
            print("Работа программы завершена.")
            break


def main():
    parser = argparse.ArgumentParser(
        prog="main.py",
        description="Конвертер единиц измерения: интерактивный режим и режим командной строки",
    )
    # позиционный аргумент — преобразуемое значение
    parser.add_argument("value", nargs="?", default=None,
                        help="преобразуемое значение (число)")
    # именованные аргументы
    parser.add_argument("--conversion",
                        help="тип преобразования, например celsius-fahrenheit "
                             "(полный список: python main.py --list)")
    parser.add_argument("--precision", type=int, default=2,
                        help="количество знаков после запятой в результате (по умолчанию 2)")
    parser.add_argument("--list", action="store_true",
                        help="вывести список доступных преобразований и выйти")

    args = parser.parse_args()

    # если ни значение, ни --list не переданы — запускаем интерактивный режим
    if args.value is None and not args.list:
        run_interactive()
        return

    if args.list:
        print("Доступные преобразования:")
        for code, (name, _) in CONVERSIONS.items():
            print(f"  {code:<20} {name}")
        return

    run_cli(args)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:            # последняя линия защиты на случай незапланированной ошибки
        fail(exc, "Unexpected error while running the program.")
