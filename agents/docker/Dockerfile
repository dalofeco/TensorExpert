FROM node:12-alpine as APP_BUILD

# Add bash for entrypoint
RUN mkdir -p /usr/local/tensorexpert-agents && \
    mkdir -p /usr/local/tensorexpert-agents/data && \
    mkdir -p /usr/local/tensorexpert-agents/logs

WORKDIR /usr/local/tensorexpert-agents


# Copy configuration and dependency lists
# Copy source, entrypoint and build tools
COPY docker/entrypoint.sh entrypoint.sh
COPY tools tools
COPY jest.config.js package.json tsconfig.json yarn.lock ./

# Install dependencies
RUN yarn install

# Copy source
COPY src src

# Run production build
RUN yarn production && chmod u+x entrypoint.sh

FROM node:12-alpine

ARG uid=1020
ARG gid=1020

# Add bash for entrypoint
RUN apk add --no-cache bash curl && \
    addgroup -g ${uid} tensorexpert && \
    adduser -u ${gid} -G tensorexpert --home /usr/local/tensorexpert-agents --shell /usr/sbin/nologin -D tensorexpert

COPY --from=APP_BUILD --chown=${uid}:${gid} /usr/local/tensorexpert-agents /usr/local/tensorexpert-agents

WORKDIR /usr/local/tensorexpert-agents

# Add user and group with corresponding uid and gid
USER tensorexpert

ENTRYPOINT [ "/bin/bash", "entrypoint.sh"]
CMD [ "production" ]