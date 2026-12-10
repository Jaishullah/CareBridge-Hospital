FROM debian:bookworm-slim AS build
ARG FLUTTER_VERSION=3.38.5
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl git unzip xz-utils zip libglu1-mesa && rm -rf /var/lib/apt/lists/*
RUN git clone --branch "$FLUTTER_VERSION" --depth 1 https://github.com/flutter/flutter.git /opt/flutter
ENV PATH="/opt/flutter/bin:${PATH}" CI=true
WORKDIR /src
COPY frontend/ .
RUN flutter config --no-analytics && flutter pub get && flutter build web --release --no-web-resources-cdn
FROM caddy:2-alpine
COPY --from=build /src/build/web/ /srv/web/
COPY deploy/Caddyfile /etc/caddy/Caddyfile
