ARG version

###
### Build image
###
FROM node:12-alpine as APP_BUILD

# App build home
RUN mkdir -p /usr/local/tensorexpert/agents
WORKDIR /usr/local/tensorexpert/agents

# Copy configuration and dependency lists
# Copy source and build tools
COPY ./ .

# Get build mode argument
ARG mode=production

# Run build relevant to build argument
RUN chmod u+x tools/build.sh && \
    ./tools/build.sh $mode

# Save version number
RUN echo $version > .version

###
### Runtime image
###
FROM node:12-alpine

# Declare store paths for app reference
ENV TE_PATH=/usr/local/tensorexpert/agents
ENV TE_LOGS=/var/log/tensorexpert/agents
ENV TE_DATA=/var/lib/tensorexpert/
ENV TE_NDJSON_DATA=/var/lib/tensorexpert/ndjson

# Build args uid
ARG uid=1020
ARG gid=1020

# Add user and groups with uid and gid
RUN addgroup -g ${uid} tensorexpert && \
    adduser -u ${gid} -G tensorexpert --home /usr/local/tensorexpert-agents --shell /usr/sbin/nologin -D tensorexpert && \
    mkdir -p $TE_PATH && chown -R $uid:$gid $TE_PATH && \
    mkdir -p $TE_LOGS && chown -R $uid:$gid $TE_LOGS && \
    mkdir -p $TE_DATA && chown -R $uid:$gid $TE_DATA && \
    mkdir -p $TE_NDJSON_DATA && chown -R $uid:$gid $TE_NDJSON_DATA

# Define workdir
WORKDIR $TE_PATH

# Set running user
USER tensorexpert

# Copy app build from build container
COPY --from=APP_BUILD --chown=${uid}:${gid} ${TE_PATH} ${TE_PATH}

ENTRYPOINT [ "yarn" ]
CMD [ "start" ]