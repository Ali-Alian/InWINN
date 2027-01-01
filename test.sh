#!/bin/sh
# Tests the whole app. Docker Desktop must be running.
#   ./test.sh                 everything
#   ./test.sh backend-tests   only the backend, in under a minute
#   ./test.sh browser-tests   only the website
#   ./test.sh live-setup      only the setup of the live server
cd "$(dirname "$0")" || exit 1
compose="docker compose -f docker-compose.test.yml"

live_setup() {  # starts docker-compose.yml with made-up settings and looks at the website from inside
  export ADDRESS=inwinn.internal DB_PASSWORD=made-up SECRET_KEY="$(printf '%064d' 0)"
  export SMTP_EMAIL=test@example.com SMTP_PASSWORD=made-up REQUESTS_EMAIL=inwinn@example.com
  live="docker compose -p inwinn-live-test -f docker-compose.yml -f docker-compose.live-test.yml"
  $live up --build --detach --wait && $live exec -T backend python -m tests.live_setup
  result=$?
  [ $result = 0 ] || $live logs --tail 50
  $live down --volumes
  return $result
}

$compose build || exit 1
failed=""
for tests in ${*:-backend-tests browser-tests live-setup}; do
  if [ "$tests" = live-setup ]; then live_setup; else $compose run --rm "$tests"; fi || failed="$failed $tests"
done
$compose down --volumes
if [ -n "$failed" ]; then
  echo "FAILED:$failed"
  exit 1
fi
echo "All tests passed."
