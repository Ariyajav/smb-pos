from unittest.mock import patch

from odoo import fields
from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestSetupPaths(TransactionCase):
    """What a new install needs to reach while setting the modules up (docs/self-hosting.md)."""

    def test_vat_codes_menu(self):
        # VAT_FREE, VAT_ZERO and NOT_VAT items need a VAT code, so the list must be reachable.
        menu = self.env.ref("ebarimt_api.menu_product_vat_codes")
        self.assertEqual(menu.parent_id, self.env.ref("ebarimt_api.menu_account_ebarimt_posapi"))
        self.assertEqual(menu.action.res_model, "product.vat.code")

    def test_send_data_cron_covers_every_company(self):
        cron = self.env.ref("ebarimt_api.ir_cron_ebarimt_send_data_day")
        self.assertEqual(cron.code.strip(), "model.run_send_data()")

        other = self.env["res.company"].create({"name": "Second eBarimt Co"})
        past = fields.Datetime.subtract(fields.Datetime.now(), hours=1)
        Posapi = self.env["account.ebarimt.posapi"]
        records = Posapi.create([
            {"name": "Main", "service_url": "http://localhost:7080", "company_id": self.env.company.id,
             "send_interval_unit": "daily", "next_send_date": past},
            {"name": "Second", "service_url": "http://localhost:7080", "company_id": other.id,
             "send_interval_unit": "daily", "next_send_date": past},
        ])
        sent = []

        def fake_send(record):
            sent.append(record.id)
            return True, "sent"

        with patch.object(type(Posapi), "_send_data_one", fake_send):
            cron.ir_actions_server_id.run()
        self.assertEqual(sorted(sent), sorted(records.ids))
