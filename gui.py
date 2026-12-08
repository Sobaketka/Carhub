import os
import time
import FreeSimpleGUI as sg
import functions
import core
from services.printer import Printer

sg.theme("SystemDefault")

FONT = ("Arial", 13)
WIDTH = 40

shown = []

def show_message(text, title="CarHub"):
    layout = [ [sg.Text(text, font=FONT, size=(WIDTH, None))], [sg.Push(), sg.Button("OK", size=(10, 1),
        font=FONT, bind_return_key=True), sg.Push()]
    ]
    window = sg.Window(title, layout, modal=True, keep_on_top=True, margins=(20, 15))
    window.read(close=True)


def show_error(text):
    show_message(text, "Помилка")


def ask_yes(text):
    layout = [
        [sg.Text(text, font=FONT, size=(WIDTH, None))],
        [sg.Push(),
         sg.Button("Так", key="yes", size=(10, 1), font=FONT),
         sg.Button("Ні", key="no", size=(10, 1), font=FONT),
         sg.Push()]
    ]
    window = sg.Window("Підтвердження", layout, modal=True, keep_on_top=True, margins=(20, 15))
    event, _ = window.read(close=True)
    return event == "yes"


def ask_text(text, title):
    layout = [
        [sg.Text(text, font=FONT, size=(WIDTH, None))],
        [sg.Input(key="value", size=(WIDTH, 1), font=FONT)],
        [sg.Push(),
         sg.Button("OK", key="ok", size=(10, 1), font=FONT, bind_return_key=True),
         sg.Button("Скасувати", key="cancel", size=(10, 1), font=FONT),
         sg.Push()]
    ]
    window = sg.Window(title, layout, modal=True, keep_on_top=True, margins=(20, 15), finalize=True)
    window["value"].set_focus()
    event, values = window.read(close=True)
    if event == "ok":
        return values["value"]
    return None


def open_compress_modal():
    modal_layout = [[sg.Text("Назва архіву:", font=FONT)],[sg.Input(default_text="cars", key="archive_name")],
        [sg.Button("Створити", key="create"),sg.Button("Скасувати", key="cancel")],]
    modal_window = sg.Window("Архівування", modal_layout, modal=True, keep_on_top=True)

    try:
        while True:
            event, values = modal_window.read()

            if event in (sg.WIN_CLOSED, "cancel"):
                return None

            if event == "create":
                name = values["archive_name"].strip()

                if not name:
                    sg.popup_error("Введіть назву архіву")
                    continue

                return name
    finally:
        modal_window.close()


def update_table(window, cars, indexes=None):
    if indexes is None:
        indexes = range(len(cars))

    shown.clear()
    rows = []

    for i in indexes:
        car = cars[i]
        if car["sold"]:
            status = "ПРОДАНО"
        else:
            status = "В наявності"

        rows.append([i + 1, car["brand"], car["model"], car["year"],
                     car["price"], car["mileage"], status])
        shown.append(i)

    window["cars"].update(values=rows)


def selected_index(values):
    rows = values["cars"]
    if not rows:
        return None
    return shown[rows[0]]


