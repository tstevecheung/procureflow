# ProcureFlow

**AI-Powered Global Procurement Intelligence & Supplier Management Platform**

ProcureFlow is a buyer-side procurement management and decision-support platform designed to help businesses manage global sourcing projects through structured procurement workflows, supplier qualification, evidence-based evaluation, and traceable decisions.

The project is being developed incrementally, starting with a functional backend MVP focused on procurement projects and their product items.

---

## 1. Project Overview

### Vision

ProcureFlow aims to help small and medium-sized businesses manage global procurement more systematically.

The long-term vision is to provide a platform for:

- Global supplier discovery and management.
- Supplier qualification and verification.
- Compliance and certification evidence management.
- Factory capability and quality assessment.
- Sample evaluation and production validation.
- Quotation comparison and total procurement cost analysis.
- Supplier risk assessment and sourcing decisions.

The initial industry focus is industrial packaging procurement, including HDPE plastic bottles, caps, and related products.

The underlying product design is intended to support expansion into other industries and global markets.

### Product Positioning

ProcureFlow is designed as a buyer-side procurement management and decision-support platform.

It is not intended to operate as a public supplier transaction marketplace or replace enterprise ERP and accounting systems.

---

## 2. Current Development Status

**Current stage: Backend MVP**

The foundational backend and core procurement project management functionality have been implemented.

### Implemented

- FastAPI application foundation.
- PostgreSQL database integration.
- SQLAlchemy ORM models.
- Procurement project and project item data models.
- Project creation with transactional database operations.
- Automatic procurement project code generation.
- Paginated procurement project listing.
- Procurement project detail retrieval.
- Procurement project status updates.
- Project item creation, partial updates, and deletion.
- Database-backed API integration tests.
- Separate automated testing database.
- Product requirements and database design documentation.

### Not Yet Implemented

The following capabilities are part of the longer-term product roadmap:

- Supplier master data management.
- Factory and manufacturing capability management.
- Supplier qualification workflows.
- Compliance and certification evidence management.
- Evidence verification and version control.
- Factory audits and quality assessments.
- Sample evaluation and production validation.
- Supplier quotation and commercial comparison.
- Total Cost of Ownership (TCO) analysis.
- Supplier selection and risk management.
- AI-assisted procurement intelligence.

These are planned capabilities, not currently implemented features.

---

## 3. Implemented API Features

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API health response |
| POST | `/procurement-projects` | Create a procurement project with product items |
| GET | `/procurement-projects` | Retrieve a paginated project list |
| GET | `/procurement-projects/{project_id}` | Retrieve project details and associated items |
| PATCH | `/procurement-projects/{project_id}/status` | Update project status |
| POST | `/procurement-projects/{project_id}/items` | Add a product item to a project |
| PATCH | `/procurement-projects/{project_id}/items/{item_id}` | Partially update a project item |
| DELETE | `/procurement-projects/{project_id}/items/{item_id}` | Delete a project item |

### API Design and Business Rules

- Project codes are generated automatically using the format `PF-{YEAR}-{SEQUENCE}`.
- Project creation requires at least one product item.
- Project and item creation are handled within a database transaction.
- Project listing supports pagination through `skip` and `limit`.
- Project status values are restricted to `draft`, `sourcing`, `completed`, and `cancelled`.
- Product quantities must be greater than zero.
- Item updates support partial updates.
- Item updates and deletions verify that the item belongs to the specified project.
- Missing projects and items return appropriate HTTP 404 responses.
- Invalid request data is rejected through API validation.

---

## 4. Core Business Principles

ProcureFlow is designed around evidence-based procurement rather than price-only supplier selection.

### 4.1 Supplier Qualification First

Mandatory supplier qualification requirements must be satisfied before commercial evaluation.

### 4.2 Compliance Before Cost

A supplier that fails mandatory compliance requirements must not be selected simply because its price is lower.

### 4.3 Quality Before Price

Quality requirements and manufacturing capabilities must be considered before commercial advantages.

### 4.4 Verification Before Trust

Supplier-provided certificates and documents must not automatically be treated as verified evidence.

Document authenticity, validity, scope, and applicability are separate considerations.

