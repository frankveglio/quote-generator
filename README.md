# Quote Generator

A small command-line tool, written in Python, that turns a JSON file into a PDF quote. It calculates subtotal, discount, VAT and total, gives each quote a progressive number and can convert the total to another currency.

It is a Python learning project, aimed at the needs of freelancers and small business owners.

> **Not a fiscal document.** The PDF is a quote, not an invoice. This tool does not handle Italian electronic invoicing (XML / SDI) or any other fiscal requirement.

## Requirements

- Python 3.12 (developed with 3.12.5)
- Git
- A free API key from [ExchangeRate-API](https://www.exchangerate-api.com/), needed only for currency conversion

## Installation

Follow the block for your system.

### Windows (PowerShell)

```powershell
git clone https://github.com/frankveglio/quote-generator.git
cd quote-generator
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If PowerShell refuses to run the activation script, allow scripts for the current window only, then activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
```

### Linux

On Ubuntu or Debian, first install Git and the `venv` module:

```bash
sudo apt update
sudo apt install git python3-venv
```

Check your version with `python3 --version`, then:

```bash
git clone https://github.com/frankveglio/quote-generator.git
cd quote-generator
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

### API key

Create a file named `.env` in the project folder, with this line:

```
EXCHANGE_API_KEY=your_api_key_here
```

On Linux you can create it with `nano .env` (save with Ctrl+O and Enter, exit with Ctrl+X).

The `.env` file is ignored by Git. Never commit your key.

## Usage

With the virtual environment active:

```
python main.py examples/quote.json
```

The tool prints the totals and saves the PDF as `quote_<year>-<number>.pdf` in the folder you run the command from.

Example output (the number and the converted total will differ):

```
Subtotal: 710.00 EUR
Discount: 71.00 EUR
VAT: 140.58 EUR
Total: 779.58 EUR
Total converted: <amount> USD
Quote number: 2026-001
PDF saved to: quote_2026-001.pdf
```

## Input file

Copy [examples/quote.json](examples/quote.json) and edit it.

| Field | Required | Description |
|---|---|---|
| `client` | yes | `name`, `surname`, `address`, `fiscal_code` |
| `line_items` | yes | List of items, each with `description`, `quantity`, `unit_price` |
| `vat` | yes | VAT percentage, from 0 to 100 |
| `issue_date` | yes | Date as `DD-MM-YYYY` |
| `currency` | no | Currency of the prices (default `EUR`) |
| `convert_currency` | no | Currency to convert the total to, e.g. `USD` |
| `discount_type` | no | `percent` or `fixed` |
| `discount_value` | no | Required if `discount_type` is set, and vice versa |

Write numbers as strings (`"40.00"`, not `40.00`), so that amounts stay exact.

The discount is applied before VAT. Amounts are rounded to 2 decimals, with halves rounded up.

## Errors

Invalid values and API problems (missing or wrong key, unknown currency, no connection) produce a readable message. To see an example:

```
python main.py examples/wrong_quote.json
```

## Numbering

The last number used is stored in `state.json`, in the project folder. It is created on the first run and the count restarts every year. Deleting it restarts the numbering from 001, which can overwrite earlier PDFs.

## Known limitations

- A missing field, a non-numeric value or a date in the wrong format shows a Python traceback instead of a readable message.
- The PDF only supports characters of the `windows-1252` encoding: for example `ł`, `č` and non-Latin alphabets do not work.
- If creating the PDF fails, a traceback is shown and the quote number is already used up.
- A corrupted `state.json` stops the program with an error.
- The client is identified by fiscal code only: VAT numbers are not supported.
- All data must be typed by hand into the JSON file.

## License

MIT, see [LICENSE](LICENSE).
