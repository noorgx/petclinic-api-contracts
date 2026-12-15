#!/usr/bin/env bash
# Pact Broker CLI in Docker, on the compose network. Same commands locally and in CI.
#   scripts/ci/pact.sh publish <version> <branch>
#   scripts/ci/pact.sh can-i-deploy <version>          # exits 1 when the version set is not compatible
#   scripts/ci/pact.sh record-deployment <version> <environment>
set -euo pipefail
cd "$(dirname "$0")/../.."
cli() {
  docker run --rm --network petclinic_default -v "$PWD/api-tests/target/pacts:/pacts" \
    -e PACT_BROKER_BASE_URL=http://pact-broker:9292 \
    -e PACT_BROKER_USERNAME="${PACT_BROKER_USERNAME:-pact}" -e PACT_BROKER_PASSWORD="${PACT_BROKER_PASSWORD:-pact-local-only}" \
    pactfoundation/pact-cli:1.5.0.5 pact-broker "$@"
}
case "$1" in
  publish) cli publish /pacts --consumer-app-version "$2" --branch "$3" ;;
  # PetClinic services ship together from one repo, so the gate checks the exact version set.
  can-i-deploy) cli can-i-deploy --pacticipant api-gateway --version "$2" \
      --pacticipant customers-service --version "$2" --pacticipant visits-service --version "$2" ;;
  record-deployment)
    cli create-or-update-environment --name "$3" --production >/dev/null 2>&1 || cli create-environment --name "$3" --production >/dev/null 2>&1 || true
    for p in api-gateway customers-service visits-service; do cli record-deployment --pacticipant "$p" --version "$2" --environment "$3"; done ;;
  *) echo "unknown command $1" >&2; exit 2 ;;
esac
