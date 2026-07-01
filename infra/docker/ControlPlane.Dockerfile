FROM flowgate-python-base

WORKDIR /flowgate

COPY apps/control-plane/requirements.txt ./requirements.txt

RUN pip install --no-cache-dir -r requirements.txt

COPY shared ./shared

COPY apps/control-plane ./apps/control-plane

WORKDIR /flowgate/apps/control-plane

CMD ["uvicorn","app.main:app","--host","0.0.0.0","--port","8001"]