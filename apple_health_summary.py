#!/usr/bin/env python3
"""Summarises an Apple Health export: one line per metric with count, dates, minimum, median, maximum.

  python3 apple_health_summary.py export.xml

Everything stays on your computer. The file is read as a stream, so a large export is fine. Standard library only.
"""
import collections
import re
import statistics
import sys
import xml.etree.ElementTree as ET


def summarise(path):
    numbers, words, dates, units = collections.defaultdict(list), collections.defaultdict(collections.Counter), {}, {}
    for _, item in ET.iterparse(path):
        if item.tag == "Record":
            name = re.sub(r"^HK(Quantity|Category|Data)TypeIdentifier", "", item.get("type", "?"))
            day, value = item.get("startDate", "")[:10], item.get("value", "")
            first, last = dates.get(name, (day, day))
            dates[name] = min(first, day), max(last, day)
            try:
                numbers[name].append(float(value))
                units[name] = item.get("unit", "")
            except ValueError:
                words[name][re.sub(r"^HKCategoryValue(SleepAnalysis)?", "", value) or "-"] += 1
        if item.tag != "ExportDate":
            item.clear()
    return numbers, words, dates, units


def main():
    if len(sys.argv) != 2 or sys.argv[1].startswith("-"):
        sys.exit(__doc__)
    numbers, words, dates, units = summarise(sys.argv[1])
    print("| Metric | Records | Period | Min | Median | Max | Unit |\n|---|---|---|---|---|---|---|")
    for name, v in sorted(numbers.items()):
        print(f"| {name} | {len(v)} | {dates[name][0]} to {dates[name][1]} | {min(v):g} | {statistics.median(v):g} | {max(v):g} | {units[name]} |")
    for name, counts in sorted(words.items()):
        print(f"\n{name}, {dates[name][0]} to {dates[name][1]}: " + ", ".join(f"{k} {n}" for k, n in counts.most_common(5)))


if __name__ == "__main__":
    main()
