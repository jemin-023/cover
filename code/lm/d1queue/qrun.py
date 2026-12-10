"""qrun.py - run a GPT-2 runner script with fedlora.RES pointed at the queue result dir $QRES (no frozen file edited).
  python code/lm/d1queue/qrun.py <script.py> <args...>"""
import os
import runpy
import sys

LM = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, LM)
import fedlora as FL  # noqa: E402

FL.RES = os.path.abspath(os.environ["QRES"])
os.makedirs(FL.RES, exist_ok=True)
target = sys.argv[1]
sys.argv = [target] + sys.argv[2:]
runpy.run_path(target, run_name="__main__")
