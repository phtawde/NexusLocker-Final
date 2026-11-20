# File: Dockerfile
# Description: Frontend docker build instructions
# Author: Prashant Tawde

FROM node:22-bookworm-slim AS base

WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY . .

# Vite with live reload so the container doesn't need to be restarted for changes
FROM base AS development

EXPOSE 5173

CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0", "--port", "5173", "--strictPort"]

# Build the production frontend
FROM base AS build

RUN npm run build

# Serve the built files with Nginx
FROM nginx:stable-alpine AS production

COPY --from=build /app/dist/ /usr/share/nginx/html/
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80