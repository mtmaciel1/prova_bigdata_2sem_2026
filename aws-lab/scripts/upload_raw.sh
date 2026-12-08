#!/usr/bin/env bash
set -euo pipefail

ORIGEM="${1:-aws-lab/data/escala}"
BUCKET=$(terraform -chdir=aws-lab/infra output -raw bucket_nome)

aws s3 sync "$ORIGEM" "s3://${BUCKET}/raw/"
