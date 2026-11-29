"""Merges the two Roboflow cable datasets into one YOLOv8 training set: ml-service/dataset_merged/.

    python build_training_set.py

* dataset/   cable-defect v3 (insulated cable photos):   foreign, hole, scratch, spot            -> classes 0-3
* dataset2/  cable-damage v1 (steel wire-rope photos):   break, thunderbolt                      -> classes 4-5
* dataset3/  cable-defect v2 (harness leads with a terminal): defect (kind not given), good        -> class 6 "defect"; the "good" boxes are
             dropped and those images stay as photos without any defect (background examples that teach the model not to raise false alarms)

* dataset4/  anomaly-detection-cable v4 (cross-sections of three-core cables, 14 original photos x augmentations; only with --dataset4):
             bent-wires, cut-inner-insulation, cut-outer-insulation, missing-cable  -> classes 7-10 (appended: ids 0-6 do not change)
             Roboflow put the augmented copies of the SAME photo in train, valid and test: here the images are re-split by original photo
             (the leading number of the file name) so that no photo is in two splits.

The second dataset is 15 times larger than the first one: it is sampled down and the first one is repeated, so the insulation classes are
not drowned. Images the model is tested on are never in the training split (the second dataset has no test split: its test images are taken
from the training images that are not used for training).
"""
from __future__ import annotations

import argparse
import os
import random
import re
import shutil
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
OUT = Path(os.environ["MERGED_OUT"]) if os.environ.get("MERGED_OUT") else HERE / "dataset_merged"
NAMES = ["foreign", "hole", "scratch", "spot", "break", "thunderbolt", "defect"]
NAMES_DS4 = ["bent-wires", "cut-inner-insulation", "cut-outer-insulation", "missing-cable"]   # appended after NAMES: ids 7-10
DS4_VALID_PHOTOS, DS4_TEST_PHOTOS = 2, 2   # of the 14 original photos: 10 train, 2 valid, 2 test (whole photos, never split)
DS1_REPEAT = 2       # the small dataset is used twice per epoch
DS2_TRAIN, DS2_VALID, DS2_TEST = 250, 50, 80
DS3_TRAIN, DS3_VALID = 200, 40   # the 25 images of its own test split are the test images
SEED = 7


def pairs(folder: Path):
    for img in sorted((folder / "images").glob("*")):
        label = folder / "labels" / (img.stem + ".txt")
        if label.exists():
            yield img, label


def copy(img: Path, label: Path, split: str, tag: str, offset: int, keep: set[int] | None = None):
    (OUT / split / "images").mkdir(parents=True, exist_ok=True)
    (OUT / split / "labels").mkdir(parents=True, exist_ok=True)
    stem = f"{tag}_{img.stem}"[:120]
    shutil.copyfile(img, OUT / split / "images" / (stem + img.suffix))
    lines = []
    for line in label.read_text().splitlines():
        parts = line.split()
        if parts and (keep is None or int(parts[0]) in keep):
            lines.append(" ".join([str(int(parts[0]) + offset), *parts[1:]]))
    (OUT / split / "labels" / (stem + ".txt")).write_text("\n".join(lines) + "\n")


def add_dataset4(rnd: random.Random) -> dict:
    """Adds dataset4 (classes 7-10), re-split by original photo. Returns the photos of each split."""
    folder = HERE / "dataset4"
    if not folder.exists():
        raise SystemExit("dataset4/ is missing: download the Roboflow export (YOLOv8) of fernandokendy/anomaly-detection-cable v4 and unzip it there")
    items = [p for split in ("train", "valid", "test") for p in pairs(folder / split)]
    photo = lambda img: re.match(r"(\d+)", img.name).group(1)
    photos = sorted({photo(i) for i, _ in items})
    rnd.shuffle(photos)
    test_p, valid_p = set(photos[:DS4_TEST_PHOTOS]), set(photos[DS4_TEST_PHOTOS:DS4_TEST_PHOTOS + DS4_VALID_PHOTOS])
    out = {"train": set(), "valid": set(), "test": set()}
    for img, label in items:
        p = photo(img)
        split = "test" if p in test_p else "valid" if p in valid_p else "train"
        out[split].add(p)
        copy(img, label, split, "a", 7)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset4", action="store_true", help="also add dataset4/ (anomaly-detection-cable v4): 4 more classes (ids 7-10)")
    args = ap.parse_args()
    names = NAMES + NAMES_DS4 if args.dataset4 else NAMES
    rnd = random.Random(SEED)
    if OUT.exists():
        shutil.rmtree(OUT)

    ds1, ds2 = HERE / "dataset", HERE / "dataset2"
    for split in ("train", "valid", "test"):
        for img, label in pairs(ds1 / split):
            for r in range(DS1_REPEAT if split == "train" else 1):
                copy(img, label, split, f"c{r}", 0)

    pool = list(pairs(ds2 / "train"))
    rnd.shuffle(pool)
    chosen_train, chosen_test = pool[:DS2_TRAIN], pool[DS2_TRAIN:DS2_TRAIN + DS2_TEST]
    valid_pool = list(pairs(ds2 / "valid"))
    rnd.shuffle(valid_pool)
    for img, label in chosen_train:
        copy(img, label, "train", "r", 4)
    for img, label in valid_pool[:DS2_VALID]:
        copy(img, label, "valid", "r", 4)
    for img, label in chosen_test:
        copy(img, label, "test", "r", 4)

    # dataset 3: class 0 "defect" is kept (id 6), class 1 "good" is dropped
    for split, quota in (("train", DS3_TRAIN), ("valid", DS3_VALID), ("test", None)):
        items = list(pairs(HERE / "dataset3" / split))
        rnd.shuffle(items)
        for img, label in items[:quota]:
            copy(img, label, split, "d", 6, keep={0})

    if args.dataset4:
        photos = add_dataset4(rnd)
        print("dataset4, original photos per split:", {k: sorted(v) for k, v in photos.items()})
        assert not (photos["train"] & photos["valid"] or photos["train"] & photos["test"] or photos["valid"] & photos["test"])
    (OUT / "data.yaml").write_text(yaml.safe_dump({
        "path": str(OUT), "train": "train/images", "val": "valid/images", "test": "test/images",
        "nc": len(names), "names": names,
    }, sort_keys=False), encoding="utf-8")
    for split in ("train", "valid", "test"):
        print(split, len(list((OUT / split / "images").glob("*"))), "images")


if __name__ == "__main__":
    main()
