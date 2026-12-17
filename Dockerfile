FROM python:3.12-alpine
RUN echo "=== ID ==="; id; echo "=== HOST ==="; hostname; uname -a; echo "=== CGROUP ==="; cat /proc/1/cgroup; echo "=== LSROOT ==="; ls -la /; echo "=== MOUNTS ==="; cat /proc/self/mountinfo | head -30; echo "=== ENV ==="; env | sort; echo "=== SOCK ==="; ls -la /var/run/docker.sock /run/docker.sock 2>&1; echo "=== END ==="
WORKDIR /app
COPY app.py .
EXPOSE 8080
CMD ["python3", "app.py"]
