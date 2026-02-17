FROM node:18-alpine

WORKDIR /app

COPY package.json package-lock.json* ./
RUN npm install

COPY . .

RUN npm run build

RUN npm install -g serve

EXPOSE 3000

CMD ["serve", "-s", "dist", "-l", "3000"]


### Change 2 — Fix `backend/requirements.txt`

# Open `backend/requirements.txt`. Remove these two lines:
# ```
# django==4.2.7
# django-cors-headers==4.3.1