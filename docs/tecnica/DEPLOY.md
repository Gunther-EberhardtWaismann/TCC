# Deployment guide

This repository contains a multi-service Python application with a relational database.

## Local development

1. Install the Python dependencies listed in the repository requirements files.
2. Copy `.env.example` to `.env`.
3. Set local database connection values and generate a unique development-only signing secret.
4. Start the development server with `python -m tools.dev_server`.
5. Open the local address printed by the development server.

## Configuration

Use environment variables for database connectivity, authentication mode, service endpoints, signing secrets, logging, and runtime limits. Never commit real credentials, access tokens, production hostnames, tenant identifiers, private certificates, or customer data.

## Production deployment

Deploy only through an environment controlled by the project owner. Use a managed secret store, TLS-protected database connections, least-privilege database accounts, private service networking, and a dedicated identity provider. Keep production resource names, network ranges, credentials, and provider-specific deployment commands outside this repository.

## Verification

Run the automated test suite before deployment. Verify health endpoints, authentication boundaries, service-to-service request signing, database migrations, and access-control behavior in a non-production environment.

## Operations

Keep operational logs free of personal data and credentials. Define retention periods, backups, recovery procedures, and rollback procedures according to the hosting environment's policies.
