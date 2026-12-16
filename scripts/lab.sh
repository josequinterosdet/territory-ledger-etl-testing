#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
step=${1:---help}
if [ "$#" -gt 0 ]; then shift; fi
usage() {
  echo "Usage: sh scripts/<step>.sh [option]"
  echo "Steps: install, start, seed, run-etl, test, report, stop"
  echo "run-etl-validations runs steps 3-6. verify runs steps 1-7."
  echo "Test options: --regression (default), --smoke, --reconciliation, --data-quality, --incremental"
}
case "$step" in -h|--help) usage; exit 0;; esac
case "${1:-}" in -h|--help) usage; exit 0;; esac
if [ "$#" -gt 0 ] && [ "$step" != test ]; then usage >&2; exit 2; fi
echo "Territory Ledger | $step"
case "$step" in
  install) docker compose pull db && docker compose build verify ;;
  start) docker compose up -d --wait db ;;
  seed|run-etl|test|report|run-etl-validations)
    docker compose run --rm --no-deps -T verify python -m scripts.stages "$step" "$@" ;;
  stop) docker compose down ;;
  verify)
    sh scripts/install.sh
    trap 'sh scripts/stop.sh' EXIT
    sh scripts/start.sh
    sh scripts/run-etl-validations.sh ;;
  *) usage >&2; exit 2 ;;
esac
