FROM flowgate-python-base

WORKDIR /flowgate

COPY apps/analytics-worker/requirements.txt ./requirements.txt

RUN pip install --no-cache-dir -r requirements.txt

COPY shared ./shared

COPY apps/analytics-worker ./apps/analytics-worker

WORKDIR /flowgate/apps/analytics-worker

CMD ["python", "app/main.py"]