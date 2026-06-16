# Debugging Runbook

## Check containers

```bash
docker compose ps
```

## Start database only

```bash
docker compose up -d db
```

## Start Odoo

```bash
docker compose up -d odoo
```

## Watch logs

```bash
docker compose logs -f odoo
```

## Enter Odoo container

```bash
docker compose exec odoo bash
```

## Check Odoo can see custom modules

```bash
./scripts/shell.sh
```

Inside Odoo shell:

```python
env['ir.module.module'].search([('name', '=', 'agri_core')])
```

## Common failure patterns

### Module not visible

Likely causes:

- Wrong `addons_path`.
- Addons not mounted.
- Missing `__manifest__.py`.
- Manifest syntax error.

### Access CSV error

Likely causes:

- Wrong model external ID.
- CSV references a group that is not loaded yet.
- Manifest loads access file before the model exists.

### XML parse error

Likely causes:

- Wrong field name.
- Wrong model name.
- View references action/menu before it is loaded.
- Bad external ID.

### Test not running

Likely causes:

- Test module not imported from `tests/__init__.py`.
- Test file name does not start with `test_`.
- Module was already installed without update command.

## Reset local environment

Only use this if you intentionally want to destroy local dev data.

```bash
docker compose down -v
rm -rf logs
mkdir -p logs
docker compose up -d db
./scripts/init_db.sh
docker compose up -d odoo
```
