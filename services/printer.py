import os
from datetime import datetime
from io import BytesIO
import pandas as pd
import qrcode
from fpdf import FPDF

class Printer:
    FONT_DIR = os.path.join(os.path.dirname(__file__), "fonts")
    COLUMNS = ["№", "Марка", "Модель", "Рік", "Ціна ($)", "Пробіг (км)", "Статус"]
    WIDTHS = [15, 35, 40, 25, 35, 35, 55]

    def __init__(self, output_dir="reports"):
        self.output_dir = output_dir

    def _build_dataframe(self, cars):
        rows = [[i, car["brand"], car["model"], car["year"], car["price"], car["mileage"],
                 "Продано" if car["sold"] else "В наявності", ]
                for i, car in enumerate(cars, start=1)]

        return pd.DataFrame(rows, columns=self.COLUMNS)

    def _create_pdf(self):
        regular = os.path.join(self.FONT_DIR, "DejaVuSans.ttf")
        bold = os.path.join(self.FONT_DIR, "DejaVuSans-Bold.ttf")

        if not os.path.exists(regular) or not os.path.exists(bold):
            raise FileNotFoundError(f"Не знайдено шрифти DejaVuSans у {self.FONT_DIR}")

        pdf = FPDF(orientation="L", format="A4")
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_font("DejaVu", "", regular)
        pdf.add_font("DejaVu", "B", bold)
        return pdf

    def _draw_table_header(self, pdf):
        pdf.set_font("DejaVu", "B", 10)
        for width, title in zip(self.WIDTHS, self.COLUMNS):
            pdf.cell(width, 10, title, border=1, align="C")
        pdf.ln()
        pdf.set_font("DejaVu", "", 9)

    def _draw_table(self, pdf, df):
        self._draw_table_header(pdf)
        for row in df.itertuples(index=False, name=None):
            if pdf.will_page_break(10):
                pdf.add_page()
                self._draw_table_header(pdf)
            for width, value in zip(self.WIDTHS, row):
                pdf.cell(width, 10, str(value), border=1, align="C")
            pdf.ln()

    def _draw_title(self, pdf):
        pdf.add_page()
        pdf.set_font("DejaVu", "B", 20)
        pdf.cell(0, 15, "CarHub — Звіт про автомобілі", align="C")
        pdf.ln(20)

        pdf.set_font("DejaVu", "", 10)
        pdf.cell(0, 8, "Дата створення: " + datetime.now().strftime("%d.%m.%Y %H:%M"), align="R")
        pdf.ln(15)

    def _make_qr(self, total, available, sold):
        text = ("CarHub report\n" f"Total cars: {total}\n" f"Available: {available}\n" f"Sold: {sold}")
        buffer = BytesIO()
        qrcode.make(text).save(buffer, format="PNG")
        buffer.seek(0)
        return buffer

    def _draw_stats_page(self, pdf, df):
        total = len(df)
        sold = int((df["Статус"] == "Продано").sum())
        available = total - sold
        pdf.add_page()
        pdf.set_font("DejaVu", "B", 18)
        pdf.cell(0, 15, "Статистика автомобілів", align="C")
        pdf.ln(25)

        pdf.set_font("DejaVu", "", 13)
        for line in (f"Усього автомобілів: {total}", f"В наявності: {available}", f"Продано: {sold}", ):
            pdf.cell(0, 12, line)
            pdf.ln(12)

        pdf.ln(8)
        pdf.cell(0, 10, "QR-код зі статистикою:")
        pdf.ln(12)
        pdf.image(self._make_qr(total, available, sold), x=15, y=pdf.get_y(), w=45, h=45)

    def create_pdf(self, cars):
        os.makedirs(self.output_dir, exist_ok=True)
        df = self._build_dataframe(cars)
        pdf = self._create_pdf()
        self._draw_title(pdf)
        self._draw_table(pdf, df)
        self._draw_stats_page(pdf, df)

        filename = os.path.join(self.output_dir, "cars_report.pdf")
        pdf.output(filename)
        return filename