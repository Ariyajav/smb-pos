# Running smb-pos on your own Odoo 19

This guide sets up the eBarimt modules from this repository on a server you control, configures them, and covers daily use. Mongolian version: [self-hosting.mn.md](self-hosting.mn.md).

The modules issue Mongolian eBarimt (VAT) receipts through PosAPI 3.x when a Point of Sale order is paid, and print the bill id (ДДТД), lottery number and QR code on the receipt.

## 1. What you need

- **A server or PC** running Linux (Ubuntu 24.04 is tested) with 2 GB of RAM or more and 10 GB of free disk. A shop PC works; the till's browser can then use `http://localhost:8069` and keep selling when the internet is down.
- **Docker** with the Compose plugin (`docker compose version` should print a version). The other route, an existing Odoo 19, is in section 3.
- **A company registered with eBarimt**, with its TIN (ТТД).
- **A PosAPI 3.x connection**, one of:
  - **Your own PosAPI**, installed and activated as described in ITC's developer documentation ([developer.itc.gov.mn](https://developer.itc.gov.mn)). It listens on port 7080. No API key.
  - **A PosAPI gateway** run by an operator, which gives you a URL and an API key (`pgw_...`). The URL must be `https://`, or plain `http://` to a LAN or Tailscale IP address.

## 2. Install with Docker (recommended)

```bash
git clone https://github.com/Ariyajav/smb-pos.git
cd smb-pos/deploy
./setup.sh            # writes .env and odoo.conf with random passwords; prints the master password
docker compose up -d  # starts PostgreSQL 16 and Odoo 19
```

Create your database with the modules installed. Pick your own database name and admin password:

```bash
docker compose stop odoo
docker compose run --rm odoo odoo -d shop -i pos_ebarimt --without-demo=all \
  --load-language=mn_MN --stop-after-init
docker compose start odoo
```

Open `http://localhost:8069/web/login?db=shop` and sign in as `admin` with password `admin`. **Change that password straight away** (avatar menu > Preferences > Change password).

Then:

- In `deploy/odoo.conf`, set `list_db = False` and run `docker compose restart odoo`, so the database manager is hidden.
- For tills on the shop's LAN, set `ODOO_BIND=0.0.0.0` in `deploy/.env` and run `docker compose up -d`. Tills then open `http://<server LAN IP>:8069/pos/ui`.
- To open Odoo to the internet, put an HTTPS reverse proxy (Caddy or nginx) in front of port 8069 and set `proxy_mode = True` in `odoo.conf`. Never publish plain http to the internet.

Optional modules, installed the same way with `-i`: `egrow_theme` (colors), `pos_offering` (offerings for monasteries). Install `ebarimt_demo` only on a separate test database: it renames the company.

## 3. Install on an existing Odoo 19

1. Copy the modules into a folder on Odoo's `addons_path`, for example `git clone https://github.com/Ariyajav/smb-pos.git /opt/src/smb-pos` and add `/opt/src/smb-pos` to `addons_path` in your Odoo config.
2. Make sure Odoo's Python has `qrcode`, `Pillow` and `requests` (Odoo's own `requirements.txt` includes them): `pip install qrcode`.
3. Restart Odoo. In **Apps**, choose **Update Apps List**, search for "eBarimt" and install **POS eBarimt Integration** (`pos_ebarimt`). It installs `ebarimt_api` with it.

## 4. Set it up (once)

Do these steps as the administrator, in this order. Menu names are given in English and in the Mongolian interface.

1. **Company.** Settings > Users & Companies > Companies > your company (Тохиргоо > Хэрэглэгчид болон компаниуд > Компаниуд).
   - Country: Mongolia. Currency: MNT.
   - **Tax ID** (Татварын дугаар): the company's TIN (11 or 14 digits). This is the merchant TIN sent with every receipt, unless the company's contact has a **VAT Tin No**.
   - Tab **ebarimt Setting**: **Parent Merchant TIN** only if your PosAPI is registered to a parent company; **Ebarimt pos number** (posNo) if your PosAPI gave you one; **Not a VAT payer** if the company is not registered for VAT.
2. **PosAPI connection.** Invoicing > Configuration > eBarimt > eBarimt PosAPI (Нэхэмжлэл > Тохиргоо > иБаримт PosAPI). Create a record for the company.
   - **Service URL**: your own PosAPI, for example `http://host.docker.internal:7080` (PosAPI on the same server as the Docker install) or `http://192.168.1.20:7080`; or the gateway URL you were given.
   - **Gateway API Key**: only for a gateway. Leave it empty for your own PosAPI.
   - **Call Interval for Send Data**: Hourly is a good default.
   - Save, then press **Run Check**. The Last Message tab shows PosAPI's answer.
3. **Taxes.** Invoicing > Configuration > Taxes (Нэхэмжлэл > Тохиргоо > Татвар). On each sales tax used in the POS:
   - VAT 10% (НӨАТ): tick **Will data be sent to eBarimt PosAPI?** and set **eBarimt Tax Type** to Normal VAT. Use VAT Free or VAT Zero % for exempt and zero-rated taxes.
   - City tax (НХАТ): tick **Is This City Tax?**. PosAPI accepts only 2%.
   - Taxes must be included in the price.
