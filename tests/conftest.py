"""Configuration commune des tests.

aiohttp 3.14 (Home Assistant 2026.11) ajoute à `ClientResponse` un argument
obligatoire, `stream_writer`, qu'aioresponses 0.7.9 (dernière version) ne
passe pas : toute réponse simulée lève un `TypeError`. Pour une réponse dont la
requête est déjà envoyée (`writer=None`, cas d'aioresponses), aiohttp ne s'en
sert que pour lire `output_size` : un objet factice suffit. Sans effet avec un
aiohttp plus ancien. À retirer quand aioresponses le prendra en charge.
"""

from __future__ import annotations

import inspect
from types import SimpleNamespace

import aioresponses.core
from aiohttp import ClientResponse

if "stream_writer" in inspect.signature(ClientResponse.__init__).parameters:

    class _ClientResponse(ClientResponse):
        def __init__(self, *args, **kwargs) -> None:
            kwargs.setdefault("stream_writer", SimpleNamespace(output_size=0))
            super().__init__(*args, **kwargs)

    aioresponses.core.ClientResponse = _ClientResponse
