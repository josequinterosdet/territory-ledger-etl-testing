#!/bin/sh
exec sh "$(dirname "$0")/lab.sh" run-etl-validations "$@"
