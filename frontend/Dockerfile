# 1. Use Debian-based Node image
FROM node:20-bullseye AS builder

# 2. Set working directory
WORKDIR /app

# 3. Copy package.json and lock file
COPY package.json package-lock.json* ./

# 4. Install dependencies (clean and deterministic)
RUN npm ci

# 5. Copy source code
COPY . .

# 6. Build Vite app
RUN npm run build

# 7. Serve built files
FROM node:20-bullseye
WORKDIR /app
RUN npm install -g serve
COPY --from=builder /app/dist ./dist

EXPOSE 3000
CMD ["serve", "-s", "dist", "-l", "3000"]

# # 1. Use Node image
# FROM node:20-alpine AS builder

# # 2. Set working directory
# WORKDIR /app

# # 3. Copy package.json + package-lock.json (or pnpm-lock.yaml if you use pnpm)
# COPY package.json package-lock.json* ./

# # 4. Install dependencies
# RUN npm install

# # 5. Copy all source files
# COPY . .

# # 6. Build React frontend and backend
# RUN npm run build

# # 7. Final stage — serve the app
# FROM node:20-alpine

# WORKDIR /app

# # Install serve (used to serve static dist folder)
# RUN npm install -g serve


# COPY --from=builder /app/dist ./dist

# # Expose port your Express server listens on (likely 3000)
# EXPOSE 3000

# # Start the static file server
# CMD ["serve", "-s", "dist", "-l", "3000"]
# # Run the server
# # CMD ["npm", "run", "start"]