def main():
    os.makedirs("data", exist_ok=True)
    if not os.path.exists(functions.FILEPATH):
        with open(functions.FILEPATH, "w", encoding="utf-8"):
            pass

    cars = functions.get_cars()

    layout = [
        [sg.Text(time.strftime("%d.%m.%Y %H:%M:%S"), key="clock")],
        [sg.Text("CarHub - Автосалон", font=("Arial", 20, "bold"))],

        [sg.Text("Марка", size=(12, 1)),
         sg.Input(key="brand", size=(25, 1))],

        [sg.Text("Модель", size=(12, 1)),
         sg.Input(key="model", size=(25, 1))],

        [sg.Text("Рік", size=(12, 1)),
         sg.Input(key="year", size=(25, 1))],

        [sg.Text("Ціна ($)", size=(12, 1)),
         sg.Input(key="price", size=(25, 1))],

        [sg.Text("Пробіг (км)", size=(12, 1)),
         sg.Input(key="mileage", size=(25, 1))],

        [sg.Button("Додати", key="add"),
         sg.Button("Редагувати", key="edit"),
         sg.Button("Видалити", key="delete")],

        [sg.Text("Пошук за маркою:"),
         sg.Input(key="search", size=(20, 1)),
         sg.Button("Знайти", key="search_button"),
         sg.Button("Показати всі", key="show")],

        [sg.Text("Фільтр:"),
         sg.Button("В наявності", key="available"),
         sg.Button("Продані", key="sold"),
         sg.Button("Усі", key="all")],

        [sg.Table(
            values=[],
            headings=["№", "Марка", "Модель", "Рік", "Ціна ($)", "Пробіг (км)", "Статус"],
            key="cars",
            col_widths=[5, 14, 16, 8, 11, 13, 14],
            auto_size_columns=False,
            justification="left",
            num_rows=12,
            row_height=35,
            font=("Arial", 11),
            alternating_row_color="#dde6f5",
            select_mode=sg.TABLE_SELECT_MODE_BROWSE,
            enable_events=True
        )],
    [sg.Text(
        "CARHUB",
        font=("Arial", 22, "bold"),
        text_color="white",
        background_color="#263238",
        justification="center",
        expand_x=True,
        pad=(5, 10)
    )],

    [sg.Text(
        "Система обліку автомобілів",
        font=("Arial", 10),
        text_color="#607D8B",
        justification="center",
        expand_x=True
    )],

        [sg.Button("Інформація", key="info"),
         sg.Button("Змінити статус", key="change_sold"),
         sg.Button("Знижка", key="discount")],

        [sg.Button("Сортувати за ціною", key="sort"),
         sg.Button("Статистика", key="stats"),
         sg.Button("Марки", key="brands")],

        [sg.Button("Діапазон цін", key="range"),
         sg.Button("Очистити список", key="clear"),
         sg.Button("Вихід", key="exit")],

        [sg.Button("Архівувати", key="compress")],
        [sg.Button("Створити PDF-звіт", key="print_pdf")]

    ]

    window = sg.Window(
        "CarHub",
        layout,
        font=("Arial", 11)
    )
    window.finalize()

    update_table(window, cars)

    while True:
        event, values = window.read(timeout=200)
        window["clock"].update(value=time.strftime("%d.%m.%Y %H:%M:%S"))
        if event in (sg.WIN_CLOSED, "exit"):
            functions.write_cars(cars)
            break

        if event == "print_pdf":
            try:
                printer = Printer()
                filename = printer.create_pdf(cars)
                sg.popup("PDF-звіт створено!", filename)
            except Exception as error:
                sg.popup_error("Помилка:", str(error))

        if event == "add":
            try:
                if not values["brand"].strip() or not values["model"].strip():
                    show_error("Введіть марку та модель")
                    continue
                if not values["year"].isdigit() or not values["price"].isdigit() or not values["mileage"].isdigit():
                    show_error("Рік, ціна та пробіг повинні бути числами")
                    continue

                car = {
                    "brand": values["brand"].strip(),
                    "model": values["model"].strip(),
                    "year": int(values["year"]),
                    "price": int(values["price"]),
                    "mileage": int(values["mileage"]),
                    "sold": False
                }

                core.add_car(cars, car)
                update_table(window, cars)
                show_message("Машину додано")

            except Exception as e:
                show_error(str(e))

        elif event == "cars":
            index = selected_index(values)
            if index is not None:
                car = cars[index]

                window["brand"].update(car["brand"])
                window["model"].update(car["model"])
                window["year"].update(str(car["year"]))
                window["price"].update(str(car["price"]))
                window["mileage"].update(str(car["mileage"]))

        elif event == "edit":
            index = selected_index(values)
            if index is None:
                show_error("Оберіть машину")
                continue

            try:
                if not values["brand"].strip() or not values["model"].strip():
                    show_error("Введіть марку та модель")
                    continue
                if not values["year"].isdigit() or not values["price"].isdigit() or not values["mileage"].isdigit():
                    show_error("Неправильні числові дані")
                    continue

                car = {
                    "brand": values["brand"].strip(),
                    "model": values["model"].strip(),
                    "year": int(values["year"]),
                    "price": int(values["price"]),
                    "mileage": int(values["mileage"]),
                    "sold": cars[index]["sold"]
                }

                core.edit_car(cars, index + 1, car)
                update_table(window, cars)
                show_message("Машину змінено")

            except Exception as e:
                show_error(str(e))

        elif event == "delete":
            index = selected_index(values)
            if index is None:
                show_error("Оберіть машину")
                continue

            if ask_yes("Видалити цю машину?"):
                core.delete_car(cars, index + 1)
                update_table(window, cars)

        elif event == "show":
            update_table(window, cars)

        elif event == "search_button":
            brand = values["search"].strip().lower()
            if not brand:
                show_error("Введіть марку")
                continue

            found = []
            for i in range(len(cars)):
                if cars[i]["brand"].lower() == brand:
                    found.append(i)

            update_table(window, cars, found)

            if not found:
                show_message("Машину не знайдено", "Пошук")

        elif event == "available" or event == "sold" or event == "all":
            filtered = []

            for i in range(len(cars)):
                if event == "available" and not cars[i]["sold"]:
                    filtered.append(i)
                elif event == "sold" and cars[i]["sold"]:
                    filtered.append(i)
                elif event == "all":
                    filtered.append(i)

            update_table(window, cars, filtered)

        elif event == "change_sold":
            index = selected_index(values)
            if index is None:
                show_error("Оберіть машину")
                continue

            core.change_sold(cars, index + 1)
            update_table(window, cars)

        elif event == "info":
            index = selected_index(values)
            if index is None:
                show_error("Оберіть машину")
                continue

            car = cars[index]

            if car["sold"]:
                status = "Продано"
            else:
                status = "В наявності"

            text = "Марка: " + car["brand"] + "\n"
            text += "Модель: " + car["model"] + "\n"
            text += "Рік: " + str(car["year"]) + "\n"
            text += "Ціна: " + str(car["price"]) + "$\n"
            text += "Пробіг: " + str(car["mileage"]) + " км\n"
            text += "Статус: " + status

            show_message(text, "Інформація")

        elif event == "sort":
            for i in range(len(cars)):
                for j in range(len(cars) - 1 - i):
                    if cars[j]["price"] > cars[j + 1]["price"]:
                        cars[j], cars[j + 1] = cars[j + 1], cars[j]

            functions.write_cars(cars)
            update_table(window, cars)

        elif event == "discount":
            index = selected_index(values)
            if index is None:
                show_error("Оберіть машину")
                continue

            percent = ask_text("Введіть відсоток знижки", "Знижка")

            if percent and percent.isdigit():
                percent = int(percent)

                if percent < 1 or percent > 99:
                    show_error("Знижка має бути від 1 до 99")
                elif cars[index]["sold"]:
                    show_error("Машина вже продана")
                else:
                    old_price = cars[index]["price"]
                    cars[index]["price"] = old_price * (100 - percent) // 100

                    functions.write_cars(cars)
                    update_table(window, cars)
                    show_message("Нова ціна: " + str(cars[index]["price"]) + "$", "Знижка")
            else:
                show_error("Неправильне значення")

        elif event == "range":
            text = ask_text("Введіть мінімальну та максимальну ціну через пробіл", "Діапазон")
            if text:
                data = text.split()
                if len(data) == 2 and data[0].isdigit() and data[1].isdigit():
                    low = int(data[0])
                    high = int(data[1])
                    filtered = []

                    for i in range(len(cars)):
                        if low <= cars[i]["price"] <= high:
                            filtered.append(i)

                    update_table(window, cars, filtered)
                else:
                    show_error("Неправильний діапазон")

        elif event == "brands":
            counts = {}

            for car in cars:
                brand = car["brand"]
                if brand in counts:
                    counts[brand] += 1
                else:
                    counts[brand] = 1

            result = ""

            for brand in counts:
                result += brand + " - " + str(counts[brand]) + "\n"

            show_message(result if result else "Список машин порожній", "Марки")

        elif event == "stats":
            if len(cars) == 0:
                show_message("Список машин порожній", "Статистика")
            else:
                sold_count = 0
                total_price = 0
                sold_sum = 0

                for car in cars:
                    total_price += car["price"]
                    if car["sold"]:
                        sold_count += 1
                        sold_sum += car["price"]

                text = "Всього машин: " + str(len(cars)) + "\n"
                text += "Продано: " + str(sold_count) + "\n"
                text += "В наявності: " + str(len(cars) - sold_count) + "\n"
                text += "Середня ціна: " + str(total_price // len(cars)) + "$\n"
                text += "Сума продажів: " + str(sold_sum) + "$"

                show_message(text, "Статистика")

        elif event == "compress":
            archive_name = open_compress_modal()
            if archive_name is not None:
                try:
                    archive_path = core.make_archive(archive_name)
                except (ValueError, OSError) as error:
                    show_error(str(error))
                else:
                    show_message("Архів створено:\n" + str(archive_path),"Архівування")

        elif event == "clear":
            if ask_yes("Видалити всі машини?"):
                cars.clear()
                functions.write_cars(cars)
                update_table(window, cars)


    window.close()


if __name__ == "__main__":
    main()