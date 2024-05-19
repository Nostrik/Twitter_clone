FROM python:3.11
LABEL authors="maksim"

RUN apt-get update
RUN apt-get upgrade -y
#RUN apt-get install -y python3-dev
RUN apt-get install -y --fix-missing python3-dev
RUN rm -rf /var/lib/apt/lists/*

COPY requirements.txt /app/
RUN pip install -r /app/requirements.txt
RUN pip install python-multipart

COPY schemas.py /app/
WORKDIR /app

#CMD ["nodemon", "app.py"]
#CMD ["uvicorn", "app:app", "--reload"]