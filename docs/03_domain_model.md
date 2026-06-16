# Domain Model

## Core entities

### Farmer

Represents a farmer/customer in the rural retail network.

Important fields:

- Farmer code.
- Partner record.
- Phone.
- Region/county.
- Farmer group.
- Preferred duka.
- Field agent.
- Status.
- Credit eligibility status.

### Duka / Rural shop

Represents a local shop, stock point, or retail touchpoint.

Important fields:

- Duka code.
- Partner record.
- Region.
- Manager.
- Stock location.
- Active/inactive status.

### Field agent

Represents an agent who supports farmer registration, ordering, collection, and follow-up.

Important fields:

- Agent code.
- User account.
- Region.
- Assigned duka.
- Phone.

### Product

Uses Odoo `product.product` and `product.template` rather than duplicating product catalog logic.

Custom metadata may include:

- Agricultural category.
- Input season.
- Subsidy flag.
- Bundle eligibility.

### Farmer sale order

Uses Odoo `sale.order` extended with farmer operation fields.

Important fields:

- Farmer.
- Duka.
- Field agent.
- Rural sale channel.
- Cash or credit mode.
- Pickup/delivery status.
- Mobile money reference.

### Mobile payment

Captures payment evidence before or alongside accounting reconciliation.

Important fields:

- Provider.
- Reference.
- Amount.
- Farmer.
- Sale order.
- Status.
- Payment date.

### Credit ledger

Captures repayment obligations and outstanding balances.

Important fields:

- Farmer.
- Sale order.
- Debit amount.
- Credit amount.
- Balance.
- Due date.
- Status.

## Design principle

Use Odoo's native Sales, Inventory, Purchase, POS, and Accounting models as the backbone. Custom models should represent rural-retail concepts that Odoo does not provide directly.
