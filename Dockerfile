FROM python:3.12-alpine
RUN python3 -c 'import socket
for p in [22,80,443,2019,2375,2376,5000,8080,8000]:
    s=socket.socket(); s.settimeout(1); r=s.connect_ex(("127.0.0.1",p)); print("PORT",p,"open" if r==0 else "closed",flush=True); s.close()
print("HOSTNAME",flush=True)
import os; print("HOST",socket.gethostname(),flush=True)'
WORKDIR /app
COPY app.py .
EXPOSE 8080
CMD ["python3", "app.py"]
