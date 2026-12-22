"""Download a frozen public snapshot. No text, credentials or project data are sent."""
import os

from robustness.common import sha256, write_json
from robustness.tweet import BASE, FILES, REPO, REVISION, verify_base


def fetch():
    if (BASE / "source.json").exists():
        print("Verified local snapshot:", verify_base())
        return
    os.environ.update(HF_HUB_DISABLE_XET="1", HF_HUB_DISABLE_TELEMETRY="1",
                      HF_HUB_DISABLE_IMPLICIT_TOKEN="1", HF_HUB_DOWNLOAD_TIMEOUT="90")
    from huggingface_hub import HfApi, hf_hub_download

    info = HfApi().model_info(REPO, revision=REVISION, files_metadata=True, token=False)
    files = {f.rfilename: f for f in info.siblings}
    if info.sha != REVISION or not set(FILES) <= set(files):
        raise ValueError("Snapshot does not match the requested revision")
    hashes = {}
    for name in FILES:
        print("Downloading", name, flush=True)
        path = hf_hub_download(REPO, name, revision=REVISION, local_dir=BASE, token=False)
        hashes[name] = sha256(path)
        file = files[name]
        if (BASE / name).stat().st_size != file.size:
            raise ValueError("File size mismatch: " + name)
        if name == "pytorch_model.bin" and (not file.lfs or file.lfs.sha256 != hashes[name]):
            raise ValueError("Weights do not match Hugging Face LFS metadata")
    write_json(BASE / "source.json", dict(repo=REPO, revision=REVISION, files=hashes))
    print("Verified TurkishBERTweet:", verify_base())


if __name__ == "__main__":
    fetch()
