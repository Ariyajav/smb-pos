"""The daily sendData cron was created with noupdate=1 and sent only company 1's PosAPI.

New databases get "model.run_send_data()" from ebarimt_data.xml; this brings existing ones in
line, unless someone has already edited the cron's code by hand.
"""
from odoo import SUPERUSER_ID, api


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    cron = env.ref("ebarimt_api.ir_cron_ebarimt_send_data_day", raise_if_not_found=False)
    if cron and (cron.code or "").strip() == "model.run_send_data([1])":
        cron.code = "model.run_send_data()"
