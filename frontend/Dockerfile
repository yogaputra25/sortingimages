FROM node:20-alpine AS build
ARG API_BASE_URL=http://localhost:8000
ENV API_BASE_URL=$API_BASE_URL
WORKDIR /app
COPY package.json ./
RUN npm install
COPY . .
RUN npm run generate

FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 3000
CMD ["nginx", "-g", "daemon off;"]
