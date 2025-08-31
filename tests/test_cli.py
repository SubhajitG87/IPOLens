
from subprocess import Popen, PIPE
import sys, json
from ipolens.cli import run_cli

def test_cli_runs():
    # run with default args programmatically
    run_cli(['--source','all'])
