FROM node:26-alpine

RUN npm install -g serve@14.2.8

WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY . .

ARG VITE_API_URL
RUN npm run build

EXPOSE 8080

CMD ["serve", "-s", "dist", "-l", "8080"]
