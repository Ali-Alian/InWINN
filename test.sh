#!/bin/sh
# Tests the whole app. Docker Desktop must be running.
#   ./test.sh                 everything
#   ./test.sh backend-tests   only the backend, in under a minute
#   ./test.sh browser-tests   only the website
cd "$(dirname "$0")" || exit 1
compose="docker compose -f docker-compose.test.yml"
$compose build || exit 1
failed=""
for tests in ${*:-backend-tests browser-tests}; do
  $compose run --rm "$tests" || failed="$failed $tests"
done
$compose down --volumes
if [ -n "$failed" ]; then
  echo "FAILED:$failed"
  exit 1
fi
echo "All tests passed."
