set -eu
docker info --format 'driver={{.CgroupDriver}} version={{.CgroupVersion}} memory={{.MemoryLimit}} cpu-quota={{.CPUCfsQuota}} pids={{.PidsLimit}}'
docker image inspect --format '{{join .RepoDigests " "}}' wordpress:7.0-php8.3-apache mariadb:11.4
