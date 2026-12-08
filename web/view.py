import os
import streamlit as st
from web import controller
from web.printer_page import render_printer_page

def get_car_image(car, number):
    text = (car["brand"] + " " + car["model"]).lower().replace(" ", "")
    filename = None
    if "audi" in text and "a6" in text:
        filename = "audi_a6.jpg"
    elif "audi" in text and "r6" in text:
        filename = "audi_r6.jpg"
    elif "audi" in text and "rs7" in text:
        filename = "audi_rs7.jpg"
    elif "camaro" in text:
        filename = "camaro.jpg"
    elif "dodge" in text:
        filename = "dodge.jpg"
    elif "lexus" in text:
        filename = "lexus.jpg"
    elif "m5" in text:
        if number % 2 == 0:
            filename = "m5_2.jpg"
        else:
            filename = "m5_1.jpg"
    elif "mustang" in text:
        filename = "mustang.jpg"
    elif "supra" in text:
        filename = "supra.jpg"

    if filename is None:
        return None

    project_folder = os.path.dirname(os.path.dirname(__file__))
    image_path = os.path.join(project_folder, "images", filename)
    if os.path.exists(image_path):
        return image_path

    return None


def render_app():
    st.set_page_config(
        page_title="CarHub",
        page_icon="🚗",
        layout="wide"
    )

    page = st.sidebar.radio(
        "Сторінка",
        ["Автомобілі", "PDF-звіт"]
    )

    if page == "PDF-звіт":
        render_printer_page()
        return

    st.title("🚗 CarHub")
    st.write("Вебзастосунок для керування автомобілями")

    cars = controller.get_all_cars()

    st.subheader("Додати автомобіль")

    with st.form("add_car"):
        brand = st.text_input("Марка")
        model = st.text_input("Модель")
        year = st.number_input("Рік", min_value=1886, max_value=2100, value=2020)
        price = st.number_input("Ціна ($)", min_value=1, value=10000)
        mileage = st.number_input("Пробіг (км)", min_value=0, value=0)

        add_button = st.form_submit_button("Додати автомобіль")

    if add_button:
        try:
            controller.create_car(
                brand, model, year, price, mileage
            )
            st.success("Автомобіль додано!")
            st.rerun()
        except ValueError as error:
            st.error(str(error))

    st.divider()

    st.subheader("Список автомобілів")

    search = st.text_input("Пошук за маркою або моделлю")

    status = st.selectbox(
        "Фільтр",
        ["Усі автомобілі", "В наявності", "Продані"]
    )

    for number, car in enumerate(cars, start=1):

        if search.lower() not in car["brand"].lower() and \
                search.lower() not in car["model"].lower():
            continue

        if status == "В наявності" and car["sold"]:
            continue

        if status == "Продані" and not car["sold"]:
            continue


        with st.container(border=True):
            photo_col, info_col = st.columns([1, 2])
            image_path = get_car_image(car, number)

            with photo_col:
                if image_path:
                    st.image(image_path, width=350)
                else:
                    st.write("Фото відсутнє")
            with info_col:
                st.write(
                    f"**{number}. {car['brand']} {car['model']}**" )

                st.write(f"Рік: {car['year']}")
                st.write(f"Ціна: {car['price']} $")
                st.write(f"Пробіг: {car['mileage']} км")

                if car["sold"]:
                    st.write("Статус: Продано")
                else:
                    st.write("Статус: В наявності")

            col1, col2 = st.columns(2)
            with col1:
                if st.button("Змінити статус", key=f"status_{number}"):
                    controller.change_car_status(number)
                    st.rerun()

            with col2:
                if st.button("Видалити", key=f"delete_{number}"):
                    controller.delete_car(number)
                    st.rerun()

            with st.expander("Редагувати автомобіль"):
                with st.form(f"edit_{number}"):
                    new_brand = st.text_input(
                        "Марка", value=car["brand"]
                    )
                    new_model = st.text_input(
                        "Модель", value=car["model"]
                    )
                    new_year = st.number_input(
                        "Рік", min_value=1886, max_value=2100,
                        value=int(car["year"]), key=f"year_{number}"
                    )
                    new_price = st.number_input(
                        "Ціна ($)", min_value=1,
                        value=int(car["price"]), key=f"price_{number}"
                    )
                    new_mileage = st.number_input(
                        "Пробіг (км)", min_value=0,
                        value=int(car["mileage"]), key=f"mileage_{number}"
                    )
                    save_button = st.form_submit_button("Зберегти")

                if save_button:
                    try:
                        controller.update_car(
                            number,
                            new_brand,
                            new_model,
                            new_year,
                            new_price,
                            new_mileage
                        )
                        st.success("Автомобіль змінено!")
                        st.rerun()
                    except (ValueError, IndexError) as error:
                        st.error(str(error))

    st.divider()

    st.write(f"Усього автомобілів: {len(cars)}")
