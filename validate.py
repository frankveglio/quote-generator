from calculator import calculate_subtotal
from errors import QuoteError
from loader import load_quote


def validate_quote(quote):
    """Check that the values in a Quote make sense; raise QuoteError if not."""
    # Guard clause: an empty list would skip the loop below and pass unnoticed,
    # so it is checked first. raise stops the function, no "else" needed.
    if not quote.line_items:
        raise QuoteError("The quote must contain at least one line item.")

    # enumerate(..., start=1) gives human line numbers: "Line 1", not "Line 0"
    for number, item in enumerate(quote.line_items, start=1):
        if item.quantity <= 0:
            raise QuoteError(f"Line {number}: quantity ({item.quantity}) must be a positive number.")
        # Price 0 is allowed (free items); only negative prices are rejected
        if item.unit_price < 0:
            raise QuoteError(f"Line {number}: unit_price ({item.unit_price}) must not be negative.")

    # Chained comparison: raise when VAT is NOT between 0 and 100
    if not 0 <= quote.vat <= 100:
        raise QuoteError(f"VAT ({quote.vat}) must be between 0 and 100.")

    # The discount is optional, but type and value only make sense together:
    # the two checks give different results when exactly one of them is missing
    if (quote.discount_type is None) != (quote.discount_value is None):
        raise QuoteError("Discount type and discount value must be both present or both absent.")

    # Here both are present or both are None, so checking one is enough
    if quote.discount_type is not None:
        # An unknown type would silently mean "no discount" in the calculator
        if quote.discount_type not in ("percent", "fixed"):
            raise QuoteError(f"Discount type ({quote.discount_type}) must be percent or fixed.")
        # 0 is allowed; only negative values are rejected
        if quote.discount_value < 0:
            raise QuoteError(f"Discount value ({quote.discount_value}) must not be negative.")
        # The upper limit applies to percentages only, not to fixed amounts
        if quote.discount_type == "percent" and quote.discount_value > 100:
            raise QuoteError(f"Discount percentage ({quote.discount_value}) must not exceed 100.")
        # A fixed discount above the subtotal would give a negative total
        subtotal = calculate_subtotal(quote)
        if quote.discount_type == "fixed" and subtotal < quote.discount_value:
            raise QuoteError(f"Discount value ({quote.discount_value}) must not exceed the subtotal ({subtotal}).")


if __name__ == "__main__":
    # Quick manual test: runs only when this file is launched directly
    quote = load_quote("examples/wrong_quote.json")
    validate_quote(quote)