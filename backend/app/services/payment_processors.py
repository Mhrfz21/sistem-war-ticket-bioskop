import secrets

from app.interfaces.payment_processor import IPaymentProcessor


class QrisPaymentProcessor(IPaymentProcessor):
    @property
    def method(self) -> str:
        return "qris"

    def create_transaction_reference(self) -> str:
        return f"SIM-QRIS-{secrets.token_hex(8).upper()}"


class BankTransferPaymentProcessor(IPaymentProcessor):
    @property
    def method(self) -> str:
        return "bank_transfer"

    def create_transaction_reference(self) -> str:
        return f"SIM-TRANSFER-{secrets.token_hex(8).upper()}"


class EWalletPaymentProcessor(IPaymentProcessor):
    @property
    def method(self) -> str:
        return "e_wallet"

    def create_transaction_reference(self) -> str:
        return f"SIM-EWALLET-{secrets.token_hex(8).upper()}"


class VirtualAccountPaymentProcessor(IPaymentProcessor):
    @property
    def method(self) -> str:
        return "virtual_account"

    def create_transaction_reference(self) -> str:
        return f"SIM-VA-{secrets.token_hex(8).upper()}"


def build_payment_processors() -> dict[str, IPaymentProcessor]:
    """Composition root: daftarkan implementasi pembayaran yang tersedia."""
    processors: tuple[IPaymentProcessor, ...] = (
        QrisPaymentProcessor(),
        BankTransferPaymentProcessor(),
        EWalletPaymentProcessor(),
        VirtualAccountPaymentProcessor(),
    )
    return {processor.method: processor for processor in processors}
