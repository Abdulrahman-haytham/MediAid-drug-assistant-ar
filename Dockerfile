FROM node:20-alpine AS deps

WORKDIR /app

ARG PNPM_VERSION=9.15.9
ARG NPM_REGISTRY=https://registry.npmmirror.com/
RUN apk add --no-cache curl \
  && curl -fsSL "https://github.com/pnpm/pnpm/releases/download/v${PNPM_VERSION}/pnpm-linuxstatic-x64" -o /usr/local/bin/pnpm \
  && chmod +x /usr/local/bin/pnpm \
  && ln -sf /usr/local/bin/pnpm /usr/local/bin/pnpx
COPY package.json pnpm-lock.yaml ./
RUN pnpm config set registry $NPM_REGISTRY \
  && pnpm config set network-timeout 600000 \
  && pnpm config set fetch-retries 5 \
  && pnpm config set fetch-retry-mintimeout 20000 \
  && pnpm config set fetch-retry-maxtimeout 120000
RUN pnpm install

FROM node:20-alpine AS builder

WORKDIR /app

COPY --from=deps /usr/local/bin/pnpm /usr/local/bin/pnpm
COPY --from=deps /usr/local/bin/pnpx /usr/local/bin/pnpx

COPY --from=deps /app/node_modules ./node_modules
COPY . .
RUN pnpm run build

FROM node:20-alpine AS runner

WORKDIR /app

ENV NODE_ENV=production

COPY --from=deps /usr/local/bin/pnpm /usr/local/bin/pnpm
COPY --from=deps /usr/local/bin/pnpx /usr/local/bin/pnpx

COPY package.json pnpm-lock.yaml ./
COPY --from=deps /app/node_modules ./node_modules
RUN pnpm prune --prod
COPY --from=builder /app/dist ./dist

EXPOSE 3000

CMD ["pnpm", "run", "start:prod"]
