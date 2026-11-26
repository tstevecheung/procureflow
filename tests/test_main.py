from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.main import app
from app.schemas.procurement_project import ProcurementProjectCreate


client = TestClient(app)


def test_create_procurement_project_with_valid_data():
    project = ProcurementProjectCreate(
        project_name="US HDPE Bottle Procurement",
        product_name="HDPE Bottle",
        quantity="50000",
        unit_of_measure="pcs",
    )

    assert project.project_name == "US HDPE Bottle Procurement"
    assert project.product_name == "HDPE Bottle"
    assert project.quantity == Decimal("50000")
    assert project.unit_of_measure == "pcs"


@pytest.mark.parametrize("quantity", ["0", "-12.5"])
def test_create_procurement_project_with_invalid_quantity(quantity):
    with pytest.raises(ValidationError):
        ProcurementProjectCreate(
            project_name="Test Project",
            product_name="HDPE Bottle",
            quantity=quantity,
            unit_of_measure="pcs",
        )


def test_create_procurement_project_without_project_name():
    with pytest.raises(ValidationError):
        ProcurementProjectCreate(
            product_name="HDPE Bottle",
            quantity="50000",
            unit_of_measure="pcs",
        )


@pytest.mark.parametrize(
    "missing_field",
    ["product_name", "quantity", "unit_of_measure"],
)
def test_create_procurement_project_with_missing_required_field(missing_field):
    project_data = {
        "project_name": "Test Project",
        "product_name": "HDPE Bottle",
        "quantity": "50000",
        "unit_of_measure": "pcs",
    }

    project_data.pop(missing_field)

    with pytest.raises(ValidationError):
        ProcurementProjectCreate(**project_data)


@pytest.mark.parametrize(
    "invalid_quantity",
    ["abc", "not-a-number"],
)
def test_create_procurement_project_with_invalid_quantity_type(invalid_quantity):
    with pytest.raises(ValidationError):
        ProcurementProjectCreate(
            project_name="Test Project",
            product_name="HDPE Bottle",
            quantity=invalid_quantity,
            unit_of_measure="pcs",
        )


def test_create_procurement_project_api_success():
    response = client.post(
        "/procurement-projects",
        json={
            "project_name": "US HDPE Bottle Procurement",
            "product_name": "HDPE Bottle",
            "quantity": "50000",
            "unit_of_measure": "pcs",
        },
    )

    assert response.status_code == 200

    assert response.json() == {
        "project_name": "US HDPE Bottle Procurement",
        "product_name": "HDPE Bottle",
        "quantity": "50000",
        "unit_of_measure": "pcs",
    }


def test_create_procurement_project_api_with_invalid_quantity():
    response = client.post(
        "/procurement-projects",
        json={
            "project_name": "US HDPE Bottle Procurement",
            "product_name": "HDPE Bottle",
            "quantity": "-500",
            "unit_of_measure": "pcs",
        },
    )

    assert response.status_code == 422

    assert response.json()["detail"][0]["type"] == "greater_than"

    assert response.json()["detail"][0]["loc"] == [
        "body",
        "quantity",
    ]
