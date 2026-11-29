FROM python:3.11-slim
WORKDIR /app
COPY server/requirements.txt server/requirements.txt
RUN pip install --no-cache-dir -r server/requirements.txt
COPY server/*.py server/*.toml server/
# The owner-voice model (about 26 MB), checked against settings.toml.
RUN cd server && python fetch_model.py
COPY server/web server/web
COPY server/prompts server/prompts
COPY docs/spoken-kannada-guide.md docs/
WORKDIR /app/server
EXPOSE 7860
CMD ["python", "bot.py"]
