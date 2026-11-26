from datetime import datetime, timezone
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.main import app
from app.schemas.procurement_project import (
    ProcurementProjectCreate,
    ProcurementProjectResponse,
)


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


def test_procurement_project_response_with_valid_data():
    now = datetime.now(timezone.utc)

    project = ProcurementProjectResponse(
        id=1,
        project_name="US HDPE Bottle Procurement",
        product_name="HDPE Bottle",
        quantity=Decimal("50000"),
        unit_of_measure="pcs",
        status="draft",
        created_at=now,
        updated_at=now,
    )

    assert project.id == 1
    assert project.status == "draft"
    assert project.quantity == Decimal("50000")
    assert project.created_at == now
    assert project.updated_at == now


@pytest.mark.parametrize(
    "status",
    ["draft", "sourcing", "completed", "cancelled"],
)
def test_procurement_project_response_with_valid_status(status):
    now = datetime.now(timezone.utc)

    project = ProcurementProjectResponse(
        id=1,
        project_name="Test Project",
        product_name="HDPE Bottle",
        quantity=Decimal("50000"),
        unit_of_measure="pcs",
        status=status,
        created_at=now,
        updated_at=now,
    )

    assert project.status == status


def test_procurement_project_response_with_invalid_status():
    now = datetime.now(timezone.utc)

    with pytest.raises(ValidationError):
        ProcurementProjectResponse(
            id=1,
            project_name="Test Project",
            product_name="HDPE Bottle",
            quantity=Decimal("50000"),
            unit_of_measure="pcs",
            status="sorucing",
            created_at=now,
            updated_at=now,
        )
