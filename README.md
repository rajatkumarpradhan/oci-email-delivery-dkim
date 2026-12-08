# oci-email-delivery-dkim

Transactional email on **OCI Email Delivery**: a verified email domain, a
**DKIM** signing selector whose key pair OCI generates and holds, and an
approved sender address on the domain. Plus a dependency-free Python auditor
that checks an email delivery configuration JSON against deliverability
guardrails.

## Deployment status (read this first)

Nothing in this repo has been applied to a live OCI tenancy. What has actually
run, in CI and locally:

- 17 Python unit + hygiene tests (`python -m unittest discover -s tests`)
- `terraform fmt -check -recursive`, `init -backend=false`, `validate`
- 4 offline `terraform test` runs against a mocked provider (no cloud calls)

The Python auditor runs offline against JSON documents. The bundled
`audit/sample_email_config.json` is a SIMULATED, hand-written sample, clearly
labeled as such. Real deployment waits on tenancy credentials and explicit
approval; see the bottom of this README.

## Architecture

```
Email domain (mail.example.com)
        |  DKIM selector (OCI-generated key pair)
        |  approved sender (noreply@mail.example.com)
        v
DNS to publish at the registrar: DKIM CNAME, SPF include
```

## Python tool: email domain auditor

`audit/email_domain_auditor.py` validates an email delivery config document:
sender stays on the verified domain, DKIM selector is well formed, no private
key material in the config, an SPF include is planned, and no free-mail
domain is used. Pure standard library, no OCI SDK.

```sh
python audit/email_domain_auditor.py < audit/sample_email_config.json
```

## CI

GitHub Actions (`.github/workflows/ci.yml`) runs the Python test matrix
(3.10-3.12) and the Terraform gates above. Everything runs with no cloud
credentials.

## Real deployment path (not done yet)

1. Fill `terraform/environments/dev/terraform.tfvars` from `.example` (never commit it).
2. `terraform -chdir=terraform/environments/dev init && apply` with your own tenancy.
3. Publish the DKIM CNAME and SPF include the console shows at your DNS provider.
4. Send a test message and verify DKIM-Signature passes.
5. Only after a verified `apply` may anyone claim this is deployed. No Oracle
   confidential code or customer data is used anywhere in this repo.
