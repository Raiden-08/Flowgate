FROM flowgate-python-base

WORKDIR /flowgate

COPY apps/gateway/requirements.txt ./requirements.txt

RUN pip install --no-cache-dir -r requirements.txt

COPY shared ./shared

COPY apps/gateway ./apps/gateway

WORKDIR /flowgate/apps/gateway

CMD ["uvicorn","app.main:app","--host","0.0.0.0","--port","8000"]