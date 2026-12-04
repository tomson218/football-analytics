FROM node:26-alpine AS dependencies
WORKDIR /app

COPY package.json pnpm-lock.yaml ./
# Node 26 does not include corepack
RUN npm install -g pnpm@12.23.0 && pnpm install --frozen-lockfile

COPY . .

# docker compose mounts the source code and runs the Vite dev server
FROM dependencies AS development
EXPOSE 5173
CMD ["pnpm", "run", "dev", "--host", "0.0.0.0"]

# Vite writes the API address into the bundle, so it is fixed at build time
FROM dependencies AS build
ARG VITE_API_URL=http://localhost:8080
ENV VITE_API_URL=$VITE_API_URL
RUN pnpm build

# Published by CD to ghcr.io: the built files served by nginx
FROM nginx:stable-alpine AS production
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
