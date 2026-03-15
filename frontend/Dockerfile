# 1. Build stage
FROM node:18-alpine AS build

WORKDIR /app

# Копируем package.json и package-lock.json и ставим зависимости
COPY package*.json ./
RUN npm install

# Копируем весь фронт
COPY . .

# Собираем фронт (Vite или CRA)
RUN npm run build

# 2. Production stage — отдаём статику через nginx
FROM nginx:alpine

# Копируем сборку в nginx
COPY --from=build /app/dist /usr/share/nginx/html

# Открываем порт
EXPOSE 80

# Запуск nginx
CMD ["nginx", "-g", "daemon off;"]