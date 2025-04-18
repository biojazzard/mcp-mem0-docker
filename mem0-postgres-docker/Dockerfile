# Use the official PostgreSQL image
FROM postgres:16-alpine

# Labels for better container management
LABEL maintainer="Alfredo Llanos <alfredo@1un.es>"
LABEL version="1.0"
LABEL description="PostgreSQL database container with pgvector extension"

# Removed redundant environment variables as they are already defined in docker-compose.yml
# ENV POSTGRES_USER=postgres
# ENV POSTGRES_PASSWORD=postgres
# ENV POSTGRES_DB=db
# ENV PGDATA=/var/lib/postgresql/data/pgdata

# Install build dependencies and pgvector
RUN apk add --no-cache --virtual .build-deps \
    git \
    build-base \
    clang \
    llvm \
    postgresql-dev \
    && git clone --branch v0.5.1 https://github.com/pgvector/pgvector.git /tmp/pgvector \
    && cd /tmp/pgvector \
    && make \
    && make install \
    && cd / \
    && rm -rf /tmp/pgvector \
    && apk del .build-deps

# Create directory for custom initialization scripts
RUN mkdir -p /docker-entrypoint-initdb.d

# Add script to enable pgvector extension
RUN echo 'CREATE EXTENSION IF NOT EXISTS vector;' > /docker-entrypoint-initdb.d/01-enable-vector.sql

# Create the data directory and set permissions
RUN mkdir -p "$PGDATA" && \
    chown -R postgres:postgres "$PGDATA" && \
    chmod 700 "$PGDATA"

# Add healthcheck
HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
    CMD pg_isready -U postgres || exit 1

# Expose the PostgreSQL port
EXPOSE 5432

# Set the default command
CMD ["postgres"]
