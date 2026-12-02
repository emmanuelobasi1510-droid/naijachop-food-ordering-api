from decimal import Decimal
from itertools import count
from math import isfinite
from typing import Annotated, Any, Literal

from fastapi import FastAPI, HTTPException, Request, Response, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    PlainSerializer,
    StrictBool,
    StrictInt,
    field_validator,
)


app = FastAPI(title="NaijaChop Food Ordering API", version="1.0.0")


def check_price_range(price: Decimal) -> Decimal:
    # A positive decimal can still turn into zero or infinity in a JSON response.
    number = float(price)
    if number == 0 or not isfinite(number):
        raise ValueError("Price is outside the supported numeric range.")
    return price


NonBlankText = Annotated[str, Field(min_length=1)]
MealName = Annotated[str, Field(min_length=2)]
Money = Annotated[Decimal, PlainSerializer(float, return_type=float, when_used="json")]
Price = Annotated[Money, Field(gt=0, allow_inf_nan=False), AfterValidator(check_price_range)]
OrderStatus = Literal["pending", "processing", "completed", "cancelled"]


class APIModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class UpdateModel(APIModel):
    @field_validator("*", mode="before", check_fields=False)
    @classmethod
    def reject_explicit_null(cls, value: Any) -> Any:
        if value is None:
            raise ValueError("Omit this field to keep its current value.")
        return value


class MealCreate(APIModel):
    name: MealName
    description: NonBlankText
    price: Price
    category: NonBlankText
    is_available: StrictBool = True


class MealUpdate(UpdateModel):
    name: MealName | None = None
    description: NonBlankText | None = None
    price: Price | None = None
    category: NonBlankText | None = None
    is_available: StrictBool | None = None


class MealResponse(MealCreate):
    id: int


class Customer(APIModel):
    name: NonBlankText
    email: EmailStr
    phone: NonBlankText


class DeliveryAddress(APIModel):
    street: NonBlankText
    city: NonBlankText
    state: NonBlankText


class OrderedMeal(APIModel):
    meal_id: StrictInt
    quantity: StrictInt = Field(gt=0)


OrderItems = Annotated[list[OrderedMeal], Field(min_length=1)]


class OrderCreate(APIModel):
    customer: Customer
    delivery_address: DeliveryAddress
    items: OrderItems
    payment_method: NonBlankText


class OrderUpdate(UpdateModel):
    customer: Customer | None = None
    delivery_address: DeliveryAddress | None = None
    items: OrderItems | None = None
    payment_method: NonBlankText | None = None
    status: OrderStatus | None = None


class OrderResponse(OrderCreate):
    order_id: int
    total_amount: Money
    status: OrderStatus


meals: dict[int, dict] = {}
orders: dict[int, dict] = {}
meal_ids = count(1)
order_ids = count(1)


def require_meal(meal_id: int) -> dict:
    if meal_id not in meals:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"Meal {meal_id} does not exist.")
    return meals[meal_id]


def require_order(order_id: int) -> dict:
    if order_id not in orders:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"Order {order_id} does not exist.")
    return orders[order_id]


def calculate_total(items: list[OrderedMeal]) -> Decimal:
    total = Decimal(0)
    for item in items:
        meal = require_meal(item.meal_id)
        if not meal["is_available"]:
            raise HTTPException(status.HTTP_409_CONFLICT, f"Meal {item.meal_id} is unavailable.")
        total += meal["price"] * item.quantity
    if not isfinite(float(total)):
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "Order total is too large.")
    return total


@app.exception_handler(RequestValidationError)
async def invalid_request(_request: Request, exc: RequestValidationError) -> JSONResponse:
    # Some rejected inputs, such as infinity, cannot be sent back as JSON.
    errors = [
        {"loc": error["loc"], "msg": error["msg"], "type": error["type"]}
        for error in exc.errors()
    ]
    return JSONResponse(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, content={"detail": errors})


@app.get("/", tags=["General"])
async def welcome() -> dict[str, str]:
    return {"message": "Welcome to NaijaChop!"}


@app.get("/health", tags=["General"])
async def health() -> dict[str, str]:
    return {"status": "healthy"}


@app.get("/meals", response_model=list[MealResponse], tags=["Meals"])
async def list_meals(
    category: str | None = None,
    is_available: bool | None = None,
    search: str | None = None,
):
    results = list(meals.values())
    if category is not None:
        category = category.strip().casefold()
        results = [meal for meal in results if meal["category"].casefold() == category]
    if is_available is not None:
        results = [meal for meal in results if meal["is_available"] == is_available]
    if search is not None:
        search = search.strip().casefold()
        results = [meal for meal in results if search in meal["name"].casefold()]
    return results


@app.get("/meals/{meal_id}", response_model=MealResponse, tags=["Meals"])
async def get_meal(meal_id: int):
    return require_meal(meal_id)


@app.post("/meals", response_model=MealResponse, status_code=status.HTTP_201_CREATED, tags=["Meals"])
async def create_meal(meal: MealCreate):
    meal_id = next(meal_ids)
    meals[meal_id] = {"id": meal_id, **meal.model_dump()}
    return meals[meal_id]


@app.put("/meals/{meal_id}", response_model=MealResponse, tags=["Meals"])
async def update_meal(meal_id: int, changes: MealUpdate):
    meal = require_meal(meal_id)
    meal.update(changes.model_dump(exclude_unset=True))
    return meal


@app.delete("/meals/{meal_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Meals"])
async def delete_meal(meal_id: int) -> Response:
    require_meal(meal_id)
    del meals[meal_id]
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.get("/orders", response_model=list[OrderResponse], tags=["Orders"])
async def list_orders(
    status: OrderStatus | None = None,
    customer_email: EmailStr | None = None,
):
    results = list(orders.values())
    if status is not None:
        results = [order for order in results if order["status"] == status]
    if customer_email is not None:
        email = customer_email.casefold()
        results = [order for order in results if order["customer"]["email"].casefold() == email]
    return results


@app.get("/orders/{order_id}", response_model=OrderResponse, tags=["Orders"])
async def get_order(order_id: int):
    return require_order(order_id)


@app.post("/orders", response_model=OrderResponse, status_code=status.HTTP_201_CREATED, tags=["Orders"])
async def create_order(order: OrderCreate):
    total = calculate_total(order.items)
    order_id = next(order_ids)
    orders[order_id] = {
        **order.model_dump(),
        "order_id": order_id,
        "total_amount": total,
        "status": "pending",
    }
    return orders[order_id]


@app.put("/orders/{order_id}", response_model=OrderResponse, tags=["Orders"])
async def update_order(order_id: int, changes: OrderUpdate):
    order = require_order(order_id)
    updates = changes.model_dump(exclude_unset=True)
    # An address or status change keeps the price agreed when the order was placed.
    if changes.items is not None:
        updates["total_amount"] = calculate_total(changes.items)
    order.update(updates)
    return order


@app.delete("/orders/{order_id}", response_model=OrderResponse, tags=["Orders"])
async def cancel_order(order_id: int):
    order = require_order(order_id)
    order["status"] = "cancelled"
    return order
