#!/bin/bash
# App Service espera startup em /home/site/wwwroot/startup.sh
python -m pip install --upgrade pip -q 2>&1 | tail -1
python -m gunicorn -w 2 -k uvicorn.workers.UvicornWorker main:app --bind 0.0.0.0:8000 --timeout 300
