FROM grafana/grafana:latest

# Define the build arguments (user and group ids)
ARG uid
ARG gid

# Run as root user
USER root

# Create the user and group for the specifid uid and gid
#RUN apk --no-cache add shadow
RUN groupmod --gid $gid grafana
RUN usermod --uid $uid --gid $gid --shell /usr/sbin/nologin grafana
RUN chown -R grafana:grafana /var/lib/grafana

# Switch to grafana user
USER grafana:grafana

EXPOSE 3000
