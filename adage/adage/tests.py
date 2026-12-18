from django.apps import apps
from django.core.exceptions import ImproperlyConfigured
from django.core.management import get_commands
from django.core.management.utils import get_random_secret_key
from django.test import SimpleTestCase
from django.urls import Resolver404, resolve

from .security import runtime_settings
from .urls import router


class SecuritySettingsTests(SimpleTestCase):
    def test_production_defaults(self):
        config = {"allowed_hosts": ["api.example.org"]}
        key = get_random_secret_key()
        self.assertEqual(runtime_settings(config, {"ADAGE_SECRET_KEY": key}),
                         (False, key, config["allowed_hosts"]))
        self.assertEqual(runtime_settings(dict(config, secret_key=key), {})[1], key)
        for changes in ({}, {"secret_key": "placeholder"}, {"debug": "false"},
                        {"secret_key": key, "allowed_hosts": []},
                        {"secret_key": key, "allowed_hosts": ["*"]}):
            with self.subTest(fields=list(changes)), self.assertRaises(ImproperlyConfigured):
                runtime_settings(dict(config, **changes), {})

    def test_dev_key_is_ephemeral(self):
        def dev_key():
            return runtime_settings({"debug": True}, {})[1]
        self.assertNotEqual(dev_key(), dev_key())

    def test_retired_client_is_unregistered(self):
        self.assertFalse(apps.is_installed("tribe_client"))
        self.assertNotIn("pickle_public_genesets", get_commands())

    def test_retired_routes_are_absent(self):
        for suffix in (
            "", "get_settings", "logout", "get_token", "token", "return_user",
            "display_genesets/", "display_geneset_versions/example/",
            "create_geneset", "return_unpickled_genesets",
        ):
            with self.subTest(suffix=suffix), self.assertRaises(Resolver404):
                resolve("/api/v1/tribe_client/" + suffix)

    def test_cors_scope(self):
        origin = "https://adage.greenelab.com"

        def preflight(path, site=origin):
            return self.client.options(path, HTTP_ORIGIN=site,
                                       HTTP_ACCESS_CONTROL_REQUEST_METHOD="POST")

        header = "Access-Control-Allow-Origin"
        for prefix, _, _ in router.registry:
            with self.subTest(prefix=prefix):
                response = preflight(f"/api/v1/{prefix}/")
                self.assertEqual(response[header], origin)
                self.assertNotIn("Access-Control-Allow-Credentials", response)
        self.assertEqual(preflight("/api/v1/")[header], origin)
        self.assertEqual(preflight("/api/v1/gene/1/")[header], origin)
        self.assertNotIn(header, preflight("/api/v1/gene_extra/"))
        self.assertNotIn(header, preflight("/api/v1/gene/", "https://example.org"))
        self.assertNotIn(header, preflight("/admin/"))
        self.assertNotIn(header, preflight("/api/v1/tribe_client/"))
