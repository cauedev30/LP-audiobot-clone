# Página estática servida pelo nginx, sem etapa de build.
FROM nginx:alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY index.html robots.txt /usr/share/nginx/html/
COPY lp/ /usr/share/nginx/html/lp/
EXPOSE 80
