FROM node:18-alpine

WORKDIR /app

COPY package.json package-lock.json* ./
RUN npm install

COPY . .

# Build the React app for production
RUN npm run build

# Install serve to host the built website
RUN npm install -g serve

# Expose the new correct port
EXPOSE 8080

# Serve the app on the dynamic PORT falling back to 8080
CMD ["sh", "-c", "serve -s dist -l tcp://0.0.0.0:${PORT:-8080}"]