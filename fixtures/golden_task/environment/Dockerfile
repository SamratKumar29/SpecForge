FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016

# less: tests/test_utils/test_echo_via_pager.py runs a real `less` pager.
RUN apt-get update \
 && apt-get install -y --no-install-recommends git ca-certificates less \
 && rm -rf /var/lib/apt/lists/*

# Fetch only the pinned commit so no later upstream history is in the image.
RUN git config --system --add safe.directory /app \
 && git init -q /app \
 && git -C /app remote add origin https://github.com/pallets/click \
 && git -C /app fetch -q --depth 1 origin cf19179e8e2fd54c601378cec9e0d21bb12b6fb1 \
 && git -C /app -c advice.detachedHead=false checkout -q FETCH_HEAD \
 && test "$(git -C /app rev-parse HEAD)" = "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"

WORKDIR /app

RUN pip install --no-cache-dir flit_core==3.12.0 pytest==9.0.2 iniconfig==2.3.0 packaging==26.0 pluggy==1.6.0 pygments==2.20.0 \
 && pip install --no-cache-dir --no-build-isolation --no-deps -e .
