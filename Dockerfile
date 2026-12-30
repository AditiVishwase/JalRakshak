FROM node:22-slim AS frontend
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY index.html vite.config.js main.jsx App.jsx NetworkMap.jsx api.js styles.css ./
RUN npm run build

FROM python:3.12-slim
WORKDIR /app
COPY Backend/backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY Backend ./Backend
COPY --from=frontend /app/dist ./dist
CMD ["sh", "-c", "exec uvicorn app.main:app --app-dir Backend/backend --host 0.0.0.0 --port ${PORT:-8000}"]
