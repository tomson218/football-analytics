FROM node:26-alpine
WORKDIR /app

COPY package.json pnpm-lock.yaml ./
# Node 26 does not include corepack
RUN npm install -g pnpm@12.23.0 && pnpm install --frozen-lockfile

COPY . .

EXPOSE 5173
CMD ["pnpm", "run", "dev", "--host", "0.0.0.0"]