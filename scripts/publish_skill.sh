#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -lt 4 ]; then
  echo "Usage: $0 <skill_dir> <skill_id> <display_name> <description>"
  exit 1
fi

SKILL_DIR="$1"
SKILL_ID="$2"
DISPLAY_NAME="$3"
DESCRIPTION="$4"

: "${PROJECT_ID:?Set PROJECT_ID environment variable}"
LOCATION="${LOCATION:-us-central1}"

TMP_ZIP="$(mktemp /tmp/adk-skill-XXXXXX.zip)"
trap 'rm -f "$TMP_ZIP"' EXIT

zip -rq "$TMP_ZIP" "$SKILL_DIR"
ZIP_BASE64=$(base64 -i "$TMP_ZIP" | tr -d '\n')

curl -sS -X POST \
  -H "Authorization: Bearer $(gcloud auth application-default print-access-token)" \
  -H "Content-Type: application/json" \
  -d "{
    \"displayName\": \"${DISPLAY_NAME}\",
    \"description\": \"${DESCRIPTION}\",
    \"zippedFilesystem\": \"${ZIP_BASE64}\"
  }" \
  "https://${LOCATION}-aiplatform.googleapis.com/v1beta1/projects/${PROJECT_ID}/locations/${LOCATION}/skills?skillId=${SKILL_ID}"

echo -e "\nPublished '${SKILL_ID}' to ${PROJECT_ID} (${LOCATION})."