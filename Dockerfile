FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com
COPY main.py .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8056"]