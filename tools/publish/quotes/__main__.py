"""python -m tools.publish.quotes 로 돌릴 때의 시작점."""
import sys

from tools.publish.quotes import main

sys.exit(main(sys.argv[1:]))
