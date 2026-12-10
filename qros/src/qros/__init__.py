"""qros - Quantitative Research OS for WorldQuant BRAIN (proof of concept).

Architecture (see CLAUDE.md and docs/ARCHITECTURE.md):
  objective -> policy guard -> hypothesis cards -> typed IR compiler -> allocator
  -> durable broker -> platform port (fake | live) -> ledger -> gate -> diagnose/repair -> learn
"""

__version__ = "0.1.0"
