"""만든 묶음의 지문을 대조한다: python -m tools.publish.homepage [사이트 폴더]"""
import pathlib
import sys

from tools.publish.homepage import pack

told, found = pack.verify(pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "_site") / "data" / pack.FOLDER)
print("\n".join(told + [f"문제: {where}: {what}" for where, what in found]))
sys.exit(1 if found else 0)
