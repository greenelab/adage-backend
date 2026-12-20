# adage-backend

This repository hosts Python 3.X backend of the web server
[adage.greenelab.com](https://adage.greenelab.com). Some of the code was ported
from the [old-adage-server](https://github.com/greenelab/old-adage-server) repository, 
which was written in Python 2.X and has been deprecated since May, 2020.

The latest frontend code is hosted in
[adage-frontend](https://github.com/greenelab/adage-frontend) 
repository.

## Upgrade and release

Use Python 3.12 and PostgreSQL 16 with pg_trgm. Keep the previous environment
and a tested database backup until the rollout passes. Test on a restored copy
before touching a production database. The application role needs limited data
access. Use a separate migration role to create extensions and apply migrations.

1. In the adage directory create a fresh virtual environment and run
   `python -m pip install -r requirements.txt` and `python -m pip check`.
2. Copy `adage/config_template.yml` to `adage/config.yml`. Set the database,
   exact hosts and permitted browser origins. Replace any old `key` setting
   with a fresh random `secret_key` or supply `ADAGE_SECRET_KEY` via the service
   manager. Generate it using Django's get_random_secret_key in a private
   session. Restrict file access to the deployment and service accounts.
   Rotating the secret invalidates existing signed sessions.
3. Set `debug: true` only for local development with a disposable database.
   Run `python manage.py test` there. Use production settings in staging and
   run `python manage.py check --deploy`,
   `python manage.py migrate --plan`, then apply reviewed migrations and
   collect static files. Review all warnings. W005 and W021 are expected
   during a one-hour HSTS rollout limited to the API host. Subdomain policy
   and preloading need separate approval. CircleCI uses a disposable database.
4. Keep Gunicorn on loopback behind the supplied HTTPS proxy. Only enable
   behind_https_proxy when the proxy replaces the forwarded protocol header.
   Test the Nginx configuration, TLS redirect, browser requests from the allowed
   origin, autocomplete, model selection and batch gene queries before cutover.
   Review proxy and application error logs for sensitive query data.
5. To roll back, restore the previous code, virtual environment and matching
   configuration together. Restore the database snapshot if migrations require it.

The gene POST endpoint accepts JSON with a pk__in string of 1–10,000 comma-separated
positive IDs. Split larger batches. Other browser clients need an explicit CORS
origin. Server-to-server API calls do not use browser CORS.

## Gene sets

The ADAGE browser client loads gene sets directly from
[MyGeneSet](https://mygeneset.info/) by organism taxonomy ID and computes
enrichment locally. This API does not proxy those requests.

The Tribe integration has been removed. Retire any remaining OAuth credentials
and remove the obsolete `tribe_client` and `enable_tribe` settings from the
host configuration. Retire any scheduled `pickle_public_genesets` commands.
Existing clients using those endpoints need to migrate before rollout.
