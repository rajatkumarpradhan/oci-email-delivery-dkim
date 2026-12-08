resource "oci_email_email_domain" "mail" {
  compartment_id = var.compartment_ocid
  name           = var.email_domain

  freeform_tags = {
    project = "oci-email-delivery-dkim"
  }
}

resource "oci_email_dkim" "selector" {
  email_domain_id = oci_email_email_domain.mail.id
  name            = var.dkim_selector
  description     = "DKIM signing selector; OCI generates and holds the key pair"

  freeform_tags = {
    project = "oci-email-delivery-dkim"
  }
}

resource "oci_email_sender" "noreply" {
  compartment_id = var.compartment_ocid
  email_address  = var.sender_address
}
