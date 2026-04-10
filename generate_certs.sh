#!/bin/bash
echo "Generating local Self-Signed SSL Certificates for testing..."
mkdir -p ./nginx/certs
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout ./nginx/certs/server.key \
  -out ./nginx/certs/server.crt \
  -subj "/C=US/ST=State/L=City/O=Organization/CN=localhost"
echo "Certificates generated successfully in ./nginx/certs/"
