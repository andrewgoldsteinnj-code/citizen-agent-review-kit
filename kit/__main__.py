import argparse
import json
import sys

from .review import IntakeError, assess, render


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m kit")
    ap.add_argument("intake", help="intake JSON file")
    a = ap.parse_args(argv)
    try:
        intake = json.load(open(a.intake))
        r = assess(intake)
    except (IntakeError, ValueError, OSError) as e:
        print("Intake problem: %s" % e, file=sys.stderr)
        return 2
    sys.stdout.write(render(intake, r))
    return 0 if r.verdict.startswith("Approve") else 1


if __name__ == "__main__":
    sys.exit(main())
