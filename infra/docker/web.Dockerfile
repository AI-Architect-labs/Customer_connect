FROM node:22-alpine@sha256:4e5e4d771c83a7427bf92fa7706b43a3bb0e0374ff2583319a4af2e46e05e694 AS builder
ENV NEXT_TELEMETRY_DISABLED=1 NEXT_STANDALONE=1
WORKDIR /web
COPY apps/frontend/package*.json ./
RUN npm ci --no-audit --no-fund
COPY apps/frontend/ .
RUN mkdir -p public && npm run build

FROM node:22-alpine@sha256:4e5e4d771c83a7427bf92fa7706b43a3bb0e0374ff2583319a4af2e46e05e694
WORKDIR /web
ENV NODE_ENV=production HOSTNAME=0.0.0.0 PORT=3000 NEXT_TELEMETRY_DISABLED=1
COPY --from=builder --chown=node:node /web/.next/standalone ./
COPY --from=builder --chown=node:node /web/.next/static ./.next/static
COPY --from=builder --chown=node:node /web/public ./public
USER node
ARG RELEASE
LABEL org.opencontainers.image.version=$RELEASE
EXPOSE 3000
CMD ["node","server.js"]
