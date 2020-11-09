FROM node:12-alpine as APP_BUILD

# Add bash for entrypoint
RUN mkdir -p /usr/local/tensorexpert-agents && \
    mkdir -p /usr/local/tensorexpert-agents/data && \
    mkdir -p /usr/local/tensorexpert-agents/logs

WORKDIR /usr/local/tensorexpert-agents


# Copy configuration and dependency lists
# Copy source, entrypoint and build tools
COPY docker/entrypoint.sh entrypoint.sh
COPY docker/build.sh build.sh
COPY tools tools
COPY jest.config.js package.json tsconfig.json yarn.lock ./

# Get build mode argument
ARG mode=production

# Install with node env as mode
RUN yarn install

# Copy source
COPY src src

# Run production build and clean node_modules
RUN chmod u+x build.sh entrypoint.sh && \
    ./build.sh $mode && \
    rm -rf node_modules


# Runtime container
FROM node:12-alpine

ARG uid=1020
ARG gid=1020

# Add bash for entrypoint
RUN apk add --no-cache bash curl && \
    addgroup -g ${uid} tensorexpert && \
    adduser -u ${gid} -G tensorexpert --home /usr/local/tensorexpert-agents --shell /usr/sbin/nologin -D tensorexpert

# Define workdir
WORKDIR /usr/local/tensorexpert-agents

# Copy app build from build container
COPY --from=APP_BUILD --chown=${uid}:${gid} /usr/local/tensorexpert-agents /usr/local/tensorexpert-agents

# Add user and group with corresponding uid and gid
USER tensorexpert

# Get build mode argument
ARG mode=production

# Install production node modules
RUN NODE_ENV=$mode yarn install

ENTRYPOINT [ "/bin/bash", "entrypoint.sh"]
CMD [ "production" ]