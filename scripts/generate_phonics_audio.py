#!/usr/bin/env python3
"""Compatibility entry point for the reviewed human-audio synchronizer."""

from sync_human_phonics_audio import ROOT, sync


if __name__ == "__main__":
    sync(ROOT / "frontend" / "public" / "audio" / "phonics" / "human")
