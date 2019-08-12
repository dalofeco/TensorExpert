FROM python:3.7

# Define the dir for app
ENV APP /home/tensorexpert/TensorExpert/

# Define the build arguments (user and group ids)
ARG uid
ARG gid

# Create the user and group for the specifid uid and gid
RUN groupadd --gid $gid tensorexpert
RUN useradd --create-home --shell /usr/sbin/nologin --uid $uid --gid $gid tensorexpert
USER tensorexpert:tensorexpert

# Create the directory and set as working dir
RUN mkdir $APP
WORKDIR $APP

# Copy requirements
COPY --chown=$uid:$gid  requirements-agents.txt .
RUN pip install --user -r requirements-agents.txt

## Switch to root for pip install
#USER root:root
#
## Switch back to tensorexpert user
#USER tensorexpert:tensorexpert

# Copy codebase
COPY --chown=$uid:$gid Agents ./Agents/
COPY --chown=$uid:$gid  Constants ./Constants/
COPY --chown=$uid:$gid  Databases ./Databases/
COPY --chown=$uid:$gid  Logs ./Logs/
COPY --chown=$uid:$gid  utils ./utils/

RUN mkdir ./WebInterface
COPY --chown=$uid:$gid  WebInterface/secure ./WebInterface/secure/

COPY --chown=$uid:$gid  README.md .
COPY --chown=$uid:$gid  startAgents.py .

# Expose HTTPS port
EXPOSE 8726

# Define entry point for app
CMD [ "python", "startAgents.py" ]