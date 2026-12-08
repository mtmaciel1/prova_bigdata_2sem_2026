import argparse
import sys
from pathlib import Path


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
        from src.wordcount import run_wordcount

        run_wordcount(args.input, args.output)
        sys.exit(0)

    if args.stage == "nlp":
        if not args.output:
            print("Saida obrigatoria para nlp", file=sys.stderr)
            sys.exit(1)
        from src.nlp import run_nlp

        run_nlp(args.input, args.output)
        sys.exit(0)

    if args.stage == "ml":
        if not args.output:
            print("Saida obrigatoria para ml", file=sys.stderr)
            sys.exit(1)
        from src.ml import run_ml

        run_ml(args.input, args.output)
        sys.exit(0)

    if args.stage == "nosql":
        if not args.output:
            print("Saida obrigatoria para nosql", file=sys.stderr)
            sys.exit(1)
        from src.nosql import run_nosql

        run_nosql(args.input, args.output)
        sys.exit(0)

    if args.stage == "rdd":
        if not args.output:
            print("Saida obrigatoria para rdd", file=sys.stderr)
            sys.exit(1)
        from src.rdd import run_rdd

        run_rdd(args.input, args.output)
        sys.exit(0)

    if args.stage == "sql":
        if not args.output:
            print("Saida obrigatoria para sql", file=sys.stderr)
            sys.exit(1)
        from src.sql import run_sql

        try:
            run_sql(args.input, args.output)
        except FileNotFoundError as exc:
            print(str(exc), file=sys.stderr)
            sys.exit(1)
        sys.exit(0)

    if args.stage == "dw":
        if not args.output:
            print("Saida obrigatoria para dw", file=sys.stderr)
            sys.exit(1)
        from src.dw import run_dw

        try:
            run_dw(args.input, args.output)
        except ValueError as exc:
            print(str(exc), file=sys.stderr)
            sys.exit(1)
        sys.exit(0)

    if args.stage == "viz":
        if not args.output:
            print("Saida obrigatoria para viz", file=sys.stderr)
            sys.exit(1)
        from src.viz import run_viz

        try:
            run_viz(args.input, args.output)
        except ValueError as exc:
            print(str(exc), file=sys.stderr)
            sys.exit(1)
        sys.exit(0)

    if args.stage == "stream":
        if not args.output:
            print("Saida obrigatoria para stream", file=sys.stderr)
            sys.exit(1)
        from src.stream import run_stream

        try:
            run_stream(args.input, args.output)
        except Exception as exc:
            print(str(exc), file=sys.stderr)
            sys.exit(1)
        sys.exit(0)

    if args.stage == "pipeline":
        if not args.output:
            print("Saida obrigatoria para pipeline", file=sys.stderr)
            sys.exit(1)
        from src.pipeline import run_pipeline

        try:
            run_pipeline(args.input, args.output)
        except Exception as exc:
            print(str(exc), file=sys.stderr)
            sys.exit(1)
        sys.exit(0)

    if args.stage == "api":
        from src.api import run_api

        try:
            run_api(args.input, host="0.0.0.0", port=int(args.port))
        except Exception as exc:
            print(str(exc), file=sys.stderr)
            sys.exit(1)
        sys.exit(0)

    print(f"Estagio {args.stage} nao implementado ainda", file=sys.stderr)
    sys.exit(1)


if __name__ == "__main__":
    main()