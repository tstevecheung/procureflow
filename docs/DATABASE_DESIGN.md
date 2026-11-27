# ProcureFlow — Database Design

**Document:** Database Design Specification
**Version:** 1.0
**Status:** MVP Design Baseline
**Project:** ProcureFlow — AI-Powered Global Procurement Intelligence & Supplier Management Platform

---

## 1. Purpose

This document defines the logical database architecture for the first MVP of ProcureFlow.

It establishes:

- Core entities and their responsibilities.
- Entity relationships and cardinality.
- Primary keys and foreign key principles.
- Data integrity constraints.
- Versioning and historical record strategies.
- Transaction and audit requirements.
- MVP implementation boundaries.

This document serves as the foundation for PostgreSQL implementation and SQLAlchemy ORM models.

The database design is based on the initial industry focus of industrial packaging procurement, while allowing future expansion into other industries.

## 2. Database Design Principles

### 2.1 Data Integrity First

Business-critical data must be protected at multiple layers:

- API validation.
- Backend business rules.
- Database constraints.
- Database transactions.

### 2.2 Shared Master Data, Independent Project Evaluation

Supplier and factory information can be reused across procurement projects.

However, supplier qualification, factory assessment, evidence applicability, and product validation must be evaluated independently for each relevant project and product specification.

### 2.3 Current State and Historical Records

Current status fields support efficient queries.

Historical records preserve previous assessments, decisions, status changes, and audit evidence.

Historical business records must not be overwritten merely to update current status.

### 2.4 Versioned Business Evidence

Important documents and business requirements must support versioning.

Examples include:

- Product specifications.
- Compliance requirements.
- Evidence documents.
- Supplier quotations.
- Qualification rules.

Assessments must reference the exact versions used when decisions were made.

### 2.5 Human-Controlled Decisions

AI may assist with research, document extraction, comparison, and risk identification.

AI must not independently approve compliance requirements, verify evidence, or make final supplier qualification and selection decisions.

---

## 3. Core Entity Architecture

The following logical entities define the principal MVP data domains.

### 3.1 Procurement Projects and Items

| Entity | Responsibility |
|---|---|
| `procurement_projects` | Procurement project master records |
| `procurement_project_items` | Individual products and procurement requirements |
| `project_item_specification_versions` | Versioned product specifications |
| `project_status_history` | Project status change history |

Relationships:

- One procurement project has many project items.
- Each project item belongs to one procurement project.
- Each project item can have multiple specification versions.

A project may contain multiple products, such as HDPE bottles, bottle caps, cartons, and labels.

Product-specific specifications, quantities, and units of measure belong to project items rather than being duplicated as fixed columns in the project table.

### 3.2 Supplier and Factory Management

| Entity | Responsibility |
|---|---|
| `suppliers` | Supplier legal and commercial entities |
| `supplier_contacts` | Basic supplier contact information |
| `supplier_facilities` | Manufacturing facilities |
| `factory_capability_assessments` | General factory capability assessments |
| `project_item_factory_assessments` | Project and product-specific factory assessments |

Relationships:

- One supplier may operate multiple factories.
- One factory belongs to one supplier.
- A factory can have multiple capability assessment records.
- Factory assessments for a specific procurement item are independent of general factory capability assessments.

Supplier qualification does not automatically qualify every factory operated by that supplier.

### 3.3 Project Item and Supplier Relationships

| Entity | Responsibility |
|---|---|
| `project_item_suppliers` | Connects suppliers to procurement items |
| `project_item_supplier_facilities` | Connects participating factories to item-supplier relationships |
| `project_item_supplier_qualifications` | Current qualification results |
| `qualification_history` | Historical qualification assessments and changes |

Key relationship:

`procurement_project_items` ↔ `suppliers`

This is a many-to-many relationship implemented through `project_item_suppliers`.

A supplier can participate in multiple procurement items, and each procurement item can have multiple candidate suppliers.

A supplier's qualification must be evaluated independently for each relevant procurement item.

### 3.4 Evidence and Compliance Management

| Entity | Responsibility |
|---|---|
| `evidence_types` | Controlled evidence categories |
| `compliance_evidence` | Logical evidence records |
| `evidence_versions` | Immutable uploaded document versions |
| `evidence_verification_records` | Evidence verification history |
| `evidence_supplier_links` | Evidence-to-supplier relationships |
| `evidence_facility_links` | Evidence-to-factory relationships |
| `evidence_material_links` | Evidence-to-material relationships |
| `evidence_material_batch_links` | Evidence-to-material-batch relationships |

