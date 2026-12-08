from fpdf import FPDF

from calculator import calculate_discount, calculate_subtotal, calculate_vat, total_amount
from loader import load_quote


def create_pdf(quote, quote_number, totals, file_path):
    """Create the quote PDF and save it to file_path.

    totals is a dict with "subtotal", "discount", "vat", "total" and, only if
    the quote asks for a conversion, "total_converted".
    """
    document = FPDF()
    document.core_fonts_encoding = "windows-1252"
    document.add_page()
    document.set_font("Helvetica", size=12)

    client = quote.client
    lines = [
        f"Quote number: {quote_number}",
        # strftime is the opposite of strptime: from date to string
        f"Date: {quote.issue_date.strftime('%d-%m-%Y')}",
        f"Client: {client.name} {client.surname}",
        f"Address: {client.address}",
        f"Fiscal code: {client.fiscal_code}",
    ]

    for line in lines:
        # After each cell, go back to the left margin and move to the next row
        document.cell(text=line, new_x="LMARGIN", new_y="NEXT")

    # Vertical space between the header and the table
    document.ln(10)

    # col_widths are proportions; numbers read better aligned to the right
    with document.table(
        col_widths=(50, 20, 30),
        text_align=("LEFT", "RIGHT", "RIGHT"),
    ) as table:
        # The first row is treated as the heading
        header = table.row()
        header.cell("Description")
        header.cell("Quantity")
        header.cell(f"Unit price ({quote.currency})")

        for item in quote.line_items:
            row = table.row()
            row.cell(item.description)
            # cell() wants text, so Decimal values are converted with str()
            row.cell(str(item.quantity))
            row.cell(str(item.unit_price))

    document.ln(10)

    total_lines = [
        f"Subtotal: {totals['subtotal']} {quote.currency}",
        f"Discount: {totals['discount']} {quote.currency}",
        f"VAT ({quote.vat}%): {totals['vat']} {quote.currency}",
        f"Total: {totals['total']} {quote.currency}",
    ]
    if quote.convert_currency is not None:
        total_lines.append(
            f"Total converted: {totals['total_converted']} {quote.convert_currency}"
        )

    for line in total_lines:
        # Width 0 reaches the right margin, so align="R" pushes the text there
        document.cell(0, text=line, align="R", new_x="LMARGIN", new_y="NEXT")

    document.output(file_path)


if __name__ == "__main__":
    # Quick manual test with a fake number, so the real counter is not used
    quote = load_quote("examples/quote.json")
    subtotal = calculate_subtotal(quote)
    discount = calculate_discount(quote, subtotal)
    vat = calculate_vat(quote, subtotal, discount)
    totals = {
        "subtotal": subtotal,
        "discount": discount,
        "vat": vat,
        "total": total_amount(subtotal, discount, vat),
        # Made-up value: this test does not call the API
        "total_converted": "000.00",
    }
    create_pdf(quote, "2026-000", totals, "prova.pdf")
