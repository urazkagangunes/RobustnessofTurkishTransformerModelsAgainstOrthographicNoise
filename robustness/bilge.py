"""Local zero-shot completion scoring for TÜBİTAK BİLGEM's Bilge-9B-base."""
import json
from pathlib import Path

from .common import BILGE_MODEL, LABELS, sha256


SCORING_RULE = "mean_conditional_log_probability"


def completion_prompt(instructions, text):
    return f'{instructions}\n\nMetin: {json.dumps(text, ensure_ascii=False)}\nYanıt:'


def completion_prefix(instructions, text):
    return completion_prompt(instructions, text) + ' {"label": "'


def score_completions(model, prefix_ids, completion_ids, pad_id):
    import torch

    longest = max(map(len, completion_ids))
    input_ids = [prefix_ids + ids + [pad_id] * (longest - len(ids)) for ids in completion_ids]
    mask = [[1] * (len(prefix_ids) + len(ids)) + [0] * (longest - len(ids)) for ids in completion_ids]
    device = model.get_input_embeddings().weight.device
    tokens = torch.tensor(input_ids, device=device)
    attention_mask = torch.tensor(mask, device=device)
    start = len(prefix_ids) - 1

    with torch.inference_mode():
        # Each row has the same prefix and one candidate continuation.
        logits = model(input_ids=tokens, attention_mask=attention_mask, use_cache=False).logits
        scores = []
        for index, ids in enumerate(completion_ids):
            next_token = logits[index, start:start + len(ids)].float().log_softmax(dim=-1)
            targets = tokens[index, start + 1:start + 1 + len(ids)].to(next_token.device)
            scores.append(next_token.gather(1, targets[:, None]).mean().item())
    return dict(zip(LABELS, scores))


def setup_bilge(args, metadata):
    from packaging.version import Version
    from transformers import __version__

    if Version(__version__).major < 5:
        raise ValueError("Bilge-9B-base requires Transformers 5. Install requirements-bilge.txt "
                         "in a separate environment and run the same llm command there.")

    from transformers import AutoConfig, AutoModelForCausalLM, AutoTokenizer

    model_id = metadata["model"]
    directory = Path(model_id)
    from_disk = directory.is_dir()
    kwargs = {"revision": args.revision, "local_files_only": from_disk, "trust_remote_code": False}
    config = AutoConfig.from_pretrained(model_id, **kwargs)
    revision = getattr(config, "_commit_hash", None) or args.revision
    kwargs["revision"] = revision
    metadata.update(hub_revision=revision, transformers=__version__, label_scoring=SCORING_RULE,
                    completion_template="bilge-plain-completion-v1", source_model=BILGE_MODEL)
    if from_disk:
        files = [*directory.glob("*.safetensors"), *directory.glob("*.json"), *directory.glob("*.model")]
        metadata["local_sha256"] = {file.name: sha256(file) for file in sorted(files)}
    metadata.pop("max_output_tokens")
    model = None

    def predict(text):
        nonlocal model, tokenizer, candidate_ids, pad_id
        if model is None:
            tokenizer = AutoTokenizer.from_pretrained(model_id, **kwargs)
            candidate_ids = [tokenizer.encode(label, add_special_tokens=False) for label in LABELS]
            pad_id = tokenizer.pad_token_id
            if pad_id is None:
                pad_id = tokenizer.eos_token_id if tokenizer.eos_token_id is not None else 0
            model = AutoModelForCausalLM.from_pretrained(
                model_id, config=config, dtype="auto", device_map="auto", **kwargs
            ).eval()
        prefix_ids = tokenizer.encode(completion_prefix(metadata["prompt"], text))
        scores = score_completions(model, prefix_ids, candidate_ids, pad_id)
        label = max(scores, key=scores.get)
        return label, {
            "model": model_id, "input_tokens": len(prefix_ids), "label_log_probability": scores,
            "content": json.dumps({"label": label}),
        }

    tokenizer = candidate_ids = pad_id = None
    return metadata, predict

