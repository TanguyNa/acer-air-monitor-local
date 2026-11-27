from abc import ABC, abstractmethod

class Integration(ABC):
    @abstractmethod
    def publish(self, mac, measurement):
        """Publish a live measurement. Reserved for future connectors."""
