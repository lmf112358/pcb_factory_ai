FROM golang:1.21-alpine

WORKDIR /app

# Install dependencies
RUN apk add --no-cache git

# Copy go mod files
COPY services/config-service/go.mod services/config-service/go.sum ./
RUN go mod download

# Copy service code
COPY services/config-service/ .

# Build
RUN go build -o config-service app/main.go

EXPOSE 8006

CMD ["./config-service"]