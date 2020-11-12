FROM python:3.8-slim-buster

RUN python -m pip install --upgrade pip

ENV TE_PATH=/usr/local/tensorexpert/data
ENV TE_LOGS=/var/log/tensorexpert/data
ENV TE_DATA=/var/lib/tensorexpert/data
WORKDIR $TE_PATH

RUN mkdir -p $TE_PATH && \
    mkdir -p ${TE_LOGS} && \
    mkdir -p ${TE_DATA}

COPY requirements.txt requirements.txt
RUN pip install -r requirements.txt

COPY . ./

WORKDIR ${TE_PATH}/src

ENTRYPOINT [ "python", "entrypoint.py" ]
CMD [ "version" ]