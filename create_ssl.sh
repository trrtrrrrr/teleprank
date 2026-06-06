export SSL_CERT=webhook_cert.pem
export SSL_PRIV=webhook_pkey.pem
export DOMAIN_NAME_OR_IP=YOUR_IP
openssl req -newkey rsa:2048 -sha256 -nodes -keyout "${SSL_PRIV}" -x509 -days 365 -out "${SSL_CERT}" \
-subj "/C=US/ST=Oregon/L=Portland/O=Company Name/OU=Org/CN=${DOMAIN_NAME_OR_IP}"


