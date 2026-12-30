"""Copies the newest Pi Self-Learning AI into pc/brain: python pc/update_brain.py <folder of its repo>"""
import io, os, shutil, subprocess, sys, tarfile
here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "brain")
data = subprocess.run(["git", "-C", sys.argv[1], "archive", "HEAD"], check=True, capture_output=True).stdout
shutil.rmtree(here, ignore_errors=True)
tarfile.open(fileobj=io.BytesIO(data)).extractall(here, filter="data")
