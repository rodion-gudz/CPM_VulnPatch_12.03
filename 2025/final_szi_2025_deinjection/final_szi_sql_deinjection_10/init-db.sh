#!/bin/sh

echo "Waiting for MySQL to start..."
while ! mariadb-admin ping -h localhost --silent; do
    sleep 1
done

echo "Database initialization completed."

exit 0