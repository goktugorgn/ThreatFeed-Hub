"""Only emit the documented common subsets of the product formats."""

from ..models import TYPES

IP = ("ipv4", "ipv6")
NETWORKS = (*IP, "ipv4-cidr", "ipv6-cidr")
PRODUCTS = {
    "sophos": ("domain", "ipv4", "url"),
    "fortigate": ("domain", *IP),
    "paloalto": ("domain", *NETWORKS),
    "watchguard": ("ipv4", "ipv4-cidr"),
    "opnsense": IP,
    "pfsense": NETWORKS,
    "adguard": ("domain",),
    "pihole": ("domain",),
}
assert all(set(kinds) <= set(TYPES) for kinds in PRODUCTS.values())
