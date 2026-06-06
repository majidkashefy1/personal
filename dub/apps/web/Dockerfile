FROM node:20-alpine

WORKDIR /app

# install pnpm
RUN corepack enable

COPY . .

WORKDIR /app/apps/web

RUN pnpm install
RUN pnpm build

EXPOSE 3000

CMD ["pnpm", "start"]