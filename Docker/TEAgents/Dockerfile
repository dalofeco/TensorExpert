FROM python:3.7

# Define the working dir for app
ENV APP /TensorExpert/
RUN mkdir $APP
WORKDIR $APP

# Copy and install python requirements
COPY requirements-agents.txt .
RUN pip install -r requirements-agents.txt

# Copy codebase
COPY Agents ./Agents/
COPY Constants ./Constants/
COPY Databases ./Databases/
COPY Logs ./Logs/
COPY utils ./utils/

RUN mkdir ./WebInterface
COPY WebInterface/secure ./WebInterface/secure/

COPY README.md .
COPY startAgents.py .

# Expose HTTPS port
EXPOSE 443

# Define entry point for app
CMD [ "python", "startAgents.py" ]