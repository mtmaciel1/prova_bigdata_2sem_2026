#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CALL_DIR="$(pwd)"

if [ "$#" -lt 1 ]; then
  echo "Uso: ./run.sh <estagio> --input <caminho> [--output <caminho>] [--port <porta>]" >&2
  exit 1
fi

STAGE="$1"
shift

case "$STAGE" in
  wordcount|stream|nosql|rdd|sql|ml|nlp|dw|viz|pipeline|api)
    ;;
  *)
    echo "Estagio invalido: $STAGE" >&2
    exit 1
    ;;
esac

INPUT_PATH=""
OUTPUT_PATH=""
PORT="8000"

while [ "$#" -gt 0 ]; do
  case "$1" in
    --input)
      if [ "$#" -lt 2 ]; then
        echo "Faltou valor para --input" >&2
        exit 1
      fi
      INPUT_PATH="$2"
      shift 2
      ;;
    --output)
      if [ "$#" -lt 2 ]; then
        echo "Faltou valor para --output" >&2
        exit 1
      fi
      OUTPUT_PATH="$2"
      shift 2
      ;;
    --port)
      if [ "$#" -lt 2 ]; then
        echo "Faltou valor para --port" >&2
        exit 1
      fi
      PORT="$2"
      shift 2
      ;;
    *)
      echo "Argumento desconhecido: $1" >&2
      exit 1
      ;;
  esac
done

if ! [[ "$PORT" =~ ^[0-9]+$ ]]; then
  echo "Porta invalida: $PORT" >&2
  exit 1
fi

if [ -z "$INPUT_PATH" ]; then
  echo "Parametro obrigatorio --input ausente" >&2
  exit 1
fi

case "$INPUT_PATH" in
  /*) ;;
  *) INPUT_PATH="$CALL_DIR/$INPUT_PATH" ;;
esac

if [ ! -e "$INPUT_PATH" ]; then
  echo "Caminho de entrada inexistente: $INPUT_PATH" >&2
  exit 1
fi

if [ "$STAGE" != "api" ] && [ -z "$OUTPUT_PATH" ]; then
  echo "Parametro obrigatorio --output ausente para o estagio $STAGE" >&2
  exit 1
fi

if [ -n "$OUTPUT_PATH" ]; then
  case "$OUTPUT_PATH" in
    /*) ;;
    *) OUTPUT_PATH="$CALL_DIR/$OUTPUT_PATH" ;;
  esac
fi

export PYTHONPATH="$SCRIPT_DIR${PYTHONPATH:+:$PYTHONPATH}"
exec python3 -m src.cli "$STAGE" --input "$INPUT_PATH" ${OUTPUT_PATH:+--output "$OUTPUT_PATH"} --port "$PORT"