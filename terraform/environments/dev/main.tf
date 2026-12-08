module "email" {
  source           = "../../modules/email"
  compartment_ocid = var.compartment_ocid
  email_domain     = var.email_domain
  sender_address   = var.sender_address
  dkim_selector    = var.dkim_selector
}
