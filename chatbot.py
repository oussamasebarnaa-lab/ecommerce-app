"""ShopBot — A simple rule-based chatbot for customer support."""

import re


class ShopBot:
    """Rule-based support chatbot for the e-commerce store."""

    def __init__(self):
        self.name = "ShopBot"
        self.rules = [
            (r"(?i)\b(hi|hello|hey|greetings|good morning|good evening)\b", self._greet),
            (r"(?i)\b(bye|goodbye|see you|cya)\b", self._farewell),
            (r"(?i)\b(shipping|delivery|how long|arrive|ship)\b", self._shipping),
            (r"\breturn|refund|money back|cancel order\b", self._returns),
            (r"(?i)\b(payment|pay|credit card|visa|mastercard|paypal)\b", self._payment),
            (r"(?i)\b(track|tracking|order status|where is my)\b", self._tracking),
            (r"(?i)\b(help|support|contact|live agent|human)\b", self._help),
            (r"(?i)\b(product|recommend|suggestion|what should I buy)\b", self._recommend),
            (r"(?i)\b(discount|coupon|promo|sale|offer)\b", self._discount),
            (r"(?i)\b(price|cost|how much)\b", self._price),
        ]
        self.fallback = (
            "I'm not sure I understand. You can ask me about:\n"
            "- Shipping & delivery times\n"
            "- Returns & refunds\n"
            "- Payment methods\n"
            "- Order tracking\n"
            "- Product recommendations\n"
            "- Discounts & promos\n"
            "- Or type 'help' to speak to a human agent."
        )

    def _greet(self, match):
        return "Hello! Welcome to ShopWave. How can I help you today?"

    def _farewell(self, match):
        return "Thank you for visiting ShopWave! Have a great day!"

    def _shipping(self, match):
        return (
            "Standard shipping takes 3-7 business days. Express shipping "
            "(next-day) is available for an extra $9.99. "
            "Free shipping on orders over $50!"
        )

    def _returns(self, match):
        return (
            "You can return any item within 30 days of delivery. "
            "Items must be unused and in original packaging. "
            "Refunds are processed within 5-7 business days after we receive the return."
        )

    def _payment(self, match):
        return (
            "We accept Visa, Mastercard, American Express, PayPal, "
            "and Apple Pay. All transactions are encrypted and secure."
        )

    def _tracking(self, match):
        return (
            "You can track your order by contacting us with your order number. "
            "Tracking numbers are sent via email once the order ships."
        )

    def _help(self, match):
        return (
            "For urgent issues, please contact our support team at "
            "support@shopwave.com or call +1-800-SHOPWAVE. "
            "We're available 24/7."
        )

    def _recommend(self, match):
        return (
            "Our best sellers right now are the Wireless Headphones ($79.99) "
            "and the Mechanical Keyboard ($129.99). If you're into fashion, "
            "check out our Running Shoes or Cotton T-Shirts!"
        )

    def _discount(self, match):
        return (
            "Sign up for our newsletter and get 10% off your first order! "
            "Check the homepage for current seasonal promotions."
        )

    def _price(self, match):
        return (
            "All prices are listed on the product page and include VAT. "
            "We also price-match within 14 days of purchase!"
        )

    def respond(self, message):
        """Process a user message and return a bot response."""
        for pattern, handler in self.rules:
            m = re.search(pattern, message)
            if m:
                return handler(m)
        return self.fallback
