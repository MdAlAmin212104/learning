# -*- coding: utf-8 -*-
import logging

from . import models
from . import wizard

_logger = logging.getLogger(__name__)


def _post_init_hook(env):
    """Assign contact codes to existing partners after installing contacts_pro."""
    Partner = env['res.partner'].with_context(active_test=False)
    Sequence = env['ir.sequence']
    partners = Partner.search([('contact_code', '=', False)], order='id asc')
    for partner in partners:
        code = Sequence.next_by_code('contacts_pro.partner')
        if code:
            partner.contact_code = code
    _logger.info("Contacts Pro initialized: assigned codes to %d existing partner(s).", len(partners))
