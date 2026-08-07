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

See [DEVELOPMENT_PLAN.md](DEVELOPMENT_PLAN.md) for the planned phases and [AI_USAGE_LOG.md](AI_USAGE_LOG.md) for the AI assistance record template.
