# The domain sends no email. These records stop spammers from spoofing @dimaruns.nl
# (receivers reject mail that fails DMARC). It can receive email through Cloudflare Email
# Routing, which is set up in the dashboard and manages its own MX, SPF and DKIM records.
locals {
  no_email_records = {
    dmarc = { name = "_dmarc", type = "TXT", content = "\"v=DMARC1; p=reject; sp=reject; adkim=s; aspf=s\"" }
    dkim  = { name = "*._domainkey", type = "TXT", content = "\"v=DKIM1; p=\"" }
  }
}

resource "cloudflare_dns_record" "no_email" {
  for_each = local.no_email_records

  zone_id = cloudflare_zone.site.id
  name    = "${each.value.name}.${var.domain}"
  type    = each.value.type
  content = each.value.content
  ttl     = 1 # automatic
  comment = "Managed by OpenTofu: domain sends no email"
}

# Records for the site itself are created in phase 4, when the Worker is attached to the
# domain as a custom domain (Cloudflare then manages the DNS record and certificate).
