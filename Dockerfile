FROM python:3.12-alpine
WORKDIR /app
COPY app.py .
RUN --mount=type=cache,id=twc1,target=/c sh -c 'echo BACK-$(date +%s) >> /c/log; cat /c/log > /app/cacheout.txt'
EXPOSE 8080
CMD ["python3", "app.py"]
