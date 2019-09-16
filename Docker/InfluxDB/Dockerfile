## EXTENDED FROM INFLUXDB DOCKERFILE ##
FROM buildpack-deps:stretch-curl

# Define the build arguments
ARG INFLUXDB_VERSION
ARG uid
ARG gid

RUN set -ex

# Run installation
RUN ARCH= && dpkgArch="$(dpkg --print-architecture)" && \
    case "${dpkgArch##*-}" in \
      amd64) ARCH='amd64';; \
      arm64) ARCH='arm64';; \
      armhf) ARCH='armhf';; \
      armel) ARCH='armel';; \
      *)     echo "Unsupported architecture: ${dpkgArch}"; exit 1;; \
    esac && \
    wget --no-verbose https://dl.influxdata.com/influxdb/releases/influxdb_${INFLUXDB_VERSION}_${ARCH}.deb.asc && \
    wget --no-verbose https://dl.influxdata.com/influxdb/releases/influxdb_${INFLUXDB_VERSION}_${ARCH}.deb && \
    dpkg -i influxdb_${INFLUXDB_VERSION}_${ARCH}.deb && \
    rm -f influxdb_${INFLUXDB_VERSION}_${ARCH}.deb*

# Copy configuration files
COPY --chown=$uid:$gid influxdb.conf /etc/influxdb/influxdb.conf

# Copy influx backup script
COPY --chown=$uid:$gid influx-backup.sh /etc/cron.daily/
RUN chmod +x /etc/cron.daily/influx-backup.sh

# Create the user and group for the specifid uid and gid
RUN groupmod --gid $uid influxdb && usermod --uid $uid --gid $gid --shell /usr/sbin/nologin influxdb

# Create data and backups dir with new user ownership
RUN mkdir /var/lib/influxdb/data && mkdir /etc/influxdb/backups && \
    chown -R $uid:$gid /var/lib/influxdb /etc/influxdb/backups

# Copy entry point and init-influxdb.sh from repo
COPY entrypoint.sh /entrypoint.sh
COPY init-influxdb.sh /init-influxdb.sh
RUN chmod +x init-influxdb.sh
RUN chmod +x /entrypoint.sh

# Expose port 8086
EXPOSE 8086

# Run as influxdb user, define entry point and entry command
USER influxdb:influxdb
ENTRYPOINT ["/entrypoint.sh"]
CMD ["influxd"]