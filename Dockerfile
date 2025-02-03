FROM python:3.10
LABEL authors="Maksim"

WORKDIR /api_twr_cln

COPY t_requirements.txt .

RUN pip install --no-cache-dir -r t_requirements.txt

COPY api_twr_cln .
COPY tests .
