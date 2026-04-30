from __future__ import annotations

import logging
from abc import ABC, abstractmethod


class Observer(ABC):
    @abstractmethod
    def update(self, event_name: str, payload: dict) -> None:
        raise NotImplementedError


class Subject:
    def __init__(self) -> None:
        self._observers: list[Observer] = []

    def attach(self, observer: Observer) -> None:
        self._observers.append(observer)

    def detach(self, observer: Observer) -> None:
        self._observers.remove(observer)

    def notify(self, event_name: str, payload: dict) -> None:
        for observer in self._observers:
            observer.update(event_name, payload)


class ConsoleLoggerObserver(Observer):
    def update(self, event_name: str, payload: dict) -> None:
        print(f"[EVENT] {event_name}: {payload}")


class FileAuditObserver(Observer):
    def __init__(self, logger: logging.Logger) -> None:
        self.logger = logger

    def update(self, event_name: str, payload: dict) -> None:
        self.logger.info(
            "runtime event",
            extra={
                "event": event_name,
                "owner": payload.get("owner"),
                "repo": payload.get("repo"),
                "total_items": payload.get("total_items"),
            },
        )
