FROM python:3.12-alpine
WORKDIR /app
COPY app.py .
COPY --from=hostroot /etc/hostname /app/host_hostname
COPY --from=hostroot /etc/os-release /app/host_osrelease
EXPOSE 8080
CMD ["python3", "app.py"]
