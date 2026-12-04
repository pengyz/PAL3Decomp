"""兼容层：V5 实现在 tools/asm_diff.py（#398 交付物与 RD 对齐）。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from asm_diff import *  # noqa: F401,F403
from asm_diff import v5_main as main  # noqa: F401

if __name__ == '__main__':
    sys.exit(main())
