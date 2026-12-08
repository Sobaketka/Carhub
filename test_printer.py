import functions
from services.printer import Printer

cars = functions.get_cars()

printer = Printer()
filename = printer.create_pdf(cars)

print("PDF створено:", filename)