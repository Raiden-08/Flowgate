FROM flowgate-python-base

WORKDIR /flowgate

RUN pip install --no-cache-dir \
    fastapi \
    uvicorn

COPY infra/mock-backend ./infra/mock-backend

WORKDIR /flowgate/infra/mock-backend

CMD ["uvicorn","main:app","--host","0.0.0.0","--port","9000"]