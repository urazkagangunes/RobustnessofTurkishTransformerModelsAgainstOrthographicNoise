import json
import platform
from pathlib import Path

from .common import ENCODERS, LABELS, read_rows, sha256, verify_files, write_json, write_rows
from .leakage import check_training
from .noise import augment
from .transfer import TRANSFER_ARMS, load_arm
from . import tweet


def train(args):
    manifest = verify_files(args.data)
    if manifest.get("protocol") == "grouped-v2" and args.base_model:
        directory = Path(args.base_model)
        if directory.is_dir() and any((p / "training.json").exists() for p in
                                      (directory, directory.parent, directory.parent.parent)):
            raise ValueError("Use original base weights for v2, not an earlier fine-tuned run")

    import numpy as np
    import torch
    import transformers
    from transformers import (
        AutoConfig, AutoModelForSequenceClassification, AutoTokenizer, DataCollatorWithPadding,
        Trainer, TrainingArguments, set_seed,
    )
    from transformers.trainer_utils import get_last_checkpoint

    output = args.output
    settings_file = output / "training.json"
    if (output / "metadata.json").exists():
        raise ValueError(f"Training already completed in {output}")
    if output.exists() and any(output.iterdir()) and (not args.resume or not settings_file.exists()):
        raise ValueError(f"Choose a new --output or pass --resume: {output}")
    train_path = args.data / "train.jsonl"
    validation_path = args.data / "validation_clean.jsonl"
    raw_train = read_rows(train_path)
    validation = read_rows(validation_path)
    train_texts = [row["text"] for row in raw_train]
    if args.regime == "augmented":
        train_texts = [augment(row["text"], args.seed, row["row_id"]) for row in raw_train]
    if args.regime in TRANSFER_ARMS:
        if manifest.get("protocol") != "grouped-v2":
            raise ValueError("Transfer arms require grouped-v2")
        train_texts, edit_digest = load_arm(raw_train, args.regime, args.seed, args.data, args.bundle)
    if manifest.get("protocol") == "grouped-v2":
        check_training(train_texts, set(read_rows(args.data / "reserved.jsonl")))
    augmented_count = sum(text != row["text"] for text, row in zip(train_texts, raw_train))
    set_seed(args.seed)
    model_id = args.base_model or ENCODERS[args.encoder]
    is_tweet = args.encoder == tweet.NAME
    if is_tweet:
        model_id = str(args.base_model or tweet.BASE)
        source_hash = tweet.verify_base(model_id)
        args.max_length = min(args.max_length, tweet.MAX_LENGTH)
        args.revision = tweet.REVISION
        if manifest.get("protocol") == "grouped-v2":
            check_training(tweet.model_inputs(train_texts, args.encoder), set(read_rows(args.data / "reserved.jsonl")))
    labels = dict(enumerate(LABELS))
    label_ids = {label: idx for idx, label in labels.items()}
    config = AutoConfig.from_pretrained(model_id, revision=args.revision, num_labels=len(labels),
                                        id2label=labels, label2id=label_ids)
    revision = getattr(config, "_commit_hash", None) or args.revision
    cuda = torch.cuda.is_available() and not args.cpu
    if args.fp16 and not cuda:
        raise ValueError("--fp16 requires an available CUDA device")
    settings = {
        "system": f"{args.encoder}-{args.regime}", "encoder": args.encoder,
        "model": model_id, "revision": revision, "seed": args.seed, "regime": args.regime,
        "epochs": args.epochs, "batch_size": args.batch_size, "max_length": args.max_length,
        "precision": "fp16" if args.fp16 else "fp32", "torch_threads": torch.get_num_threads(),
        "gradient_accumulation": args.gradient_accumulation, "learning_rate": 2e-5,
        "weight_decay": 0.01, "warmup_ratio": 0.1, "validation": "clean macro-F1",
        "augmentation": "train-augmentation-v1" if args.regime == "augmented" else None,
        "train_sha256": sha256(train_path), "validation_sha256": sha256(validation_path),
        "torch": str(torch.__version__), "transformers": transformers.__version__,
        "python": platform.python_version(), "device": torch.cuda.get_device_name(0) if cuda else "cpu",
    }
    if is_tweet:
        settings.update(preprocessing=tweet.PREPROCESS, source_sha256=source_hash)
    if args.regime in TRANSFER_ARMS:
        settings.update(augmentation="transfer-v2", augmentation_sha256=edit_digest,
                        bundle_sha256=sha256(args.bundle / "manifest.json"))
    checkpoints = output / "checkpoints"
    checkpoint = None
    if args.resume and settings_file.exists():
        previous = json.loads(settings_file.read_text(encoding="utf-8"))
        if previous != settings:
            raise ValueError("Training settings changed. Choose a new --output.")
        if checkpoints.exists():
            checkpoint = get_last_checkpoint(str(checkpoints))

    tokenizer = AutoTokenizer.from_pretrained(model_id, revision=revision)
    model = AutoModelForSequenceClassification.from_pretrained(
        model_id, config=config, revision=revision, **({"use_safetensors": False, "weights_only": True} if is_tweet else {}))
    if is_tweet and (len(tokenizer) != config.vocab_size or tokenizer.pad_token_id != config.pad_token_id):
        raise ValueError("Unexpected TurkishBERTweet tokenizer")

    class EncodedDataset(torch.utils.data.Dataset):
        def __init__(self, texts, rows):
            self.encodings = tokenizer(tweet.model_inputs(texts, args.encoder), truncation=True, max_length=args.max_length)
            self.labels = [label_ids[row["label"]] for row in rows]

        def __len__(self):
            return len(self.labels)

        def __getitem__(self, index):
            return dict({key: values[index] for key, values in self.encodings.items()},
                        labels=self.labels[index])

    def validation_metrics(prediction):
        guesses = prediction.predictions.argmax(axis=-1)
        per_class = []
        for idx in labels:
            gold = prediction.label_ids == idx
            predicted = guesses == idx
            denom = gold.sum() + predicted.sum()
            per_class.append(2 * (gold & predicted).sum() / denom if denom else 0.0)
        return {"macro_f1": float(np.mean(per_class)), "accuracy": float(np.mean(guesses == prediction.label_ids))}

    arguments = TrainingArguments(
        output_dir=str(checkpoints), learning_rate=settings["learning_rate"],
        weight_decay=settings["weight_decay"], warmup_ratio=settings["warmup_ratio"],
        per_device_train_batch_size=args.batch_size, per_device_eval_batch_size=args.batch_size,
        gradient_accumulation_steps=args.gradient_accumulation, num_train_epochs=args.epochs,
        seed=args.seed, data_seed=args.seed, eval_strategy="epoch", save_strategy="epoch",
        load_best_model_at_end=True, metric_for_best_model="macro_f1", greater_is_better=True,
        save_total_limit=1, use_cpu=args.cpu, fp16=args.fp16, report_to="none", logging_steps=25,
    )
    write_json(settings_file, settings)
    trainer = Trainer(
        model=model, args=arguments, processing_class=tokenizer, compute_metrics=validation_metrics,
        data_collator=DataCollatorWithPadding(tokenizer),
        train_dataset=EncodedDataset(train_texts, raw_train),
        eval_dataset=EncodedDataset([row["text"] for row in validation], validation),
    )
    trainer.train(resume_from_checkpoint=checkpoint)
    trainer.save_model(str(output / "best"))
    write_json(output / "metadata.json", dict(settings, training_rows=len(raw_train),
                                             augmented_rows=augmented_count,
                                             best_validation_macro_f1=trainer.state.best_metric))
    print(f"{settings['system']} checkpoint → {output / 'best'}")