Evidence records and evidence versions have separate responsibilities.

A single evidence version may relate to multiple subjects, with an independently recorded scope for each relationship.

Evidence verification, requirement applicability, and supplier qualification are separate processes.

### 3.5 Compliance Requirements and Assessments

| Entity | Responsibility |
|---|---|
| `project_compliance_requirements` | Project-level compliance requirements |
| `project_item_compliance_requirements` | Product-specific compliance requirements |
| `project_item_requirement_links` | Links shared project requirements to project items |
| `requirement_versions` | Versioned requirement definitions |
| `project_item_evidence_assessments` | Evidence assessment against specific requirements |
| `assessment_evidence_links` | Evidence versions supporting an assessment |
| `assessment_evidence_reviews` | Independent reviews of linked evidence |

Every formal assessment must reference the relevant requirement version and evidence version.

Unapproved requirement versions cannot serve as the basis for formal qualification decisions.

### 3.6 Sample, Production and Quality Management

| Entity | Responsibility |
|---|---|
| `sample_evaluations` | Sample submission and testing history |
| `production_validations` | Pilot production and production validation |
| `supplier_performance_records` | Supplier quality and delivery performance |
| `supplier_corrective_actions` | Corrective actions and follow-up |

Sample approval does not automatically mean production has been validated.

Quality performance issues may trigger reassessment, but must not erase previous qualification decisions.

### 3.7 Commercial Evaluation and Supplier Selection

| Entity | Responsibility |
|---|---|
| `supplier_quotations` | Original supplier quotation records and versions |
| `commercial_evaluations` | Comparison of comparable quotations |
| `supplier_selection_decisions` | Primary, backup and non-selected decisions |

Supplier quotations must preserve relevant commercial conditions, including:

- Product specification.
- Quantity.
- Currency.
- MOQ.
- Lead time.
- Payment terms.
- Incoterms.
- Quotation validity.

Commercial evaluations must reference the specific quotation versions being compared.

Qualification and selection are independent decisions.

A qualified supplier is not automatically selected.

### 3.8 Materials and Material Batches

| Entity | Responsibility |
|---|---|
| `materials` | Basic material master records |
| `material_batches` | Basic material batch records |

One material can have multiple batches.

The MVP supports basic material and batch traceability. Advanced batch genealogy, splitting, merging, and allocation are deferred.

---

## 4. Entity Relationship Summary

The principal relationships are:

| Parent | Child | Relationship |
|---|---|---|
| Procurement Project | Project Items | One-to-Many |
| Project Item | Project Item Suppliers | One-to-Many |
| Supplier | Project Item Suppliers | One-to-Many |
| Supplier | Supplier Facilities | One-to-Many |
| Supplier Facility | Factory Assessments | One-to-Many |
| Project Item Supplier | Qualifications | One-to-Many |
| Project Item Supplier | Participating Facilities | One-to-Many |
| Compliance Evidence | Evidence Versions | One-to-Many |
| Evidence Version | Verification Records | One-to-Many |
| Material | Material Batches | One-to-Many |
| Supplier | Quotations | One-to-Many |

Many-to-many relationships must use explicit association tables.

Association tables must contain appropriate foreign keys and uniqueness constraints.

---

## 5. Database Integrity Constraints

### 5.1 Primary Keys

Every principal entity must have a stable primary key.

Primary keys must not depend on editable business names or descriptions.

### 5.2 Foreign Keys

Foreign keys must enforce valid entity relationships.

Important business records must not be orphaned through accidental deletion.

### 5.3 Unique Constraints

Examples:

- `UNIQUE(project_item_id, supplier_id)` on `project_item_suppliers`.
- `UNIQUE(project_id, item_code)` on project items, where item codes are provided.
- Unique document version numbering within the relevant evidence record.

### 5.4 Check Constraints

Examples:

- Procurement quantities must be positive when present.
- Monetary amounts must follow appropriate numeric constraints.
- Other measurable values must respect their applicable business rules.

### 5.5 NOT NULL Constraints

Mandatory fields must use database-level `NOT NULL`.

