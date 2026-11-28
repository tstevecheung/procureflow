from datetime import datetime, timezone

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.procurement_project import ProcurementProject
from app.models.procurement_project_item import ProcurementProjectItem
from app.schemas.procurement_project import (
    ProcurementProjectCreate,
    ProcurementProjectItemCreate,
    ProcurementProjectItemResponse,
    ProcurementProjectListItem,
    ProcurementProjectResponse,
    ProcurementProjectStatusUpdate,
    ProcurementProjectItemUpdate,
)

app = FastAPI()


def generate_project_code(db: Session) -> str:
    sequence_value = db.execute(
        text("SELECT nextval('procurement_project_code_seq')")
    ).scalar_one()

    year = datetime.now(timezone.utc).year

    return f"PF-{year}-{sequence_value:06d}"


@app.get("/")
def root():
    return {"message": "ProcureFlow API is running"}


@app.get(
    "/procurement-projects",
    response_model=list[ProcurementProjectListItem],
)
def list_procurement_projects(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    statement = (
        select(ProcurementProject)
        .order_by(
            ProcurementProject.created_at.desc(),
            ProcurementProject.id.desc(),
        )
        .offset(skip)
        .limit(limit)
    )

    projects = db.scalars(statement).all()

    return [
        ProcurementProjectListItem(
            id=project.id,
            project_code=project.project_code,
            project_name=project.project_name,
            description=project.description,
            status=project.status,
            created_at=project.created_at,
            updated_at=project.updated_at,
        )
        for project in projects
    ]


@app.get(
    "/procurement-projects/{project_id}",
    response_model=ProcurementProjectResponse,
)
def get_procurement_project(
    project_id: int,
    db: Session = Depends(get_db),
):
    # 1. Find the project.
    project = db.get(ProcurementProject, project_id)

    # 2. Return 404 if the project does not exist.
    if project is None:
        raise HTTPException(
            status_code=404,
            detail="Procurement project not found",
        )

    # 3. Find all items belonging to the project.
    statement = (
        select(ProcurementProjectItem)
        .where(ProcurementProjectItem.project_id == project_id)
        .order_by(ProcurementProjectItem.id.asc())
    )

    items = db.scalars(statement).all()

    # 4. Build the detailed project response.
    return ProcurementProjectResponse(
        id=project.id,
        project_code=project.project_code,
        project_name=project.project_name,
        description=project.description,
        status=project.status,
        created_at=project.created_at,
        updated_at=project.updated_at,
        items=[
            {
                "id": item.id,
                "product_name": item.product_name,
                "quantity": item.quantity,
                "unit_of_measure": item.unit_of_measure,
            }
            for item in items
        ],
    )


@app.post(
    "/procurement-projects/{project_id}/items",
    response_model=ProcurementProjectItemResponse,
    status_code=201,
)
def add_procurement_project_item(
    project_id: int,
    item: ProcurementProjectItemCreate,
    db: Session = Depends(get_db),
):
    # 1. Find the parent project.
    project = db.get(ProcurementProject, project_id)

    # 2. Return 404 if the project does not exist.
    if project is None:
        raise HTTPException(
            status_code=404,
            detail="Procurement project not found",
        )

    try:
        # 3. Create the new project item.
        item_record = ProcurementProjectItem(
            project_id=project.id,
            product_name=item.product_name,
            quantity=item.quantity,
            unit_of_measure=item.unit_of_measure,
        )

        # 4. Add the item to the database session.
        db.add(item_record)

        # 5. Commit the transaction.
        db.commit()

        # 6. Refresh the item record.
        db.refresh(item_record)

    except Exception:
        db.rollback()
        raise

    # 7. Return the created item.
    return ProcurementProjectItemResponse(
        id=item_record.id,
        product_name=item_record.product_name,
        quantity=item_record.quantity,
        unit_of_measure=item_record.unit_of_measure,
    )


@app.patch(
    "/procurement-projects/{project_id}/items/{item_id}",
    response_model=ProcurementProjectItemResponse,
)
def update_procurement_project_item(
    project_id: int,
    item_id: int,
    item_update: ProcurementProjectItemUpdate,
    db: Session = Depends(get_db),
):
    # Find the item within the specified project.
    item_record = db.scalar(
        select(ProcurementProjectItem).where(
            ProcurementProjectItem.id == item_id,
            ProcurementProjectItem.project_id == project_id,
        )
    )

    # Return 404 if the item does not exist in this project.
    if item_record is None:
        raise HTTPException(
            status_code=404,
            detail="Procurement project item not found",
        )

    try:
        # Get only the fields provided by the client.
        update_data = item_update.model_dump(exclude_unset=True)

        # Apply the provided changes.
        for field_name, field_value in update_data.items():
            setattr(item_record, field_name, field_value)

        # Save the changes.
        db.commit()
        db.refresh(item_record)

    except Exception:
        db.rollback()
        raise

    return ProcurementProjectItemResponse(
        id=item_record.id,
        product_name=item_record.product_name,
        quantity=item_record.quantity,
        unit_of_measure=item_record.unit_of_measure,
    )


@app.delete(
    "/procurement-projects/{project_id}/items/{item_id}",
    status_code=204,
)
def delete_procurement_project_item(
    project_id: int,
    item_id: int,
    db: Session = Depends(get_db),
):
    # Find the item within the specified project.
    item_record = db.scalar(
        select(ProcurementProjectItem).where(
            ProcurementProjectItem.id == item_id,
            ProcurementProjectItem.project_id == project_id,
        )
    )

    # Return 404 if the item does not exist in this project.
    if item_record is None:
        raise HTTPException(
            status_code=404,
            detail="Procurement project item not found",
        )

    try:
        # Delete the item.
        db.delete(item_record)

        # Commit the transaction.
        db.commit()

    except Exception:
        db.rollback()
        raise


@app.patch(
    "/procurement-projects/{project_id}/status",
    response_model=ProcurementProjectListItem,
)
def update_procurement_project_status(
    project_id: int,
    status_update: ProcurementProjectStatusUpdate,
    db: Session = Depends(get_db),
):
    # 1. Find the project.
    project = db.get(ProcurementProject, project_id)

    # 2. Return 404 if the project does not exist.
    if project is None:
        raise HTTPException(
            status_code=404,
            detail="Procurement project not found",
        )

    # 3. Update the project status.
    project.status = status_update.status

    # 4. Commit the database transaction.
    try:
        db.commit()
        db.refresh(project)
    except Exception:
        db.rollback()
        raise

    # 5. Return the updated project.
    return ProcurementProjectListItem(
        id=project.id,
        project_code=project.project_code,
        project_name=project.project_name,
        description=project.description,
        status=project.status,
        created_at=project.created_at,
        updated_at=project.updated_at,
    )


@app.post(
    "/procurement-projects",
    response_model=ProcurementProjectResponse,
    status_code=201,
)
def create_procurement_project(
    project: ProcurementProjectCreate,
    db: Session = Depends(get_db),
):
    try:
        # 1. Generate the project code
        project_record = ProcurementProject(
            project_code=generate_project_code(db),
            project_name=project.project_name,
            description=project.description,
        )

        # 2. Add the main project record
        db.add(project_record)
        db.flush()

        # 3. Add all project items
        item_records = []

        for item in project.items:
            item_record = ProcurementProjectItem(
                project_id=project_record.id,
                product_name=item.product_name,
                quantity=item.quantity,
                unit_of_measure=item.unit_of_measure,
            )

            db.add(item_record)
            item_records.append(item_record)

        # 4. Flush all item records
        db.flush()

        # 5. Commit the transaction
        db.commit()

        # 6. Refresh the project record
        db.refresh(project_record)

        # 7. Build the API response
        return ProcurementProjectResponse(
            id=project_record.id,
            project_code=project_record.project_code,
            project_name=project_record.project_name,
            description=project_record.description,
            status=project_record.status,
            created_at=project_record.created_at,
            updated_at=project_record.updated_at,
            items=[
                {
                    "id": item.id,
                    "product_name": item.product_name,
                    "quantity": item.quantity,
                    "unit_of_measure": item.unit_of_measure,
                }
                for item in item_records
            ],
        )

    except Exception:
        db.rollback()
        raise
