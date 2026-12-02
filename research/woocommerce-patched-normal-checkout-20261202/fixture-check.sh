date -u
for name in php wp mysqld mariadbd mysql; do command -v "$name" || echo "$name absent from PATH"; done
docker --host=unix:///var/run/docker.sock image ls
docker pull wordpress:7.0-php8.3-apache
