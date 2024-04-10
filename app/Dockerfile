FROM python:3.11
LABEL authors="maksim"

RUN apt-get update && apt-get upgrade && apt-get install -y python3-dev \
    && rm -rf /var/lib/apt/lists/* \
RUN apt-get update && apt-get install -y entr

COPY requirements.txt /app/
RUN pip install -r /app/requirements.txt

#COPY app.py /app/
WORKDIR /app

#CMD ["nodemon", "app.py"]
#CMD ["uvicorn", "app:app", "--reload"]