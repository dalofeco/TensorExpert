FROM influxdb:latest
COPY influxdb.conf /etc/influxdb/influxdb.conf

# Define the build arguments (user and group ids)
ARG uid
ARG gid

USER root

# Create the user and group for the specifid uid and gid
RUN groupmod --gid $uid influxdb
RUN usermod --uid $uid --gid $gid --shell /usr/sbin/nologin influxdb
USER influxdb:influxdb

EXPOSE 8086