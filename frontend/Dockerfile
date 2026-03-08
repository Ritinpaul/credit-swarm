FROM node:20-slim

WORKDIR /app

# Install dependencies first for better caching
COPY package*.json ./
RUN npm install

# Copy source
COPY . .

EXPOSE 5173

# Expose host to allow external connections (like from localhost)
CMD ["npm", "run", "dev", "--", "--host"]
