import uuid

from yookassa import Payment
from yookassa.domain.response import PaymentResponse

ACTIVE_PAYMENTS = {}


class BotPayment:

    def __init__(self, price: float, description: str, payment_method="bank_card"):
        self.price = price
        self.description = description
        self.payment_method = payment_method

        self.idempotence_key = None
        self.payment = None
        self.payment_id = None

    def create_payment(self) -> PaymentResponse:
        self.idempotence_key = uuid.uuid4()

        self.payment = Payment.create({
            "amount": {
                "value": str(self.price),
                "currency": "RUB"
            },
            "payment_method_data": {
                "type": self.payment_method
            },
            "confirmation": {
                "type": "redirect",
                "return_url": "https://t.me/+LuqkdqCf51dlOGIy"
            },
            "capture": True,
            "description": self.description
        }, self.idempotence_key)
        self.payment_id = self.payment.id

        return self.payment

    def update_payment_info(self):
        updated_payment: PaymentResponse = Payment.find_one(self.payment_id)
        if updated_payment is not None:
            self.payment = updated_payment
            self.price = updated_payment.amount
            self.description = updated_payment.description
            self.payment_method = updated_payment.payment_method

    def __eq__(self, other):
        if isinstance(other, BotPayment):
            return self.payment_id == other.payment_id
        return False

    @classmethod
    def from_payment_id(cls, payment_id: str):
        payment = cls(0, "")
        payment.payment_id = payment_id
        payment.update_payment_info()
        return payment
