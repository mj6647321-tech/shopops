FROM python:3.12-slim
WORKDIR /tests
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY *.py ./
CMD ["pytest", "-v", "-p", "no:cacheprovider", "--junitxml=/reports/functional.xml", "--html=/reports/functional.html", "--self-contained-html"]
