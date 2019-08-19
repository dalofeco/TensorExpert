FROM python:3.7

# Define the build arguments (user and group ids)
ARG uid
ARG gid

# Define the dir for app
ENV APP /home/tensorexpert/TensorExpert/

# Create the directory and set as working dir
RUN mkdir $APP && chown -R $uid:guid $APP
WORKDIR $APP

# Create the user and group for the specifid uid and gid
RUN groupadd --gid $gid tensorexpert && useradd --create-home --shell /usr/sbin/nologin --uid $uid --gid $gid tensorexpert
USER tensorexpert:tensorexpert

# Copy requirements
COPY --chown=$uid:$gid  requirements-agents.txt .
RUN pip install --user -r requirements-agents.txt

# Copy codebase
COPY --chown=$uid:$gid  . ./

# Expose HTTPS port
EXPOSE 8726

# Define entry point for app
CMD [ "python", "startAgents.py" ]