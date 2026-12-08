import argparse
import sys
from pathlib import Path

from src.wordcount import run_wordcount


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("stage")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output")
    parser.add_argument("--port", default="8000")
    args = parser.parse_args()

    if not Path(args.input).exists():
        print(f"Entrada inexistente: {args.input}", file=sys.stderr)
        sys.exit(1)

    if args.stage == "wordcount":
        if not args.output:
            print("Saida obrigatoria para wordcount", file=sys.stderr)
            sys.exit(1)
        run_wordcount(args.input, args.output)
        sys.exit(0)

    print(f"Estagio {args.stage} nao implementado ainda", file=sys.stderr)
    sys.exit(1)


if __name__ == "__main__":
    main()

if args.stage == "nlp":
        if not args.output:
            print("Saida obrigatoria para nlp", file=sys.stderr)
            sys.exit(1)
        from src.nlp import run_nlp

        run_nlp(args.input, args.output)
        sys.exit(0)