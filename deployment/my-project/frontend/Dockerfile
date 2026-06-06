FROM node:20-alpine

WORKDIR /app

COPY package*.json ./
RUN npm install

COPY . .

EXPOSE 5173

# The --host flag allows Vite to respond to connections outside its container (via NGINX)
CMD ["npm", "run", "dev", "--", "--host"]