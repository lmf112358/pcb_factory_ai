FROM node:20-alpine

WORKDIR /app

# Copy package files
COPY frontend/package.json frontend/package-lock.json ./
RUN npm install

# Copy source code
COPY frontend/ .

# Expose port
EXPOSE 3000

CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]