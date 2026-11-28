from datetime import datetime, timezone
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy import select

from app.main import app
from app.schemas.procurement_project import (
    ProcurementProjectCreate,
    ProcurementProjectResponse,
)
from app.models.procurement_project import ProcurementProject
from app.models.procurement_project_item import ProcurementProjectItem


client = TestClient(app)


def test_create_project_with_multiple_items():
    project = ProcurementProjectCreate(
        project_name="US HDPE Bottle Procurement",
        items=[
            {
                "product_name": "HDPE Bottle",
                "quantity": "50000",
                "unit_of_measure": "pcs",
            },
            {
                "product_name": "Bottle Cap",
                "quantity": "50000",
                "unit_of_measure": "pcs",
            },
        ],
    )

    assert project.project_name == "US HDPE Bottle Procurement"
    assert len(project.items) == 2
    assert project.items[0].quantity == Decimal("50000")


def test_create_project_allows_duplicate_product_names():
    project = ProcurementProjectCreate(
        project_name="Test Project",
        items=[
            {
                "product_name": "HDPE Bottle",
                "quantity": "50000",
                "unit_of_measure": "pcs",
            },
            {
                "product_name": "HDPE Bottle",
                "quantity": "20000",
                "unit_of_measure": "pcs",
            },
        ],
    )

    assert len(project.items) == 2
    assert project.items[0].product_name == project.items[1].product_name


@pytest.mark.parametrize("quantity", ["0", "-12.5", "abc"])
def test_create_project_with_invalid_quantity(quantity):
    with pytest.raises(ValidationError):
        ProcurementProjectCreate(
            project_name="Test Project",
            items=[
                {
                    "product_name": "HDPE Bottle",
                    "quantity": quantity,
                    "unit_of_measure": "pcs",
                }
            ],
        )


def test_create_project_without_project_name():
    with pytest.raises(ValidationError):
        ProcurementProjectCreate(
            items=[
                {
                    "product_name": "HDPE Bottle",
                    "quantity": "50000",
                    "unit_of_measure": "pcs",
                }
            ],
        )


def test_create_project_without_items():
    with pytest.raises(ValidationError):
        ProcurementProjectCreate(
            project_name="Test Project",
            items=[],
        )


def test_create_project_with_missing_item_field():
    with pytest.raises(ValidationError):
        ProcurementProjectCreate(
            project_name="Test Project",
            items=[
                {
                    "product_name": "HDPE Bottle",
                    "quantity": "50000",
                }
            ],
        )


def test_create_project_api_success(db_session):
    response = client.post(
        "/procurement-projects",
        json={
            "project_name": "US HDPE Bottle Procurement",
            "description": "Procurement for US market",
            "items": [
                {
                    "product_name": "HDPE Bottle",
                    "quantity": "50000",
                    "unit_of_measure": "pcs",
                },
                {
                    "product_name": "Bottle Cap",
                    "quantity": "50000",
                    "unit_of_measure": "pcs",
                },
            ],
        },
    )

    # Verify the API response.
    assert response.status_code == 201
    assert response.json()["project_name"] == "US HDPE Bottle Procurement"
    assert len(response.json()["items"]) == 2

    # Verify the project was actually saved in the database.
    project_id = response.json()["id"]

    saved_project = db_session.get(
        ProcurementProject,
        project_id,
    )

    assert saved_project is not None
    assert saved_project.project_name == "US HDPE Bottle Procurement"
    assert saved_project.project_code.startswith("PF-")

    # Verify all project items were saved.
    saved_items = db_session.scalars(
        select(ProcurementProjectItem).where(
            ProcurementProjectItem.project_id == project_id
        )
    ).all()

    assert len(saved_items) == 2
    assert {item.product_name for item in saved_items} == {
        "HDPE Bottle",
        "Bottle Cap",
    }


def test_list_projects_api_success(db_session):
    # Create two projects through the API.
    for project_name in ["Project A", "Project B"]:
        response = client.post(
            "/procurement-projects",
            json={
                "project_name": project_name,
                "items": [
                    {
                        "product_name": "HDPE Bottle",
                        "quantity": "1000",
                        "unit_of_measure": "pcs",
                    }
                ],
            },
        )
        assert response.status_code == 201

    # Request the project list.
    response = client.get("/procurement-projects")

    assert response.status_code == 200

    projects = response.json()

    assert len(projects) == 2
    assert {project["project_name"] for project in projects} == {
        "Project A",
        "Project B",
    }

    # List responses should not contain project items.
    for project in projects:
        assert "items" not in project
        assert "project_code" in project
        assert "status" in project


