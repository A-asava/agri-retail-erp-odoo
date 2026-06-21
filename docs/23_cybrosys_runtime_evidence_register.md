# Cybrosys Runtime Evidence Register

This document records the exact boundary for the vendored Cybrosys accounting modules.
It exists because the project must be clear about the difference between **runtime availability** and **posting authority**.

## Current status

Cybrosys Full Accounting Kit is vendored and installed in the local Docker/Odoo validation runtime as a Community accounting UI/reporting layer.
It is not the selected agri posting adapter.

The selected agri posting path remains the guarded native `account.move` / `account.move.line` bridge implemented by the first-party accounting modules.

## Runtime evidence that must remain reproducible

| Area | Expected evidence | Status |
| --- | --- | --- |
| Vendor isolation | Cybrosys modules live under `vendor_addons/cybrosys` | Complete |
| Attribution | Original Cybrosys copyright/LGPL headers remain intact | Complete |
| Addon path | `config/odoo.conf` includes `/mnt/vendor-addons/cybrosys` | Complete |
| Docker dependencies | Local Odoo image installs `openpyxl`, `ofxparse`, and `qifparse==0.5` | Complete |
| Runtime installation | `account_check_printing`, `base_account_budget`, and `base_accounting_kit` install in the validation database | Complete |
| Agri dependency boundary | First-party `agri_*` manifests do not depend directly on `base_accounting_kit` | Complete |
| Agri posting authority | Native account.move bridge remains the formal posting path | Complete |
| Security review depth | Separate review required before marking pass | Warning |
| Reporting-depth validation | Separate report-by-report validation required before marking pass | Warning |
| Upgrade validation | Not checked |
| Direct Cybrosys workflow integration | Future milestone only | Warning |


## Vendor path isolation update

Cybrosys modules are intentionally stored under `vendor_addons/cybrosys`, not under `addons/vendor/cybrosys`. This prevents a top-level `vendor` directory inside `/mnt/extra-addons` from shadowing Bootstrap/Odoo Sass imports such as `vendor/rfs` during backend asset compilation. See `docs/25_cybrosys_vendor_asset_path_fix.md` for the remediation details.

## Validation command

Run the runtime boundary check after module update:

```bash
./scripts/check_cybrosys_runtime.sh
```

The script checks:

- Python imports for `openpyxl`, `ofxparse`, and `qifparse` inside the Odoo image.
- Odoo module registry state for `account_check_printing`, `base_account_budget`, and `base_accounting_kit`.
- Absence of direct first-party `agri_*` manifest dependencies on `base_accounting_kit`.

## Interpretation rules

The project may say:

- Cybrosys is vendored, attributed, and locally installed.
- Cybrosys is available as the Community accounting UI/reporting layer.
- Cybrosys runtime availability has been checked in Docker/Odoo.
- Native account.move remains the agri posting engine.

The project must not say:

- Cybrosys is the agri posting adapter.
- Cybrosys has passed full security review.
- Cybrosys reports have all been validated for production use.
- Cybrosys upgrade behavior has been validated.
- First-party agri modules are hard-wired to Cybrosys.

## Reason for the boundary

Accounting UI/reporting availability is useful, but statutory posting must remain deterministic, testable, and directly traceable to first-party posting plans and Odoo's native account.move validation. This is why the project separates third-party accounting-tool availability from posting authority.
