output "email_domain_id" {
  value = oci_email_email_domain.mail.id
}

output "test_surface" {
  value = {
    domain         = oci_email_email_domain.mail.name
    selector       = oci_email_dkim.selector.name
    dkim_on_domain = oci_email_dkim.selector.email_domain_id == oci_email_email_domain.mail.id
    sender         = oci_email_sender.noreply.email_address
  }
}
