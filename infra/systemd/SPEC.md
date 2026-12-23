# Backup timer

The daily timer runs the paired service on the deployment host. The service assumes the checkout at `/opt/customer-connect`, private configuration at `/etc/customer-connect/runtime.env` and a protected backup filesystem at `/var/backups/customer-connect`. Choose paths and operator access during provisioning.
