FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt gunicorn
RUN useradd --create-home --uid 10001 carebridge
COPY --chown=carebridge:carebridge backend/ .
RUN mkdir -p /app/staticfiles && chown carebridge:carebridge /app/staticfiles
USER carebridge
CMD ["gunicorn","config.wsgi:application","--bind","0.0.0.0:8000","--workers","2","--access-logfile","-"]