def predict(args):
    verify_files(args.data)
    benchmark = args.data / f"{args.split}.jsonl"
    metadata = json.loads((args.model_dir / "metadata.json").read_text(encoding="utf-8"))
    for name in ("train", "validation"):
        file = "train.jsonl" if name == "train" else "validation_clean.jsonl"
        if sha256(args.data / file) != metadata[f"{name}_sha256"]:
            raise ValueError(f"Checkpoint and benchmark use different {name} partitions")
    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    rows = read_rows(benchmark)
    directory = args.model_dir / "best"
    tokenizer = AutoTokenizer.from_pretrained(directory, local_files_only=True)
    device = torch.device("cuda" if torch.cuda.is_available() and not args.cpu else "cpu")
    model = AutoModelForSequenceClassification.from_pretrained(directory, local_files_only=True).to(device)
    model.eval()
    texts = sorted(dict.fromkeys(row["text"] for row in rows), key=len)
    predicted = {}
    print(f"{metadata['system']}: {len(texts)} distinct texts for {len(rows)} inputs.", flush=True)
    with torch.inference_mode():
        for start in range(0, len(texts), args.batch_size):
            batch = texts[start:start + args.batch_size]
            tokens = tokenizer(tweet.model_inputs(batch, metadata["encoder"]), padding=True,
                               truncation=True, max_length=metadata["max_length"],
                               return_tensors="pt").to(device)
            ids = model(**tokens).logits.argmax(dim=-1).tolist()
            predicted.update((text, LABELS[idx]) for text, idx in zip(batch, ids))
            if start // args.batch_size % 100 == 99:
                print(f"{len(predicted)}/{len(texts)} texts scored.", flush=True)

    write_rows(args.output, (
        dict(example_id=row["example_id"], prediction=predicted[row["text"]]) for row in rows
    ))
    write_json(args.output.with_suffix(".meta.json"),
               dict(metadata, split=args.split, benchmark_sha256=sha256(benchmark),
                    device_for_prediction=str(device), distinct_inputs=len(texts)))
    print(f"{len(rows)} predictions → {args.output}")

