"""Vendor adapters — code that talks to the system under audit."""

from .base import VendorAdapter
from .mock import MockVendor
from .openai_compatible import OpenAICompatibleVendor

__all__ = ["VendorAdapter", "MockVendor", "OpenAICompatibleVendor"]
