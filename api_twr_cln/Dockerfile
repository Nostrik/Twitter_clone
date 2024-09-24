FROM python:3.11
LABEL authors="maksim"

RUN apt-get update
RUN apt-get upgrade -y
#RUN apt-get install -y python3-dev
RUN apt-get install -y --fix-missing python3-dev
RUN rm -rf /var/lib/apt/lists/*

COPY requirements.txt /api_twr_cln/
RUN pip install -r /api_twr_cln/requirements.txt
RUN pip install python-multipart

COPY schemas.py /api_twr_cln/
WORKDIR /api_twr_cln

#CMD ["nodemon", "api_twr_cln.py"]
#CMD ["uvicorn", "api_twr_cln:api_twr_cln", "--reload"]