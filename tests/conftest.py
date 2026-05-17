"""Pytest configuration — add the project root to sys.path so tests can import
broken_mcp_server from the repository root.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