### 4.5 Project-Specific Evaluation

Supplier qualification and evaluation results must be assessed in the context of the relevant procurement project, product, intended use, and target market.

### 4.6 Human-Controlled Decisions

AI may assist with research, document extraction, comparison, and risk identification.

Final evidence verification, supplier qualification, and procurement decisions remain subject to human review.

---

## 5. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.15.2 |
| Web Framework | FastAPI 0.165.0 |
| Database | PostgreSQL |
| ORM | SQLAlchemy 2.1.9 |
| PostgreSQL Driver | Psycopg 3.3.9 |
| ASGI Server | Uvicorn 0.54.0 |
| Data Validation | Pydantic |
| HTTP Client / API Testing | HTTPX 0.28.1 |
| Automated Testing | Pytest 9.2.0 |
| Environment Configuration | python-dotenv 1.2.4 |
| Version Control | Git and GitHub |

### Planned Technologies

The following technologies may be introduced in later development phases:

- React and TypeScript for the frontend.
- Docker for application deployment.
- LLM and Retrieval-Augmented Generation (RAG) for AI-assisted procurement.
- AI agents for selected research and workflow assistance.

They are not part of the currently implemented backend stack.

---

## 6. System Architecture

The current implementation follows a modular backend structure.

```text
Client
  |
  v
FastAPI Application
  |
  +---- API Endpoints
  |       |
  |       +---- Procurement Project Operations
  |       +---- Procurement Project Item Operations
  |
  +---- Pydantic Schemas
  |       |
  |       +---- Request Validation
  |       +---- Response Serialization
  |
  +---- SQLAlchemy ORM Models
  |       |
  |       +---- ProcurementProject
  |       +---- ProcurementProjectItem
  |
  +---- Database Session Management
          |
          v
       PostgreSQL
```

### Architecture Responsibilities

- **FastAPI:** Handles HTTP requests, endpoint execution, and dependency injection.
- **Pydantic Schemas:** Validate incoming request data and define API response structures.
- **SQLAlchemy Models:** Represent database entities and their relationships.
- **Database Module:** Creates the database engine and manages database sessions.
- **PostgreSQL:** Stores procurement project and product item records.

The architecture will evolve as additional procurement domains are implemented.

---

## 7. Database Design

The current physical database implementation includes two core business entities:

| Table | Responsibility |
|---|---|
| `procurement_projects` | Stores procurement project records |
| `procurement_project_items` | Stores product items belonging to procurement projects |

### Database Design Principles

The broader database design establishes the following principles for future implementation:

- Data integrity through API validation, business rules, and database constraints.
- Separation of reusable supplier master data and project-specific evaluations.
- Preservation of historical business records.
- Versioning of important business evidence and requirements.
- Transactional consistency for related database operations.
- Human-controlled qualification and selection decisions.

The logical database design includes additional planned entities for suppliers, factories, compliance evidence, assessments, quotations, and supplier selection.

Their inclusion in the design document does not mean they have already been implemented.

See [Database Design](docs/DATABASE_DESIGN.md) for the detailed specification.

---

## 8. Project Documentation

| Document | Description |
|---|---|
| [Product Requirements Document](docs/PRD.md) | Product vision, target users, procurement workflow, scope, and business requirements |
| [Database Design](docs/DATABASE_DESIGN.md) | Logical database architecture, entity relationships, integrity principles, and implementation boundaries |

---

## 9. Installation and Setup

### Prerequisites

- Python 3.15.2
- PostgreSQL
- Git

### 9.1 Clone the Repository

```bash
git clone <repository-url>
cd procureflow
```

### 9.2 Create a Virtual Environment

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 9.3 Install Dependencies

```powershell
python -m pip install -r requirements.txt
```

### 9.4 Configure Environment Variables

Create a `.env` file in the project root directory.

Configure the following variables using your own PostgreSQL credentials:

```env
DB_USER=your_database_user
DB_PASSWORD=your_database_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=procureflow_dev
```

The application loads these values through `python-dotenv`.

Do not commit database passwords or other secrets to Git.

### 9.5 Prepare PostgreSQL

Create the development database and configure a PostgreSQL user with the required database permissions.

