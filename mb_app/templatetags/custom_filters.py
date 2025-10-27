from django import template
register = template.Library()

@register.filter
def sum(value, arg):
    """
    Custom filter to sum up product prices inside an order.
    Example usage: {{ items|sum:"pid.discount_price" }}
    """
    total = 0
    for item in value:
        total += getattr(item, arg.split('.')[0]).discount_price * item.qty
    return total