Fields that are legitimately unknown during Draft must be allowed to remain NULL.

Required information must be checked before the relevant business status transition.

### 5.6 Deletion Policy

Important business records must not be casually physically deleted.

- Use restrictive foreign key deletion policies for historical business records.
- Support supplier deactivation rather than deleting historical supplier records.
- Preserve evidence and assessment history.
- Implement controlled retention and deletion procedures separately where legally required.

---

## 6. Versioning Strategy

Versioned records must preserve their historical content.

The following distinctions must remain explicit:

- Current Version ≠ Latest Version.
- Latest Version ≠ Approved Version.
- Verified ≠ Valid.
- Valid ≠ Applicable.
- Applicable ≠ Accepted.

Assessments must reference exact versions rather than dynamically inheriting the newest version.

Previously approved assessments must retain their original evaluation basis.

New versions may trigger reassessment tasks for affected procurement items.

---

## 7. Current State and Historical Records

Current state records support efficient operational queries.

Historical records preserve the sequence of business events.

Examples include:

- Project status history.
- Qualification history.
- Evidence verification history.
- Sample evaluation history.
- Production validation history.
- Supplier selection decision history.
- Audit logs.

Historical records must not be silently overwritten.

Audit logs and business-specific history records have different responsibilities:

- Business history explains what happened in a specific business process.
- Audit logs record who changed system data, when, and what changed.

---

## 8. Transaction Integrity

Related database operations must use transactions when they represent one logical business operation.

For example, creating a supplier quotation and its required quotation details must be atomic.

If a critical operation fails, the transaction must roll back.

Current status updates and their corresponding history records must also be transactionally consistent.

External services and independent systems require additional reliable event-handling strategies.

---

## 9. Qualification and Decision Principles

The database architecture must support the following rules:

1. Mandatory qualification gates precede commercial scoring.
2. Compliance and quality failures cannot be compensated for by lower prices.
3. Evidence authenticity does not automatically establish applicability.
4. Factory capability does not automatically establish project-specific qualification.
5. Sample approval does not establish production validation.
6. Supplier qualification does not automatically establish supplier selection.
7. AI-generated recommendations require appropriate human review and approval.

---

## 10. MVP Implementation Scope

### Core MVP

- Procurement Projects and Items.
- Supplier Management.
- Supplier Qualification.
- Evidence Management, Versioning and Verification.
- Factory Capability Assessment.
- Sample Evaluation.
- Production Validation.
- Supplier Quotations.
- Supplier Selection Decisions.
- Supplier Performance Monitoring.
- Audit Trail.

### Simplified MVP

- Basic Supplier Contacts.
- Product Category Dictionary.
- Basic Materials and Material Batches.
- Manual Supplier Discovery and Import.
- Basic TCO and Currency Conversion.
- Manual Supplier Risk Assessment.
- Manually Defined and Approved Regulatory Requirements.
- Basic Supply Chain Resilience.
- In-app Notifications and Reminders.

### Future Development

- AI Document Extraction.
- AI Supplier Discovery.
- AI Regulatory Research.
- Global Regulatory Monitoring.
- Advanced TCO Automation.
- Predictive Supplier Risk.
- Supply Chain Network Simulation.
- Advanced AI Supplier Recommendations.

### Out of Scope

- Supplier Marketplace.
- Full ERP and Accounting.
- Complete Purchase Order and Payment Automation.
- Full Inventory and Production Management.
- Autonomous AI Supplier Qualification or Selection.

---

## 11. Implementation Strategy

Database implementation will proceed incrementally:

1. PostgreSQL setup.
2. SQLAlchemy model foundation.
3. Core entity models and relationships.
4. Database connection and session management.
5. Database migrations.
6. Database constraints and indexes.
7. Repository and service layer integration.
8. Database integration tests.
9. API integration with persistent data.

Not every logical entity must be implemented in the first coding iteration.

Implementation priority must follow actual MVP dependencies and maintainable delivery milestones.

---

## 12. Design Status and Change Management

This document establishes the first MVP logical database design baseline.

It does not imply that every listed entity, field, or advanced workflow has already been implemented.

Changes to the database design must be documented and reviewed before implementation.

Schema changes must include appropriate migrations and tests.

The design may evolve based on real procurement scenarios, user feedback, and technical validation.

**End of Document.**