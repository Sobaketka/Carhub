import os
import functions
import core


def get_all_cars():
    os.makedirs("data", exist_ok=True)
    if not os.path.exists(functions.FILEPATH):
        with open(functions.FILEPATH, "w", encoding="utf-8"):
            pass

    return functions.get_cars()


def create_car(brand, model, year, price, mileage):
    brand = brand.strip()
    model = model.strip()

    if not brand or not model:
        raise ValueError("Введіть марку та модель")

    car = {
        "brand": brand,
        "model": model,
        "year": int(year),
        "price": int(price),
        "mileage": int(mileage),
        "sold": False
    }

    cars = get_all_cars()
    core.add_car(cars, car)


def update_car(number, brand, model, year, price, mileage):
    brand = brand.strip()
    model = model.strip()

    if not brand or not model:
        raise ValueError("Введіть марку та модель")

    cars = get_all_cars()

    car = {
        "brand": brand,
        "model": model,
        "year": int(year),
        "price": int(price),
        "mileage": int(mileage),
        "sold": cars[number - 1]["sold"]
    }

    core.edit_car(cars, number, car)


def change_car_status(number):
    cars = get_all_cars()
    core.change_sold(cars, number)


def delete_car(number):
    cars = get_all_cars()
    core.delete_car(cars, number)