4. **VAT codes.** Invoicing > Configuration > eBarimt > Vat Codes (НӨАТ кодууд). Add the eBarimt codes (3 to 10 digits) for exempt, zero-rated and non-VAT goods. PosAPI refuses those items without a code.
5. **Product classification (БҮНА).** Invoicing > Configuration > БҮНА Classifications > БҮНА код татах. Enter the classification codes your goods fall under, separated by commas, and press **Татах**. The codes and everything under them load from eBarimt.
6. **Products.** On each product sold in the POS:
   - tab **БҮНА ангилал**: choose its 7-digit classification;
   - tab **eBarimt**: choose its VAT code, needed only for VAT free, VAT 0% and non-VAT products;
   - Sales taxes: the VAT (and city tax) set up in step 3.
7. **District codes.** Invoicing > Configuration > District Code (Дүүргийн код): press **New**, then **Send Request**. The list of districts loads from eBarimt.
8. **Point of Sale.** Point of Sale > Configuration > Point of Sales, open each POS (Борлуулалтын цэг):
   - **Send eBarimt**: on.
   - **Branch Code**: the district of this shop. If it is empty, the company's district code applies, then the system parameter `ebarimt.default_district_code`, then 2426.
   - **eBarimt Branch No**: your branch number at eBarimt, 4 digits. Empty sends the POS's own number.
   - **Receipt Paper Width**: 80 mm or 58 mm, to match the receipt printer.
9. **Payment methods.** Point of Sale > Configuration > Payment Methods. Set **eBarimt Payment Code** on card methods to Payment card. Empty means Cash for cash methods and Bank transfer for the rest.
10. **Company customers.** On a company contact, type its 7-digit registry number or its TIN in **Tax ID**. Its TIN (**VAT Tin No**) and name load from eBarimt, and the cashier can then choose it for company (B2B) receipts.

Make one test sale before opening the shop (section 5), and check it under Point of Sale > Reporting > eBarimt Bills.

## 5. Daily use

- **Selling.** On Payment, an eBarimt window opens. *Individual* (Хувь хүн) prints straight away with the lottery number and QR code. *Company* (Байгууллага) asks for the buyer's TIN or registry number; it is preselected when the customer is a company contact.
- **No internet or PosAPI down.** The sale is saved. Unsent bills are retried every 5 minutes and get their bill when the connection is back.
- **Refunds.** Refund the order in the POS. A full refund voids the original bill; a partial refund issues a replacement bill for what the customer keeps.
- **Reprint.** Open the order in the POS order list and print it again.
- **Send now.** The POS menu has **eBarimt илгээх**, which asks PosAPI to send its stored bills to eBarimt and shows the last sent date.

## 6. Checking and fixing bills

- **Point of Sale > Reporting > eBarimt Bills** lists every bill with its ДДТД, amounts and state.
- An order whose bill is **Needs attention** has data PosAPI refused, usually a missing VAT code or a wrong customer TIN. Fix the product or customer, then press **Resend eBarimt** on the order.
- **Return eBarimt** on an order voids its bill.
- The PosAPI record's **Last Message** tab shows the last answer from PosAPI.

## 7. Updating and backups

Update when new code is on `main`:

```bash
cd smb-pos && git pull
cd deploy
docker compose stop odoo
docker compose run --rm odoo odoo -d shop -u ebarimt_api,pos_ebarimt --stop-after-init
docker compose start odoo
```

Then reload the POS in each till's browser with Ctrl+Shift+R.

Back up the database and the filestore, for example every night:

```bash
cd smb-pos/deploy
docker compose exec -T db pg_dump -U odoo -Fc shop > shop-$(date +%F).dump
docker compose exec -T odoo tar czf - -C /var/lib/odoo filestore/shop > filestore-$(date +%F).tgz
```

Copy the backups off the machine.

## 8. Troubleshooting

| What you see | Cause and fix |
| --- | --- |
| Run Check: "Couldn't connect to PosAPI service" | Odoo can't reach the Service URL. From the server, `curl <Service URL>/rest/info`. In Docker, `localhost` is the Odoo container itself: use `host.docker.internal` or the LAN IP. |
| "The PosAPI Service URL must use https when a Gateway API Key is set" | With a key, use `https://`, or `http://` to a LAN or Tailscale IP address (not a host name). |
| Bill state Needs attention, "taxProductCode" | The product is VAT free, VAT 0% or non-VAT and has no VAT code (section 4, steps 4 and 6). |
| PosAPI refuses a company receipt | The buyer's TIN is wrong. Type the 7-digit registry number or the 11- to 14-digit TIN. |
| No БҮНА or eBarimt tab on products | The user needs the Invoicing administrator or Point of Sale administrator role. |
| POS shows old screens after an update | Reload the till's browser with Ctrl+Shift+R. |
