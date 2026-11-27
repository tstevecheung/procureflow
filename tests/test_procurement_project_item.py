
from sqlalchemy import CheckConstraint, ForeignKeyConstraint, Numeric, UniqueConstraint

from app.db.base import Base
from app.models.procurement_project import ProcurementProject
from app.models.procurement_project_item import ProcurementProjectItem


def test_procurement_project_item_table_is_registered():
    assert "procurement_project_items" in Base.metadata.tables


def test_procurement_project_item_has_project_foreign_key():
    table = ProcurementProjectItem.__table__

    foreign_keys = [
        constraint
        for constraint in table.constraints
        if isinstance(constraint, ForeignKeyConstraint)
    ]

    assert len(foreign_keys) == 1
    assert foreign_keys[0].elements[0].target_fullname == (
        "procurement_projects.id"
    )


def test_procurement_project_item_quantity_uses_numeric_18_4():
    quantity_column = ProcurementProjectItem.__table__.c.quantity

    assert isinstance(quantity_column.type, Numeric)
    assert quantity_column.type.precision == 18
    assert quantity_column.type.scale == 4
    assert quantity_column.nullable is False


def test_procurement_project_item_quantity_must_be_positive():
    constraints = [
        constraint
        for constraint in ProcurementProjectItem.__table__.constraints
        if isinstance(constraint, CheckConstraint)
    ]

    assert any(
        str(constraint.sqltext) == "quantity > 0"
        for constraint in constraints
    )


def test_duplicate_product_names_are_allowed():
    table = ProcurementProjectItem.__table__

    unique_constraints = [
        constraint
        for constraint in table.constraints
        if isinstance(constraint, UniqueConstraint)
    ]

    assert not ProcurementProjectItem.__table__.c.product_name.unique
    assert not any(
        "product_name" in [column.name for column in constraint.columns]
        for constraint in unique_constraints
    )
