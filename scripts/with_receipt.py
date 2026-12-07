"""Run one command and keep a gzip receipt: with_receipt.py <receipt.json.gz> <input> ... -- <command ...>"""
import sys

import _common  # noqa: F401
from prt import integrity

if __name__ == "__main__":
    split = sys.argv.index("--")
    receipt, inputs, cmd = sys.argv[1], sys.argv[2:split], sys.argv[split + 1:]
    result = integrity.run_with_receipt(cmd, receipt, timeout=3600, inputs=inputs)
    sys.stdout.write(result["stdout"])
    sys.stderr.write(result["stderr"])
    sys.exit(1 if result["timed_out"] else result["returncode"])
