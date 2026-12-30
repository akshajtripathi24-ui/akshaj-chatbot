"""Trains the helper brain on this computer. It runs in its own Python (the training tools are big, and separate), started
by helper_brain.py: python helper_train.py <facts.json> <folder for the result> <folder for the original model>

It uses the Pi's own trainer (brain/pc_trainer.py). The converter at the end is one fixed version of llama.cpp's, so a change
over there can't break it."""
import json
import os
import sys
import threading
import time
import urllib.request
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))


CONVERTER = "b13842"                                             # the llama.cpp version that this was tested with


def converter(models):
    """llama.cpp's convert_hf_to_gguf.py and what it needs (3 MB), downloaded once."""
    home = os.path.join(models, "converter-" + CONVERTER)
    if not os.path.exists(home):
        path = home + ".zip"
        urllib.request.urlretrieve("https://codeload.github.com/ggml-org/llama.cpp/zip/refs/tags/" + CONVERTER, path)
        with zipfile.ZipFile(path) as z:
            z.extractall(home + ".part", [n for n in z.namelist() if n.split("/", 1)[-1].startswith(("convert_hf_to_gguf.py", "gguf-py/gguf/", "conversion/"))])
        os.remove(path)
        os.replace(home + ".part", home)
    return os.path.join(home, os.listdir(home)[0], "convert_hf_to_gguf.py")


def stop_with_the_app():
    """The app holds the other end of stdin. If it closes, the training stops too."""
    while sys.stdin.buffer.read(1):
        pass
    os._exit(2)


def main(facts, out, models):
    sys.path[:0] = [os.path.join(HERE, "brain"), HERE]
    os.environ.update(HF_HUB_DISABLE_SYMLINKS_WARNING="1", HF_HUB_DISABLE_PROGRESS_BARS="1", HF_HUB_DISABLE_TELEMETRY="1", TOKENIZERS_PARALLELISM="false")
    import words
    words.install(os.path.join(HERE, "brain"))                  # (so it's taught with the same instructions that the exam uses)
    import pc_trainer
    pc_trainer.HERE = models                                     # (the original model is kept here, so updating the app doesn't delete it)

    pc_trainer.converter = lambda: converter(models)
    pc_trainer.train(facts, out, minutes=float(os.environ.get("TRAIN_MINUTES", "120")), epochs=int(os.environ.get("TRAIN_ROUNDS", "8")))


if __name__ == "__main__":
    threading.Thread(target=stop_with_the_app, daemon=True).start()
    try:
        main(*sys.argv[1:4])
    except Exception as e:
        print(json.dumps({"state": "failed", "error": "%s: %s" % (type(e).__name__, str(e)[-300:])}), flush=True)
        sys.stdout.flush()
        os._exit(1)
    os._exit(0)
