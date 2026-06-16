# Security and Access Control Plan

## Groups

The addon suite defines role groups in `agri_core` and reuses them in dependent modules.

Planned groups:

- Agri User
- Agri Field Agent
- Agri Duka Manager
- Agri Inventory Manager
- Agri Finance Officer
- Agri Operations Manager
- Agri Administrator

## Access principles

- Field agents can create and view farmers in their operational context.
- Duka managers can view duka stock and sales records for their assigned shop.
- Inventory managers can manage stock policies and observations.
- Finance officers can manage mobile payment and credit records.
- Operations managers can view reports across regions.
- Administrators can configure master data.

## Record rules

Record rules will be added after the base models are stable. The first phase uses access groups and model access CSVs. The second phase adds region/duka-scoped record rules.

## Audit principles

- Use `mail.thread` for important operational objects.
- Track status fields and important assignments.
- Avoid tracking noisy fields such as notes unless necessary.
