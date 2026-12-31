# Pinned Linux/amd64 rendering environment. Build from stdin, without a source context.
FROM python:3.14.4-slim-bookworm@sha256:fc74d22ffd0d5ac395a4b7bdda75a4539758862c49ebf3005647084631e63789

RUN printf '%s\n' 'deb [check-valid-until=no] https://snapshot.debian.org/archive/debian/20260501T000000Z/ bookworm main' > /etc/apt/sources.list \
    && rm /etc/apt/sources.list.d/debian.sources \
    && apt-get update \
    && apt-get install -y --no-install-recommends git make diffutils libstdc++6 libegl1 libgl1 libfontconfig1 \
        libdbus-1-3 libxkbcommon0 libglib2.0-0 libatomic1 libx11-6 \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir uv==0.11.11

ENV HOME=/tmp UV_PROJECT_ENVIRONMENT=/tmp/docs-env UV_PYTHON_DOWNLOADS=never
WORKDIR /source
CMD ["make", "-C", "docs", "html", "SPHINXOPTS=-E -W"]
