#!/usr/bin/env bash
# Empacota o backend (API e worker) para deploy em Lambda. Roda fora do
# Terraform de propósito — infra provisiona recursos, este script produz o
# artefato que ela aponta (mesma separação que o estágio `deploy-app` da
# pipeline GitLab terá, ver .claude/docs/gitlab-pipeline.md).
#
# Uso: ./scripts/empacotar_lambda.sh [destino.zip]
set -euo pipefail

cd "$(dirname "$0")/.."

DESTINO="${1:-build/lambda.zip}"
BUILD_DIR="build/package"

rm -rf "$BUILD_DIR" "$DESTINO"
mkdir -p "$BUILD_DIR" "$(dirname "$DESTINO")"

# requirements.txt (não requirements-local.txt): psycopg/alembic/uvicorn são
# só para desenvolvimento local, a Lambda não precisa deles.
pip install -r requirements.txt -t "$BUILD_DIR" --upgrade --quiet

# boto3/botocore/s3transfer já vêm no runtime da Lambda (Python 3.12) —
# empacotar de novo só infla o zip (~27MB) sem necessidade.
rm -rf "$BUILD_DIR"/boto3* "$BUILD_DIR"/botocore* "$BUILD_DIR"/s3transfer*

cp -r app worker "$BUILD_DIR/"

(cd "$BUILD_DIR" && zip -rq "../../$DESTINO" .)

echo "Pacote gerado em $DESTINO"
