# Build from the workspace root: docker build -f infrastructure/docker/web.Dockerfile .
FROM node:22-trixie-slim AS build
WORKDIR /app
ENV NEXT_TELEMETRY_DISABLED=1
RUN npm install -g pnpm@10.28.0
COPY package.json pnpm-lock.yaml pnpm-workspace.yaml tsconfig.base.json ./
COPY apps/web/package.json apps/web/
COPY packages/schemas/package.json packages/schemas/
COPY packages/design-system/package.json packages/design-system/
RUN pnpm install --frozen-lockfile
COPY apps/web apps/web
COPY packages/schemas packages/schemas
COPY packages/design-system packages/design-system
RUN pnpm --filter @studio/web build

FROM node:22-trixie-slim
WORKDIR /app
ENV NODE_ENV=production HOSTNAME=0.0.0.0 PORT=3000
COPY --from=build --chown=node:node /app/apps/web/.next/standalone ./
COPY --from=build --chown=node:node /app/apps/web/.next/static apps/web/.next/static
USER node
EXPOSE 3000
CMD ["node", "apps/web/server.js"]
