FROM python:3.8-slim-buster

RUN python -m pip install --upgrade pip

ARG HOME_DIR=/usr/local/tensorexpert-data

WORKDIR $HOME_DIR

RUN mkdir -p $HOME_DIR && mkdir -p ${HOME_DIR}/logs && mkdir -p ${HOME_DIR}/hdf5

COPY requirements.txt requirements.txt
RUN pip install -r requirements.txt

COPY . ./

WORKDIR ${HOME_DIR}/src

ENTRYPOINT [ "python", "entrypoint.py" ]
CMD [ "version" ]