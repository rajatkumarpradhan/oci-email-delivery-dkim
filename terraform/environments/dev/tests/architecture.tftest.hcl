mock_provider "oci" {}

variables {
  region           = "ap-mumbai-1"
  tenancy_ocid     = "ocid1.tenancy.oc1..tftest"
  compartment_ocid = "ocid1.compartment.oc1..tftest"
  email_domain     = "mail.example.com"
  sender_address   = "noreply@mail.example.com"
  dkim_selector    = "bombay-202612-1"
}

run "domain_set" {
  command = plan
  assert {
    condition     = module.email.test_surface.domain == var.email_domain
    error_message = "email domain must match the configured domain"
  }
}

run "selector_set" {
  command = plan
  assert {
    condition     = module.email.test_surface.selector == var.dkim_selector
    error_message = "DKIM selector must match the configured selector"
  }
}

run "dkim_attached_to_domain" {
  command = apply
  assert {
    condition     = module.email.test_surface.dkim_on_domain
    error_message = "DKIM selector must be attached to the email domain"
  }
}

run "sender_on_domain" {
  command = plan
  assert {
    condition     = endswith(module.email.test_surface.sender, "@${var.email_domain}")
    error_message = "approved sender must be an address on the email domain"
  }
}
