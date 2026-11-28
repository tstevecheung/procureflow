
from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.schemas.procurement_project import (
    ProcurementProjectItemCreate,
    ProcurementProjectItemUpdate,
)


@pytest.mark.parametrize(
    "quantity",
    [
        Decimal("50000"),
        Decimal("12.1234"),
        Decimal("0.0001"),
    ],
)
def test_item_create_accepts_valid_quantity(quantity):
    item = ProcurementProjectItemCreate(
        product_name="HDPE Bottle",
        quantity=quantity,
        unit_of_measure="pcs",
    )

    assert item.quantity == quantity


@pytest.mark.parametrize(
    "quantity",
    [
        Decimal("12.12345"),
        Decimal("100000000000000"),
        Decimal("0"),
        Decimal("-10"),
    ],
)
def test_item_create_rejects_invalid_quantity(quantity):
    with pytest.raises(ValidationError):
        ProcurementProjectItemCreate(
            product_name="HDPE Bottle",
            quantity=quantity,
            unit_of_measure="pcs",
        )


def test_item_update_rejects_quantity_with_more_than_four_decimal_places():
    with pytest.raises(ValidationError):
        ProcurementProjectItemUpdate(
            quantity=Decimal("12.12345"),
        )


def test_item_update_rejects_quantity_exceeding_max_digits():
    with pytest.raises(ValidationError):
        ProcurementProjectItemUpdate(
            quantity=Decimal("100000000000000"),
        )
