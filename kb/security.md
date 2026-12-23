# OrbitPSA security and compliance overview (fictional)

## S-01 Certifications
OrbitPSA holds a SOC 2 Type II report, renewed annually, and is ISO 27001 certified. Reports are shared under NDA through the trust portal.

## S-02 Encryption
Data is encrypted in transit with TLS 1.2 or higher and at rest with AES-256. Encryption keys are managed in a cloud key management service and rotated annually.

## S-03 Authentication
Single sign-on via SAML 2.0 is supported with Okta, Azure AD (Entra ID) and Google Workspace. SCIM provisioning is supported on Enterprise plans. Password logins require at least 12 characters and support multi-factor authentication.

## S-04 Access control
Role-based access control with custom roles. Customer users see only their own project portals. Internal employee access to customer data requires a support ticket, is time-limited and is logged.

## S-05 Hosting and backups
The platform is hosted on AWS in multiple availability zones. Backups are taken daily, encrypted, and retained for 35 days. Recovery point objective is 24 hours and recovery time objective is 8 hours.

## S-06 Vulnerability management
An independent penetration test is performed every year. Critical vulnerabilities are remediated within 7 days and high within 30 days. Dependencies are scanned continuously.

## S-07 Data retention and deletion
Customer data is retained for the life of the contract. On termination, data is exported on request and deleted within 30 days, including from backups after the backup retention window.

## S-08 Privacy
OrbitPSA acts as a data processor and signs a data processing agreement (DPA) with standard contractual clauses for EU transfers. A list of sub-processors is published on the trust portal.

## S-09 Audit logs
Admin and security events are logged and available to Enterprise customers in the admin console for 12 months, with export to a SIEM via API.

## S-10 Incident response
A documented incident response plan is tested annually. Customers are notified of a confirmed security incident affecting their data within 72 hours.
