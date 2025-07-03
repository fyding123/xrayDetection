from enum import Enum


class STATUS(Enum):
    # namecheap.
    DOMAIN_REGISTER_PENDING = "domain_registered_pending"
    # linode / digital ocean
    INSTANCE_READY_FROM_PROVIDER = "new_instance"  # instance created.
    # general
    READY_IN_QUEUE = "ready_in_queue"
    ONLINE = "online"
    BLOCKED = "blocked"
    BLOCKED_CONFIRMATION_PENDING = "blocked_confirmation_pending"
    PING_WEB_FAIL = "ping_web_fail"
    TERMINATED = "terminated"
    UNKNOWN = "unknown"


class LinodeRegion(Enum):
    US_EAST =       ("us-east", "us-east", "US", "Newark")
    US_CENTRAL =    ("us-central", "us-central", "US", "Dallas")
    US_WEST =       ("us-west","us-west", "US", "Fremont")
    SYD =           ("as", "ap-southeast", "AU", "Sydney")
    TOKYO =         ("as", "ap-northeast", "JP", "Tokyo")
    SGP =           ("as", "ap-sourth", "SG", "Singapore")
    IN =            ("as", "ap-west", "IN", "Mumbai")
    LON =           ("eu", "gb-lon", "UK", "London")
    FRA =           ("eu", "eu-central", "DE", "Frankfurt")
    MAD =           ("eu", "eu-mad", "ES", "Madrid")
    PAR =           ("eu", "fr-par", "FR", "Paris")
    MIL =           ("eu", "it-mil", "IT", "Milan")
    AMS =           ("eu", "nl-ams", "NL", "Amsterdam")
    STO =           ("eu", "se-sto", "SE", "Stockholm")
    TOR =           ("na", "ca-central", "CA", "Toronto")
    GRU =           ("sa", "br-gru", "BR", "Sao Paulo")
    UNKNOWN =       ("unknown", "unknown", "unknown", "unknown")

    @property
    def region(self):
        """Returns the region code, e.g., 'as'."""
        return self.value[0]

    @property
    def ln_region(self):
        """Returns the region code, e.g., 'southeast'."""
        return self.value[1]

    @property
    def country(self):
        """Returns the region country, e.g., ' USA'."""
        return self.value[2]

    @property
    def city(self):
        """Returns the region city, e.g., ' Newark'."""
        return self.value[3]


class DigitalRegion(Enum):
    US_EAST =   ("us-east", "nyc3", "US", "New York")
    US_WEST =   ("us-west", "sfo3", "US", "San Francisco")
    AMS3 =      ("eu", "ams3", "NL", "Amsterdam")
    LON =       ("eu", "lon1", "UK", "London")
    FRA =       ("eu", "fra1", "DE", "Frankfurt")
    SGP =       ("as", "sgp1", "SG", "Singaport")
    SYD =       ("as", "syd1", "AU", "Sydney")
    BLR =       ("as", "blr1", "IN", "Bangalore")
    TOR =       ("na", "tor1", "CA", "Toronto")
    UNKNOWN =   ("unknown", "unknown", "unknown", "unknown")

    @property
    def region(self):
        """Returns the region code, e.g., 'as'."""
        return self.value[0]

    @property
    def do_region(self):
        """Returns the region code, e.g., 'sgp1'."""
        return self.value[1]

    @property
    def country(self):
        """Returns the region country, e.g., ' USA'."""
        return self.value[2]

    @property
    def city(self):
        """Returns the region city, e.g., ' Newark'."""
        return self.value[3]
