from .observers import EmailObserver, OrderObserver, PushObserver, SmsObserver
from .retry import ExponentialBackoffStrategy, FixedDelayStrategy, NoRetryStrategy


class SenderFactory:
    """Повертає готовий Observer зі стратегією за назвою каналу"""

    _channels = {
        "email": (EmailObserver, ExponentialBackoffStrategy),
        "sms": (SmsObserver, NoRetryStrategy),
        "push": (PushObserver, FixedDelayStrategy),
    }

    def create(self, channel: str) -> OrderObserver:
        observer_class, strategy_class = self._channels[channel]
        return observer_class(strategy_class())
