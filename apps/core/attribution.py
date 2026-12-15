import logging
import re
from dataclasses import dataclass, field
from urllib.parse import urlencode

logger = logging.getLogger(__name__)

CODE_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,49}$")
UTM_KEYS = ("utm_source", "utm_medium", "utm_campaign")
UTM_RE = re.compile(r"^[\w .\-+/]{1,100}$")


@dataclass
class Attribution:
    """Atribución leída de la URL o de los campos ocultos. No se guarda en cookies."""

    partner: object = None
    utm: dict = field(default_factory=dict)

    @property
    def params(self):
        data = {}
        if self.partner is not None:
            data["p"] = self.partner.code
        data.update(self.utm)
        return data

    @property
    def query(self):
        return urlencode(self.params)


def resolve(data):
    from apps.leads.models import Partner

    partner = None
    code = (data.get("p") or "").strip().lower()
    if code:
        if CODE_RE.match(code):
            partner = Partner.objects.filter(code=code).first()
        if partner is None or not partner.is_attributable:
            logger.info("Código de despacho ignorado: %r", code[:50])
            partner = None
    utm = {}
    for key in UTM_KEYS:
        value = (data.get(key) or "").strip()
        if value and UTM_RE.match(value):
            utm[key] = value
    return Attribution(partner=partner, utm=utm)
