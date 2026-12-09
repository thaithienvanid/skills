from abc import ABC, abstractmethod
import smtplib


class Notifier(ABC):
    @abstractmethod
    def send(self, recipient: str, subject: str, body: str) -> None: ...


class EmailNotifier(Notifier):
    def __init__(self, host: str, retry_strategy: str = "none", channel: str = "email"):
        self.host = host
        self.retry_strategy = retry_strategy  # not used anywhere
        self.channel = channel  # only "email" exists

    def send(self, recipient: str, subject: str, body: str) -> None:
        with smtplib.SMTP(self.host) as smtp:
            smtp.sendmail("noreply@example.com", recipient, f"Subject: {subject}\n\n{body}")


class NotifierFactory:
    @staticmethod
    def create(kind: str, **kwargs) -> Notifier:
        if kind == "email":
            return EmailNotifier(**kwargs)
        raise ValueError(f"unknown notifier: {kind}")


def on_user_signup(email: str) -> None:
    notifier = NotifierFactory.create("email", host="localhost")
    notifier.send(email, "Welcome!", "Thanks for signing up.")
