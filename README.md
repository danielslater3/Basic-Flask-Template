# PCForge

PCForge is a Year 11 QCAA Digital Solutions project for Unit 2: Applications and Data. It is being developed from the teacher-provided Flask lesson template as a service marketplace for custom PC building, upgrading, troubleshooting and repair.

## Technical structure

PCForge will remain a traditional server-rendered website using:

- Python and Flask for routes and business logic;
- Jinja templates for HTML pages;
- SQLite through the teacher-provided `databaseinterface.py`;
- Bootstrap and a small custom stylesheet for the interface.

The project will not use an ORM, external database, JavaScript framework, shopping cart or online payment system.

## Intended roles

- Clients create PC service requests.
- Providers browse open requests and submit applications.
- Administrators view important platform records.

## Proposed workflow

1. A client registers, logs in and creates a service request.
2. A provider logs in, browses open requests and applies.
3. The client reviews the applications and accepts or rejects them.
4. An administrator can view the platform's core records.

The marketplace workflow has not been implemented in Phase 1. This phase only establishes the PCForge identity, preserves the teacher-template structure and records the development plan.

See [DEVELOPMENT_PLAN.md](DEVELOPMENT_PLAN.md) for the planned phases.

## Database

PCForge uses three related SQLite tables:

- `users` stores clients, providers and administrators. They share one table because they have the same core account details; the `permission` field identifies each role.
- `service_requests` stores requests created by clients. One user can create many service requests.
- `applications` stores provider applications. One provider can submit many applications, and one service request can receive many applications.

The foreign keys create three one-to-many relationships: users to service requests, users to applications, and service requests to applications. Budgets and cost estimates use integer cents so floating-point rounding cannot change a money value. A `UNIQUE(requestid, providerid)` constraint prevents a provider from applying to the same request twice.

PCForge is in Third Normal Form because user details are stored only in `users`, request details are stored only in `service_requests`, and provider application details are stored only in `applications`. Foreign keys connect the related records without repeatedly storing client, provider or request information.

To explicitly replace the local database with a clean database:

```bash
python3 database/init_db.py --reset
```

The command creates a local backup before replacing an existing database. Add `--preserve-users` when existing accounts must be copied into the replacement database.
