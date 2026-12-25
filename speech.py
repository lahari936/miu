import json
import sys
import time
from pathlib import Path


def run():
    start = time.perf_counter()
    import torch
    import whisper

    torch.set_num_threads(min(torch.get_num_threads(), 6))
    model_name = sys.argv[1]
    if model_name not in ("tiny", "base", "small", "medium"):
        raise ValueError()
    if (
        sys.argv[2] != "download"
        and not (Path.home() / ".cache" / "whisper" / (model_name + ".pt")).exists()
    ):
        raise FileNotFoundError("Install model first")
    if sys.argv[2] != "download":
        import hashlib

        cached = Path.home() / ".cache" / "whisper" / (model_name + ".pt")
        with cached.open("rb") as f:
            if (
                hashlib.file_digest(f, "sha256").hexdigest()
                != whisper._MODELS[model_name].split("/")[-2]
            ):
                raise ValueError("Invalid cached model")
        model = whisper.load_model(str(cached))
    else:
        model = whisper.load_model(model_name)
    print(json.dumps({"ready": time.perf_counter() - start}), flush=True)
    for line in sys.stdin:
        job = json.loads(line)
        start = time.perf_counter()
        cpu = time.process_time()
        try:
            result = model.transcribe(
                job["path"],
                language=job.get("language") or None,
                initial_prompt=job.get("prompt", ""),
                temperature=0,
                fp16=torch.cuda.is_available(),
                condition_on_previous_text=False,
            )
            print(
                json.dumps(
                    {
                        "text": result["text"].strip(),
                        "seconds": time.perf_counter() - start,
                        "cpu_seconds": time.process_time() - cpu,
                    }
                ),
                flush=True,
            )
        except (OSError, RuntimeError, ValueError):
            print('{"error":true}', flush=True)


if __name__ == "__main__":
    run()
