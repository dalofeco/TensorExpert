FROM python:3.8-slim-buster

COPY requirements.txt requirements.txt

RUN apt-get update && \
    apt-get install -y libatlas3-base build-essential make gcc && \ 
    python -m pip install --upgrade pip && \
    pip install -r requirements.txt && \
    apt-get remove -y --purge make gcc build-essential && \
    apt-get autoremove -y && \
    rm -rf /var/lib/apt/lists/*

ENV TE_PATH=/usr/local/tensorexpert/data
ENV TE_LOGS=/var/log/tensorexpert/data
ENV TE_DATA=/var/lib/tensorexpert
ENV TE_NDJSON_DATA=/var/lib/tensorexpert/ndjson
ENV TE_HDF5_DATA=/var/lib/tensorexpert/hdf5

WORKDIR $TE_PATH

RUN mkdir -p $TE_PATH && \
    mkdir -p ${TE_LOGS} && \
    mkdir -p ${TE_DATA} && \
    mkdir -p ${TE_NDJSON_DATA} && \
    mkdir -p ${TE_HDF5_DATA}

COPY . ./

WORKDIR ${TE_PATH}/src

ENTRYPOINT [ "python", "entrypoint.py" ]
CMD [ "version" ]