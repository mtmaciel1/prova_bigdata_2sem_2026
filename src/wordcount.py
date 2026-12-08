import csv
import os
from collections import defaultdict
from pathlib import Path


def map_stage(lines):
    pairs = []
    for line in lines:
        for token in line.rstrip("\r\n").split():
            pairs.append((token, 1))
    return pairs


def shuffle_sort_stage(pairs):
    grouped = defaultdict(list)
    for key, value in pairs:
        grouped[key].append(value)
    return sorted(grouped.items(), key=lambda item: item[0])


def reduce_stage(grouped_items):
    counts = []
    for key, values in grouped_items:
        counts.append((key, sum(values)))
    counts.sort(key=lambda item: (-item[1], item[0]))
    return counts


def run_wordcount(input_path, output_path):
    in_file = Path(input_path)
    with in_file.open("r", encoding="utf-8") as f:
        lines = f.readlines()

    mapped = map_stage(lines)
    shuffled = shuffle_sort_stage(mapped)
    reduced = reduce_stage(shuffled)

    out_file = Path(output_path)
    os.makedirs(os.path.dirname(str(out_file)), exist_ok=True)

    with out_file.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter=",", lineterminator="\n")
        writer.writerow(["word", "count"])
        for word, count in reduced:
            writer.writerow([word, count])