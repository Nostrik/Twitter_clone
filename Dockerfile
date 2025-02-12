FROM python:3.10
LABEL authors="Maksim"

WORKDIR /app

COPY t_requirements.txt .

RUN pip install --no-cache-dir -r t_requirements.txt

COPY api_twr_cln /app/api_twr_cln
COPY tests /app/tests
COPY media /app/media

COPY wait-for-it.sh /usr/local/bin/wait-for-it
RUN chmod +x /usr/local/bin/wait-for-it

