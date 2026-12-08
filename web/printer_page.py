import streamlit as st
from web import controller
from services.printer import Printer

def render_printer_page():
    st.title("📄 PDF-звіт CarHub")
    st.write("Створення PDF-звіту зі списком автомобілів та їхньою статистикою.")

    cars = controller.get_all_cars()
    st.write(f"Кількість автомобілів: {len(cars)}")
    if st.button("Створити PDF-звіт"):
        try:
            printer = Printer()
            filename = printer.create_pdf(cars)
            with open(filename, "rb") as file:
                pdf_data = file.read()

            st.success("PDF-звіт успішно створено!")
            st.download_button("Завантажити PDF", data=pdf_data, file_name="cars_report.pdf",
                               mime="application/pdf")

        except Exception as error:
            st.error(f"Помилка: {error}")
