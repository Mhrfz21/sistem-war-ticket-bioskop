from app.interfaces.payment_processor import IPaymentProcessor
from app.services.payment_processors import (
    BankTransferPaymentProcessor,
    EWalletPaymentProcessor,
    QrisPaymentProcessor,
    build_payment_processors,
)


def process_with_contract(processor: IPaymentProcessor) -> tuple[str, str]:
    return processor.method, processor.create_transaction_reference()


def test_payment_processors_follow_same_contract():
    processors = [
        QrisPaymentProcessor(),
        BankTransferPaymentProcessor(),
        EWalletPaymentProcessor(),
    ]

    for processor in processors:
        method, reference = process_with_contract(processor)
        assert method == processor.method
        assert reference.startswith("SIM-")
        assert len(reference) <= 64


def test_payment_processor_methods_are_distinct():
    assert QrisPaymentProcessor().method == "qris"
    assert BankTransferPaymentProcessor().method == "bank_transfer"
    assert EWalletPaymentProcessor().method == "e_wallet"


def test_payment_processor_registry_is_injected_from_composition_root():
    registry = build_payment_processors()
    assert set(registry) == {"qris", "bank_transfer", "e_wallet"}
    assert all(isinstance(processor, IPaymentProcessor) for processor in registry.values())
