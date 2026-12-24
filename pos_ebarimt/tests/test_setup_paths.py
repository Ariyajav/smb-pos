from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestSetupPaths(TransactionCase):
    """The admin of a fresh Odoo 19 Community database has the Invoicing and POS admin groups,
    but not account.group_account_user (full accounting). Setup screens must not need it."""

    def test_fresh_admin_sees_product_ebarimt_codes(self):
        admin = self.env.ref("base.user_admin")
        self.assertFalse(admin.has_group("account.group_account_user"))
        arch = self.env["product.template"].with_user(admin).get_view(view_type="form")["arch"]
        self.assertIn('name="buna_classification_id"', arch)
        self.assertIn('name="vat_code_id"', arch)
