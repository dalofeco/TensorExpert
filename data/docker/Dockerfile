FROM python:3.8-slim-buster

RUN python -m pip install --upgrade pip

ARG HOME_DIR=/usr/local/tensorexpert-data
ARG uid=1020
ARG gid=1020

WORKDIR $HOME_DIR

RUN mkdir -p $HOME_DIR && \
  groupadd --gid $gid tensorexpert && \
  useradd --create-home --shell /usr/sbin/nologin --uid $uid --gid $gid tensorexpert && \
  mkdir -p ${HOME_DIR}/logs && \
  mkdir -p ${HOME_DIR}/h5py && \
  chown -R $uid:$gid ${HOME_DIR}

COPY --chown=$uid:$gid requirements.txt requirements.txt
RUN pip install -r requirements.txt

COPY --chown=$uid:$gid . ./

WORKDIR ${HOME_DIR}/src

USER tensorexpert:tensorexpert

ENTRYPOINT [ "python", "entrypoint.py" ]
CMD [ "version" ]