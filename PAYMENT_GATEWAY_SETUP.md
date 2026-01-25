# Payment Gateway Configuration Guide

This guide explains how to configure Paystack and Flutterwave secret keys for the APEX Education Management System.

## Overview

The system supports two methods for configuring payment gateway keys:

1. **Global Configuration** (via `.env` file) - Applies to all tenants as a fallback
2. **Per-Tenant Configuration** (via database) - Each tenant can have their own keys

The system checks tenant-specific settings first, then falls back to global settings.

## Method 1: Global Configuration (Recommended for Single-Tenant)

Add the following environment variables to your `.env` file:

```bash
# Paystack Configuration
PAYSTACK_SECRET_KEY=sk_test_xxxxxxxxxxxxxxxxxxxxx  # Test key
PAYSTACK_PUBLIC_KEY=pk_test_xxxxxxxxxxxxxxxxxxxxx   # Test key (optional, for frontend)
PAYSTACK_SECRET_KEY=sk_live_xxxxxxxxxxxxxxxxxxxxx   # Production key
PAYSTACK_PUBLIC_KEY=pk_live_xxxxxxxxxxxxxxxxxxxxx  # Production key (optional)

# Flutterwave Configuration
FLUTTERWAVE_SECRET_KEY=FLWSECK_TEST-xxxxxxxxxxxxxxxxxxxxx  # Test key
FLUTTERWAVE_PUBLIC_KEY=FLWPUBK_TEST-xxxxxxxxxxxxxxxxxxxxx # Test key (optional)
FLUTTERWAVE_SECRET_KEY=FLWSECK-xxxxxxxxxxxxxxxxxxxxx      # Production key
FLUTTERWAVE_PUBLIC_KEY=FLWPUBK-xxxxxxxxxxxxxxxxxxxxx     # Production key (optional)
```

### Getting Your API Keys

