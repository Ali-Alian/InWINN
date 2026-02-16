FROM node:18-alpine

WORKDIR /app

COPY package.json package-lock.json* ./
RUN npm install

COPY . .

RUN npm run build

RUN npm install -g serve

# Dockerfile (snippet)
EXPOSE 3000
CMD ["sh", "-c", "serve -s dist -l tcp://0.0.0.0:${PORT:-3000}"]



### Change 2 — Fix `backend/requirements.txt`

# Open `backend/requirements.txt`. Remove these two lines:
# ```
# django==4.2.7
# django-cors-headers==4.3.1