# -*- coding: utf-8 -*-
import logging

from . import controllers
from . import models
from . import wizard

_logger = logging.getLogger(__name__)


def _post_init_hook(env):
    """Log completion after installing school_management."""
    _logger.info("School Management module initialized successfully for database %s.", env.cr.dbname)