#### Paystack
1. Sign up at [https://paystack.com](https://paystack.com)
2. Go to **Settings** → **API Keys & Webhooks**
3. Copy your **Secret Key** (starts with `sk_test_` for test, `sk_live_` for production)
4. Copy your **Public Key** (starts with `pk_test_` for test, `pk_live_` for production)

#### Flutterwave
1. Sign up at [https://flutterwave.com](https://flutterwave.com)
2. Go to **Settings** → **API Keys**
3. Copy your **Secret Key** (starts with `FLWSECK_TEST-` for test, `FLWSECK-` for production)
4. Copy your **Public Key** (starts with `FLWPUBK_TEST-` for test, `FLWPUBK-` for production)

### Environment Variables Format

The `.env` file should look like this:

```bash
# ... other configuration ...

# Payment Gateways
PAYSTACK_SECRET_KEY=sk_test_your_test_secret_key_here
PAYSTACK_PUBLIC_KEY=pk_test_your_test_public_key_here

FLUTTERWAVE_SECRET_KEY=FLWSECK_TEST-your_test_secret_key_here
FLUTTERWAVE_PUBLIC_KEY=FLWPUBK_TEST-your_test_public_key_here
```

**Important Security Notes:**
- Never commit your `.env` file to version control
- Use test keys for development
- Use production keys only in production environments
- Keep your secret keys secure - they have full access to your payment account

## Method 2: Per-Tenant Configuration (Multi-Tenant)

For multi-tenant setups where each institution needs their own payment gateway keys, you can configure keys per tenant via the API or admin panel.

### Setting Tenant Payment Keys via API

```bash
# Set Paystack secret key for a tenant
POST /api/v1/tenants/{tenant_id}/settings
{
  "key": "paystack_secret_key",
  "value": {
    "value": "sk_test_xxxxxxxxxxxxxxxxxxxxx"
  }
}

# Set Flutterwave secret key for a tenant
POST /api/v1/tenants/{tenant_id}/settings
{
  "key": "flutterwave_secret_key",
  "value": {
    "value": "FLWSECK_TEST-xxxxxxxxxxxxxxxxxxxxx"
  }
}
```

### Enabling Payment Gateways per Tenant

```bash
# Enable Paystack for a tenant
PUT /api/v1/tenants/{tenant_id}/features/payment_paystack
{
  "enabled": true
}

# Enable Flutterwave for a tenant
PUT /api/v1/tenants/{tenant_id}/features/payment_flutterwave
{
  "enabled": true
}
```

## Configuration Priority

The system checks for payment gateway keys in this order:

1. **Tenant-specific settings** (from database) - `paystack_secret_key`, `flutterwave_secret_key`
2. **Global environment variables** - `PAYSTACK_SECRET_KEY`, `FLUTTERWAVE_SECRET_KEY`

If neither is found, payment initialization will fail with: `"Paystack not configured for this tenant"` or `"Flutterwave not configured for this tenant"`

## Testing Your Configuration

### 1. Check if keys are loaded

```bash
# Check backend logs after startup
docker-compose logs backend | grep -i paystack
docker-compose logs backend | grep -i flutterwave
```

### 2. Test Payment Initialization

```bash
# Test Paystack payment
POST /api/v1/payments/initiate
{
  "invoice_id": "your-invoice-id",
  "amount": 1000.00,
  "gateway": "paystack",
  "email": "test@example.com"
}

# Test Flutterwave payment
POST /api/v1/payments/initiate
{
  "invoice_id": "your-invoice-id",
  "amount": 1000.00,
  "gateway": "flutterwave",
  "email": "test@example.com"
}
```

### 3. Verify Payment Callback

After a test payment, verify the callback is working:

```bash
POST /api/v1/payments/verify
{
  "reference": "APEX-invoice-id-amount",
  "gateway": "paystack"
}
```

## Production Deployment

### Docker Compose

When using Docker Compose, ensure your `.env` file is properly mounted:

```yaml
backend:
  env_file:
    - .env
  environment:
    - PAYSTACK_SECRET_KEY=${PAYSTACK_SECRET_KEY}
    - FLUTTERWAVE_SECRET_KEY=${FLUTTERWAVE_SECRET_KEY}
```

### Environment Variables in Production

For production deployments, use environment variables or secrets management:

**Docker:**
```bash
docker run -e PAYSTACK_SECRET_KEY=sk_live_xxx \
           -e FLUTTERWAVE_SECRET_KEY=FLWSECK-xxx \
           apex-backend
```

**Kubernetes:**
```yaml
env:
  - name: PAYSTACK_SECRET_KEY
    valueFrom:
      secretKeyRef:
        name: payment-secrets
        key: paystack-secret-key
  - name: FLUTTERWAVE_SECRET_KEY
    valueFrom:
      secretKeyRef:
        name: payment-secrets
        key: flutterwave-secret-key
```

## Security Best Practices

1. **Never expose secret keys in:**
   - Frontend code
   - Public repositories
   - Logs or error messages
   - Client-side JavaScript

2. **Use different keys for:**
   - Development (test keys)
   - Staging (test keys)
   - Production (live keys)

3. **Rotate keys regularly:**
   - Change keys if compromised
   - Use key versioning if supported
   - Monitor for unauthorized access

4. **Restrict API key permissions:**
   - Use the minimum required permissions
   - Enable IP whitelisting if available
   - Monitor API usage

5. **Use webhook verification:**
   - Always verify webhook signatures
   - Use HTTPS for webhook endpoints
   - Validate payment amounts and references

## Troubleshooting

### Error: "Paystack not configured for this tenant"

**Solution:**
1. Check if `PAYSTACK_SECRET_KEY` is set in `.env`
2. Verify the tenant has `paystack_secret_key` setting in database
3. Ensure the key format is correct (starts with `sk_test_` or `sk_live_`)

### Error: "Flutterwave not configured for this tenant"

**Solution:**
1. Check if `FLUTTERWAVE_SECRET_KEY` is set in `.env`
2. Verify the tenant has `flutterwave_secret_key` setting in database
3. Ensure the key format is correct (starts with `FLWSECK_TEST-` or `FLWSECK-`)

### Error: "Payment initialization failed"

**Possible causes:**
- Invalid API key format
- Expired or revoked API key
- Network connectivity issues
- Invalid payment amount or currency

**Solution:**
1. Verify API keys are correct
2. Check gateway API status
3. Review backend logs for detailed error messages
4. Test with gateway's test credentials

## Support

For issues with:
- **Paystack**: [https://paystack.com/docs/support](https://paystack.com/docs/support)
- **Flutterwave**: [https://flutterwave.com/us/support](https://flutterwave.com/us/support)
- **APEX System**: Check application logs or contact your system administrator
