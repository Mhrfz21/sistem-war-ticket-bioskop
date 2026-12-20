from abc import ABC, abstractmethod


class IPaymentProcessor(ABC):
    """Kontrak untuk strategi metode pembayaran simulasi."""

    @property
    @abstractmethod
    def method(self) -> str:
        """Nama metode pembayaran yang didukung."""
        raise NotImplementedError

    @abstractmethod
    def create_transaction_reference(self) -> str:
        """Membuat referensi transaksi unik."""
        raise NotImplementedError
