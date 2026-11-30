#!/bin/bash
mkdir -p /logs/verifier
if [[ -f /app/hello.txt ]] && [[ "$(cat /app/hello.txt)" == "hello" ]]; then
    echo 1.0 > /logs/verifier/reward.txt
else
    echo 0.0 > /logs/verifier/reward.txt
fi
echo "smoke verifier: reward=$(cat /logs/verifier/reward.txt)"
