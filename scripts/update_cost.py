"""Update only the Lab 6 measurements from two successful benchmark logs."""
import re
import sys
from pathlib import Path


def table(log, label, priced):
    rows = []
    for line in log.splitlines():
        if not re.match(r"^\| [14] \|", line):
            continue
        level, median, worst, speed, cost = [x.strip() for x in line.strip("|").split("|")]
        if not (0 < float(median) <= float(worst) and float(speed) > 0):
            raise ValueError("Invalid timing or missing generation token counts")
        if priced and not float(cost) > 0:
            raise ValueError("Missing cloud price")
        rows.append((level, f"| {label} | {level} | {median} | {worst} | {speed} | {cost} |"))
    if [level for level, _ in rows] != ["1", "4"]:
        raise ValueError("Expected exactly one benchmark at concurrency 1 and 4")
    return [row for _, row in rows]


def main():
    label = sys.argv[1]
    cloud = Path("reports/option-b.log").read_text()
    cold = re.search(r"Model list ready in (\d+) seconds", cloud)
    if not cold:
        raise ValueError("Missing cold-start measurement")
    rows = table(Path("reports/laptop.log").read_text(), label, False)
    rows += table(cloud, "Option B", True)
    path = Path("COST.md")
    text = path.read_text()
    start = text.index("<!-- lab6-results -->") + len("<!-- lab6-results -->")
    header = text[text.index("| Environment |", start):].splitlines()[:2]
    end = text.index("<!-- end-results -->", start)
    image = f" with `{sys.argv[2]}`" if len(sys.argv) > 2 else ""
    summary = f"\nOption B{image} model list ready after {cold[1]} seconds.\n\n"
    path.write_text(text[:start] + summary + "\n".join(header + rows) + "\n" + text[end:])


if __name__ == "__main__":
    main()
