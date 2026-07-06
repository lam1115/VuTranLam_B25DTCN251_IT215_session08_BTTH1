from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field, field_validator
from typing import Literal
from datetime import date

app = FastAPI()

carriers = [
    {
        "id": 1,
        "code": "GHN",
        "name": "Giao Hang Nhanh",
        "max_weight_capacity": 5000,
        "status": "ACTIVE",
    },
    {
        "id": 2,
        "code": "GHTK",
        "name": "Giao Hang Tiet Kiem",
        "max_weight_capacity": 3000,
        "status": "ACTIVE",
    },
    {
        "id": 3,
        "code": "VTP",
        "name": "Viettel Post",
        "max_weight_capacity": 10000,
        "status": "SUSPENDED",
    },
]

shipments = [
    {
        "id": 1,
        "carrier_id": 1,
        "order_reference": "ORD-2026-001",
        "total_weight": 4200,
        "dispatch_date": "2026-07-01",
        "shift": "MORNING",
    }
]


class CreateCarrier(BaseModel):
    code: str
    name: str = Field(..., min_length=3)
    max_weight_capacity: int = Field(gt=0)
    status: Literal["ACTIVE", "INACTIVE", "SUSPENDED"]

    @field_validator("code", mode="before")
    @classmethod
    def uppercase_code(cls, value):
        return value.upper()

    @field_validator("name", mode="before")
    @classmethod
    def title_name(cls, value):
        return value.title()


class CreateShipment(BaseModel):
    carrier_id: int
    order_reference: str
    total_weight: int = Field(gt=0)
    dispatch_date: date
    shift: Literal["MORNING", "AFTERNOON", "NIGHT"]


@app.get("/carriers", status_code=status.HTTP_200_OK)
def get_carriers():
    return {"message": "Danh sách đổi tác vận chuyển", "data": carriers}


@app.get("/carriers/{carrier_id}", status_code=status.HTTP_200_OK)
def get_carrier(carrier_id: int):
    for item in carriers:
        if item["id"] == carrier_id:
            return {"message": "Đối tác vận chuyển", "data": item}

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, detail="Carrier not found"
    )


@app.post("/carriers", status_code=status.HTTP_201_CREATED)
def carrier_create(carrier: CreateCarrier):
    for item in carriers:
        if item["code"].lower() == carrier.code.lower():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Carrier id already exists",
            )

    new_carrier = {
        "id": len(carriers) + 1,
        "code": carrier.code.upper(),
        "name": carrier.name.title(),
        "max_weight_capacity": carrier.max_weight_capacity,
        "status": carrier.status,
    }

    carriers.append(new_carrier)
    return {"message": "Thêm đối tác thành công", "data": new_carrier}


@app.put("/carriers/{carrier_id}")
def update_carrier(carrier_id: int, carrier: CreateCarrier):
    update_carrier = carrier.model_dump()
    for item in carriers:
        if item["id"] == carrier_id:
            item.update(update_carrier)

            return {"message": "Cập nhật đối tác thành công", "data": update_carrier}

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, detail="Carrier not found"
    )


@app.delete("/carriers/{carrier_id}", status_code=status.HTTP_200_OK)
def delete_carrier(carrier_id: int):
    for item in carriers:
        if item["id"] == carrier_id:
            carriers.remove(item)
            return {"message": "Xóa đối tác thành công"}

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, detail="Carrier not found"
    )


@app.get("/shipments", status_code=status.HTTP_200_OK)
def get_shipments():
    return {"message": "Danh sách các chuyến giao hàng", "data": shipments}


@app.post("/shipments", status_code=status.HTTP_201_CREATED)
def create_shipment(shipment: CreateShipment):
    carrier = None
    for item in carriers:
        if item["id"] == shipment.carrier_id:
            carrier = item
            break

    if carrier is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Carrier not found",
        )

    if carrier["status"] != "ACTIVE":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Carrier is not ACTIVE",
        )

    if shipment.total_weight > carrier["max_weight_capacity"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Total weight exceeds carrier capacity",
        )

    for item in shipments:
        if (
            item["carrier_id"] == shipment.carrier_id
            and item["dispatch_date"] == shipment.dispatch_date.isoformat()
            and item["shift"] == shipment.shift
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Carrier already has a shipment in this shift and date",
            )

    new_shipment = {
        "id": len(shipments) + 1,
        "carrier_id": shipment.carrier_id,
        "order_reference": shipment.order_reference,
        "total_weight": shipment.total_weight,
        "dispatch_date": shipment.dispatch_date.isoformat(),
        "shift": shipment.shift,
    }

    shipments.append(new_shipment)

    return {
        "message": "Tạo chuyến giao hàng thành công",
        "data": new_shipment,
    }
