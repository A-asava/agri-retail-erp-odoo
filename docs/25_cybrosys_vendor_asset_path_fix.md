# Cybrosys Vendor Asset Path Fix

This document records a post-v0.19.4 compatibility fix for the Cybrosys accounting add-ons.

## Problem

The Cybrosys modules were originally vendored below:

```text
addons/vendor/cybrosys
```

That made the repository structure convenient, but it introduced an Odoo asset-compilation risk.

When Odoo 18 compiled the backend `web.assets_web` bundle, Bootstrap attempted to resolve its internal Sass import:

```scss
@import "vendor/rfs";
```

Because the mounted add-ons path also contained a top-level `vendor` directory, the Sass compiler attempted to resolve the import through the project add-ons mount, producing a path like:

```text
/mnt/extra-addons/vendor/rfs
```

That file does not exist. The result was a browser-visible backend style error:

```text
A css error occurred, using an old style to render this page
File to import not found or unreadable: /mnt/extra-addons/vendor/rfs
```

The error was not caused by first-party `agri_*` SCSS. The failing compiled bundle included Cybrosys backend assets, but the root cause was the `addons/vendor` path shadowing Bootstrap's expected `vendor/rfs` Sass import resolution.

## Fix

Cybrosys was moved out of the normal first-party add-ons root:

```text
vendor_addons/cybrosys
```

The Odoo configuration was updated from:

```text
/mnt/extra-addons/vendor/cybrosys
```

To:

```text
/mnt/vendor-addons/cybrosys
```

The Docker Compose Odoo service now mounts the Cybrosys add-ons separately:

```yaml
- ./vendor_addons/cybrosys:/mnt/vendor-addons/cybrosys
```

This preserves Cybrosys runtime availability while preventing a top-level `vendor` directory under `/mnt/extra-addons` from interfering with Odoo/Bootstrap Sass imports.

## Boundary preserved

This fix does not change the accounting architecture:

- Cybrosys remains a vendored Community accounting UI/reporting layer.
- Cybrosys remains installed only as a locally validated runtime dependency.
- Cybrosys does not become the agri production posting adapter.
- First-party agri modules still do not depend directly on `base_accounting_kit`.
- The guarded native `account.move` bridge remains the selected agri posting path.

## Validation evidence expected

After applying the fix, the following checks should pass:

```bash
docker compose build odoo
./scripts/update_modules.sh
./scripts/check_cybrosys_runtime.sh
bash scripts/scaffold_check.sh
python3 -m compileall addons/agri_accounting_engine addons/agri_pos
./scripts/test_modules.sh agri_accounting_engine,agri_pos
```

The generated backend CSS asset should no longer contain:

```text
css error
vendor/rfs
File to import
```

A practical check is:

```bash
ASSET_URL=$(docker compose exec -T db psql -U odoo -d agri_retail_erp -At -c "
SELECT url
FROM ir_attachment
WHERE name = 'web.assets_web.css'
ORDER BY id DESC
LIMIT 1;
" | tr -d '[:space:]')

curl -s "http://localhost:8069${ASSET_URL}" | grep -i "css error\|vendor/rfs\|File to import" -n | head -n 20
```

Expected result: no output.