def test_list_projects_api_pagination(db_session):
    # Create three projects.
    for project_name in ["Project A", "Project B", "Project C"]:
        response = client.post(
            "/procurement-projects",
            json={
                "project_name": project_name,
                "items": [
                    {
                        "product_name": "HDPE Bottle",
                        "quantity": "1000",
                        "unit_of_measure": "pcs",
                    }
                ],
            },
        )
        assert response.status_code == 201

    # Request only one project, skipping the newest one.
    response = client.get(
        "/procurement-projects",
        params={"skip": 1, "limit": 1},
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["project_name"] == "Project B"


def test_list_projects_api_empty(db_session):
    response = client.get("/procurement-projects")

    assert response.status_code == 200
    assert response.json() == []


def test_list_projects_api_uses_id_as_tiebreaker(db_session):
    same_timestamp = datetime(2026, 1, 1, tzinfo=timezone.utc)

    projects = [
        ProcurementProject(
            project_code=f"PF-2026-TEST{i:03d}",
            project_name=f"Project {i}",
            status="draft",
            created_at=same_timestamp,
            updated_at=same_timestamp,
        )
        for i in range(1, 4)
    ]

    db_session.add_all(projects)
    db_session.flush()

    expected_names = [
        "Project 3",
        "Project 2",
        "Project 1",
    ]

    response = client.get(
        "/procurement-projects",
        params={"skip": 0, "limit": 3},
    )

    assert response.status_code == 200
    assert [
        project["project_name"]
        for project in response.json()
    ] == expected_names


def test_get_project_api_success(db_session):
    # Create a project with two items.
    create_response = client.post(
        "/procurement-projects",
        json={
            "project_name": "Project Detail Test",
            "description": "Testing project details",
            "items": [
                {
                    "product_name": "HDPE Bottle",
                    "quantity": "50000",
                    "unit_of_measure": "pcs",
                },
                {
                    "product_name": "Bottle Cap",
                    "quantity": "50000",
                    "unit_of_measure": "pcs",
                },
            ],
        },
    )

    assert create_response.status_code == 201

    project_id = create_response.json()["id"]

    # Request project details.
    response = client.get(
        f"/procurement-projects/{project_id}"
    )

    assert response.status_code == 200

    project = response.json()

    assert project["id"] == project_id
    assert project["project_name"] == "Project Detail Test"
    assert project["description"] == "Testing project details"
    assert len(project["items"]) == 2

    assert {item["product_name"] for item in project["items"]} == {
        "HDPE Bottle",
        "Bottle Cap",
    }


def test_get_project_api_orders_items_by_id(db_session):
    project = ProcurementProject(
        project_code="PF-2026-ITEM001",
        project_name="Item Ordering Test",
        status="draft",
    )

    db_session.add(project)
    db_session.flush()

    same_timestamp = datetime(2026, 1, 1, tzinfo=timezone.utc)

    items = [
        ProcurementProjectItem(
            id=900000003,
            project_id=project.id,
            product_name="Product 1",
            quantity=Decimal("100"),
            unit_of_measure="pcs",
            created_at=same_timestamp,
            updated_at=same_timestamp,
        ),
        ProcurementProjectItem(
            id=900000002,
            project_id=project.id,
            product_name="Product 2",
            quantity=Decimal("100"),
            unit_of_measure="pcs",
            created_at=same_timestamp,
            updated_at=same_timestamp,
        ),
        ProcurementProjectItem(
            id=900000001,
            project_id=project.id,
            product_name="Product 3",
            quantity=Decimal("100"),
            unit_of_measure="pcs",
            created_at=same_timestamp,
            updated_at=same_timestamp,
        ),
    ]

    db_session.add_all(items)
    db_session.flush()

    expected_names = [
        "Product 3",
        "Product 2",
        "Product 1",
    ]

    response = client.get(
        f"/procurement-projects/{project.id}"
    )

    assert response.status_code == 200
    assert [
        item["product_name"]
        for item in response.json()["items"]
    ] == expected_names


def test_get_project_api_not_found(db_session):
    response = client.get("/procurement-projects/999999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Procurement project not found"


def test_get_project_api_without_items(db_session):
    # Create a project directly in the database without items.
    project = ProcurementProject(
        project_code="PF-2026-999999",
        project_name="Project Without Items",
        description="Testing an empty item list",
    )

    db_session.add(project)
    db_session.flush()

    # Request project details.
    response = client.get(
        f"/procurement-projects/{project.id}"
    )

    assert response.status_code == 200

    project_data = response.json()

    assert project_data["project_name"] == "Project Without Items"
    assert project_data["items"] == []


def test_add_project_item_api_success(db_session):
    # 1. Create a parent project.
    create_response = client.post(
        "/procurement-projects",
        json={
            "project_name": "Add Item Test",
            "items": [
                {
                    "product_name": "HDPE Bottle",
                    "quantity": "1000",
                    "unit_of_measure": "pcs",
                }
            ],
        },
    )

    assert create_response.status_code == 201

    project_id = create_response.json()["id"]

    # 2. Add a new item to the project.
    response = client.post(
        f"/procurement-projects/{project_id}/items",
        json={
            "product_name": "Bottle Cap",
            "quantity": "5000",
            "unit_of_measure": "pcs",
        },
    )

    assert response.status_code == 201

    item_data = response.json()

    assert item_data["id"] is not None
    assert item_data["product_name"] == "Bottle Cap"
    assert Decimal(item_data["quantity"]) == Decimal("5000")
    assert item_data["unit_of_measure"] == "pcs"

    # 3. Verify the item was saved in the database.
    saved_item = db_session.get(
        ProcurementProjectItem,
        item_data["id"],
    )

    assert saved_item is not None
    assert saved_item.project_id == project_id
    assert saved_item.product_name == "Bottle Cap"


def test_add_project_item_api_not_found(db_session):
    response = client.post(
        "/procurement-projects/999999/items",
        json={
            "product_name": "Bottle Cap",
            "quantity": "5000",
            "unit_of_measure": "pcs",
        },
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Procurement project not found"


def test_add_project_item_api_invalid_quantity(db_session):
    # 1. Create a parent project.
    create_response = client.post(
        "/procurement-projects",
        json={
            "project_name": "Invalid Item Test",
            "items": [
                {
                    "product_name": "HDPE Bottle",
                    "quantity": "1000",
                    "unit_of_measure": "pcs",
                }
            ],
        },
    )

    assert create_response.status_code == 201

    project_id = create_response.json()["id"]

    # 2. Count existing items before the request.
    items_before = db_session.scalars(
        select(ProcurementProjectItem).where(
            ProcurementProjectItem.project_id == project_id
        )
    ).all()

    # 3. Try to add an item with zero quantity.
    response = client.post(
        f"/procurement-projects/{project_id}/items",
        json={
            "product_name": "Bottle Cap",
            "quantity": "0",
            "unit_of_measure": "pcs",
        },
    )

    assert response.status_code == 422

    # 4. Verify that no new item was saved.
    items_after = db_session.scalars(
        select(ProcurementProjectItem).where(
            ProcurementProjectItem.project_id == project_id
        )
    ).all()

    assert len(items_after) == len(items_before)


def test_update_project_item_api_success(db_session):
    project = ProcurementProject(
        project_code="PF-2026-TEST-UPDATE",
        project_name="Test Update Project",
    )
    db_session.add(project)
    db_session.flush()

    item = ProcurementProjectItem(
        project_id=project.id,
        product_name="Original Product",
        quantity=Decimal("10"),
        unit_of_measure="pcs",
    )
    db_session.add(item)
    db_session.commit()

    response = client.patch(
        f"/procurement-projects/{project.id}/items/{item.id}",
        json={
            "product_name": "Updated Product",
            "quantity": 20,
        },
    )

    assert response.status_code == 200
    assert response.json()["product_name"] == "Updated Product"
    assert Decimal(response.json()["quantity"]) == Decimal("20")
    assert response.json()["unit_of_measure"] == "pcs"

    db_session.refresh(item)
    assert item.product_name == "Updated Product"
    assert item.quantity == Decimal("20")


def test_update_project_item_api_partial_update(db_session):
    project = ProcurementProject(
        project_code="PF-2026-TEST-PARTIAL",
        project_name="Test Partial Update",
    )
    db_session.add(project)
    db_session.flush()

    item = ProcurementProjectItem(
        project_id=project.id,
        product_name="Original Product",
        quantity=Decimal("10"),
        unit_of_measure="pcs",
    )
    db_session.add(item)
    db_session.commit()

    response = client.patch(
        f"/procurement-projects/{project.id}/items/{item.id}",
        json={"quantity": 30},
    )

    assert response.status_code == 200
    assert Decimal(response.json()["quantity"]) == Decimal("30")
    assert response.json()["product_name"] == "Original Product"
    assert response.json()["unit_of_measure"] == "pcs"


def test_update_project_item_api_wrong_project(db_session):
    project_1 = ProcurementProject(
        project_code="PF-2026-TEST-OWNER-1",
        project_name="Project One",
    )
    project_2 = ProcurementProject(
        project_code="PF-2026-TEST-OWNER-2",
        project_name="Project Two",
    )

    db_session.add_all([project_1, project_2])
    db_session.flush()

    item = ProcurementProjectItem(
        project_id=project_1.id,
        product_name="Original Product",
        quantity=Decimal("10"),
        unit_of_measure="pcs",
    )
    db_session.add(item)
    db_session.commit()

    response = client.patch(
        f"/procurement-projects/{project_2.id}/items/{item.id}",
        json={"product_name": "Unauthorized Change"},
    )

    assert response.status_code == 404

    db_session.refresh(item)
    assert item.product_name == "Original Product"


def test_update_project_item_api_item_not_found(db_session):
    project = ProcurementProject(
        project_code="PF-2026-TEST-NOT-FOUND",
        project_name="Test Item Not Found",
    )
    db_session.add(project)
    db_session.commit()

    response = client.patch(
        f"/procurement-projects/{project.id}/items/999999",
        json={"product_name": "Updated Product"},
    )

    assert response.status_code == 404


def test_update_project_item_api_invalid_quantity(db_session):
    project = ProcurementProject(
        project_code="PF-2026-TEST-INVALID-QTY",
        project_name="Test Invalid Quantity",
    )
    db_session.add(project)
    db_session.flush()

    item = ProcurementProjectItem(
        project_id=project.id,
        product_name="Original Product",
        quantity=Decimal("10"),
        unit_of_measure="pcs",
    )
    db_session.add(item)
    db_session.commit()

    response = client.patch(
        f"/procurement-projects/{project.id}/items/{item.id}",
        json={"quantity": 0},
    )

    assert response.status_code == 422

    db_session.refresh(item)
    assert item.quantity == Decimal("10")


def test_update_project_item_api_empty_request(db_session):
    project = ProcurementProject(
        project_code="PF-2026-TEST-EMPTY",
        project_name="Test Empty Update",
    )
    db_session.add(project)
    db_session.flush()

    item = ProcurementProjectItem(
        project_id=project.id,
        product_name="Original Product",
        quantity=Decimal("10"),
        unit_of_measure="pcs",
    )
    db_session.add(item)
    db_session.commit()

    response = client.patch(
        f"/procurement-projects/{project.id}/items/{item.id}",
        json={},
    )

    assert response.status_code == 422

    db_session.refresh(item)
    assert item.product_name == "Original Product"


def test_delete_project_item_api_success(db_session):
    project = ProcurementProject(
        project_code="PF-2026-TEST-DELETE",
        project_name="Test Delete Project",
    )
    db_session.add(project)
    db_session.flush()

    item = ProcurementProjectItem(
        project_id=project.id,
        product_name="Product To Delete",
        quantity=Decimal("10"),
        unit_of_measure="pcs",
    )
    db_session.add(item)
    db_session.commit()

    item_id = item.id

    response = client.delete(
        f"/procurement-projects/{project.id}/items/{item_id}"
    )

    assert response.status_code == 204
    assert response.content == b""

    deleted_item = db_session.get(ProcurementProjectItem, item_id)
    assert deleted_item is None


def test_delete_project_item_api_not_found(db_session):
    project = ProcurementProject(
        project_code="PF-2026-TEST-DELETE-NOT-FOUND",
        project_name="Test Delete Not Found",
    )
    db_session.add(project)
    db_session.commit()

    response = client.delete(
        f"/procurement-projects/{project.id}/items/999999"
    )

    assert response.status_code == 404


def test_delete_project_item_api_wrong_project(db_session):
    project_1 = ProcurementProject(
        project_code="PF-2026-TEST-DELETE-OWNER-1",
        project_name="Delete Project One",
    )
    project_2 = ProcurementProject(
        project_code="PF-2026-TEST-DELETE-OWNER-2",
        project_name="Delete Project Two",
    )

    db_session.add_all([project_1, project_2])
    db_session.flush()

    item = ProcurementProjectItem(
        project_id=project_1.id,
        product_name="Protected Product",
        quantity=Decimal("10"),
        unit_of_measure="pcs",
    )
    db_session.add(item)
    db_session.commit()

    item_id = item.id

    response = client.delete(
        f"/procurement-projects/{project_2.id}/items/{item_id}"
    )

    assert response.status_code == 404

    existing_item = db_session.get(ProcurementProjectItem, item_id)
    assert existing_item is not None
    assert existing_item.product_name == "Protected Product"


def test_update_project_status_api_success(db_session):
    # Create a project.
    create_response = client.post(
        "/procurement-projects",
        json={
            "project_name": "Status Update Test",
            "items": [
                {
                    "product_name": "HDPE Bottle",
                    "quantity": "1000",
                    "unit_of_measure": "pcs",
                }
            ],
        },
    )

    assert create_response.status_code == 201

    project_id = create_response.json()["id"]

    # Update the project status.
    response = client.patch(
        f"/procurement-projects/{project_id}/status",
        json={"status": "sourcing"},
    )

    assert response.status_code == 200
    assert response.json()["id"] == project_id
    assert response.json()["status"] == "sourcing"

    # Verify the status was saved in the database.
    saved_project = db_session.get(
        ProcurementProject,
        project_id,
    )

    assert saved_project.status == "sourcing"


def test_update_project_status_api_invalid_status(db_session):
    # Create a project.
    create_response = client.post(
        "/procurement-projects",
        json={
            "project_name": "Invalid Status Test",
            "items": [
                {
                    "product_name": "HDPE Bottle",
                    "quantity": "1000",
                    "unit_of_measure": "pcs",
                }
            ],
        },
    )

    assert create_response.status_code == 201

    project_id = create_response.json()["id"]

    # Try to update using an invalid status.
    response = client.patch(
        f"/procurement-projects/{project_id}/status",
        json={"status": "pending"},
    )

    assert response.status_code == 422

    # Verify the original status remains unchanged.
    saved_project = db_session.get(
        ProcurementProject,
        project_id,
    )

    assert saved_project.status == "draft"


def test_update_project_status_api_not_found(db_session):
    response = client.patch(
        "/procurement-projects/999999/status",
        json={"status": "sourcing"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Procurement project not found"


def test_create_project_rolls_back_when_item_insertion_fails(
    db_session,
    monkeypatch,
):
    original_flush = db_session.flush
    flush_count = 0

    def failing_flush(*args, **kwargs):
        nonlocal flush_count
        flush_count += 1

        # Allow the project record to be inserted.
        if flush_count == 1:
            return original_flush(*args, **kwargs)

        # Simulate a failure when inserting project items.
        raise RuntimeError("Simulated item insertion failure")

    monkeypatch.setattr(db_session, "flush", failing_flush)

    test_client = TestClient(
        app,
        raise_server_exceptions=False,
    )

    response = test_client.post(
        "/procurement-projects",
        json={
            "project_name": "Rollback Test Project",
            "items": [
                {
                    "product_name": "HDPE Bottle",
                    "quantity": "50000",
                    "unit_of_measure": "pcs",
                }
            ],
        },
    )

    # The API should return an internal server error.
    assert response.status_code == 500

    # Restore the original flush method before querying the database.
    monkeypatch.setattr(db_session, "flush", original_flush)

    # The project must not remain in the database.
    saved_projects = db_session.scalars(
        select(ProcurementProject).where(
            ProcurementProject.project_name == "Rollback Test Project"
        )
    ).all()

    assert len(saved_projects) == 0


def test_create_project_api_with_invalid_quantity():
    response = client.post(
        "/procurement-projects",
        json={
            "project_name": "Test Project",
            "items": [
                {
                    "product_name": "HDPE Bottle",
                    "quantity": "-500",
                    "unit_of_measure": "pcs",
                }
            ],
        },
    )

    assert response.status_code == 422


def test_project_response_with_valid_data():
    now = datetime.now(timezone.utc)

    project = ProcurementProjectResponse(
        id=1,
        project_code="PF-2026-000001",
        project_name="US HDPE Bottle Procurement",
        description=None,
        status="draft",
        created_at=now,
        updated_at=now,
        items=[
            {
                "id": 1,
                "product_name": "HDPE Bottle",
                "quantity": Decimal("50000"),
                "unit_of_measure": "pcs",
            }
        ],
    )

    assert project.id == 1
    assert project.project_code == "PF-2026-000001"
    assert project.items[0].quantity == Decimal("50000")


@pytest.mark.parametrize(
    "status",
    ["draft", "sourcing", "completed", "cancelled"],
)
def test_project_response_with_valid_status(status):
    now = datetime.now(timezone.utc)

    project = ProcurementProjectResponse(
        id=1,
        project_code="PF-2026-000001",
        project_name="Test Project",
        description=None,
        status=status,
        created_at=now,
        updated_at=now,
        items=[],
    )

    assert project.status == status


def test_project_response_with_invalid_status():
    now = datetime.now(timezone.utc)

    with pytest.raises(ValidationError):
        ProcurementProjectResponse(
            id=1,
            project_code="PF-2026-000001",
            project_name="Test Project",
            description=None,
            status="sorucing",
            created_at=now,
            updated_at=now,
            items=[],
        )