The database name must match `DB_NAME` in your local `.env` file.

The automated tests use a separate database named:

```text
procureflow_test
```

This test database must be created before running the test suite.

---

## 10. Running the Application

Start the development server:

```powershell
uvicorn app.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

### Interactive API Documentation

FastAPI provides interactive API documentation at:

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

---

## 11. Running Automated Tests

Run the complete test suite:

```powershell
python -m pytest -q
```

The test suite uses a dedicated PostgreSQL test database rather than the development database.

The test fixtures use transaction isolation and rollback to keep individual tests independent.

### Current Test Coverage

Tests cover:

- Database connectivity.
- Procurement project creation.
- Project listing and pagination.
- Project detail retrieval.
- Project status updates.
- Product item creation.
- Partial product item updates.
- Product item deletion.
- Request validation.
- Missing resource handling.
- Cross-project item access protection.
- Database persistence and transactional behavior.

The current development milestone has reached **56 passing automated tests**.

Run the test command above to verify the current result.

---

## 12. Project Structure

```text
procureflow/
|
|-- app/
|   |-- __init__.py
|   |-- main.py
|   |
|   |-- db/
|   |   |-- __init__.py
|   |   |-- base.py
|   |   `-- database.py
|   |
|   |-- models/
|   |   |-- __init__.py
|   |   |-- procurement_project.py
|   |   `-- procurement_project_item.py
|   |
|   `-- schemas/
|       |-- __init__.py
|       `-- procurement_project.py
|
|-- tests/
|   |-- conftest.py
|   |-- test_database_connection.py
|   |-- test_main.py
|   |-- test_procurement_project_item.py
|   `-- test_schemas.py
|
|-- docs/
|   |-- PRD.md
|   `-- DATABASE_DESIGN.md
|
|-- .gitignore
|-- requirements.txt
`-- README.md
```

---

## 13. Development Roadmap

### Phase 1 — Backend Foundation

- [x] Project structure and dependency setup.
- [x] FastAPI application foundation.
- [x] PostgreSQL connection and SQLAlchemy integration.
- [x] Core procurement project models.
- [x] Procurement project creation.
- [x] Paginated project listing.
- [x] Project detail retrieval.
- [x] Project status updates.
- [x] Product item creation.
- [x] Product item partial updates.
- [x] Product item deletion.
- [x] Automated API and database tests.
- [x] Product requirements document.
- [x] Database design baseline.

### Phase 2 — Supplier Management

- [ ] Supplier master records.
- [ ] Supplier contact management.
- [ ] Supplier and procurement project relationships.
- [ ] Factory and manufacturing facility records.
- [ ] Existing supplier registration and management.

### Phase 3 — Qualification and Evidence

- [ ] Project-specific supplier qualification.
- [ ] Compliance requirements.
- [ ] Evidence document management.
- [ ] Evidence versioning and verification.
- [ ] Factory capability assessments.
- [ ] Sample evaluation and production validation.

### Phase 4 — Commercial Evaluation

- [ ] Supplier quotation management.
- [ ] Commercial comparison.
- [ ] Total Cost of Ownership (TCO) analysis.
- [ ] Supplier selection decisions.
- [ ] Qualified backup supplier management.

### Phase 5 — Procurement Intelligence

- [ ] Supplier risk assessment.
- [ ] Supply chain resilience analysis.
- [ ] AI-assisted document extraction.
- [ ] AI-assisted supplier research.
- [ ] AI-assisted procurement analysis.

### Phase 6 — Frontend and Deployment

- [ ] Frontend application.
- [ ] Authentication and authorization.
- [ ] Docker-based deployment.
- [ ] Production environment configuration.
- [ ] Monitoring and operational improvements.

---

## 14. Project Goals

ProcureFlow is being developed as both a practical procurement software project and a software engineering portfolio project.

The development process emphasizes:

- Realistic business requirements.
- Clear database and API design.
- Data integrity and transaction management.
- Automated testing.
- Incremental development.
- Version-controlled implementation.
- Traceable technical decisions.

The goal is to build a maintainable procurement backend first, then expand it into a broader global procurement intelligence platform.
