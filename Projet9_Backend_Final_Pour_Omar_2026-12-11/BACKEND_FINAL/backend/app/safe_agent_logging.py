"""Backend logging boundary. Never publish arbitrary provider response bodies.
The upstream agent is retained byte-for-byte; its warning messages may contain
provider-generated text, which is unsafe to forward to shared logs.
"""
import logging
import math
import os
import re

_LABEL = re.compile(r'[A-Za-z0-9_.:/-]{1,120}\Z')
_FORMAT = ('fn=%s role=%s provider=%s upstream_provider=%s model=%s '
           'input_tokens=%d output_tokens=%d latency_ms=%.0f prompt_version=%s')


def safe_label(value):
    value = str(value or 'unknown')
    # Provider-supplied labels must not contain credentials, URLs, query strings,
    # whitespace or control characters. The actual webhook URL is never needed.
    if not _LABEL.fullmatch(value) or '://' in value:
        return 'redacted'
    for key, secret in os.environ.items():
        if len(secret) >= 8 and any(word in key.upper() for word in
                ('KEY', 'SECRET', 'PASSWORD', 'TOKEN', 'AUTH_HEADER_VALUE', 'WEBHOOK_URL', 'DATABASE_URL')):
            if secret in value:
                return 'redacted'
    return value


class SafeAgentFilter(logging.Filter):
    def filter(self, record):
        if record.msg == _FORMAT and isinstance(record.args, tuple) and len(record.args) == 9:
            fn, role, provider, upstream, model, tin, tout, latency, version = record.args
            def count(value):
                if not isinstance(value, int) or isinstance(value, bool) or value < 0:
                    return 'unknown'
                # The current upstream adapter cannot distinguish absent vs zero.
                if provider == 'n8n' and value == 0:
                    return 'unknown_or_zero'
                return str(value)
            elapsed = str(round(latency)) if isinstance(latency,(int,float)) and math.isfinite(latency) and latency >= 0 else 'unknown'
            record.msg = ('fn=%s role=%s provider=%s upstream_provider=%s model=%s '
                          'input_tokens=%s output_tokens=%s latency_ms=%s prompt_version=%s')
            record.args = (safe_label(fn),safe_label(role),safe_label(provider),safe_label(upstream),safe_label(model),count(tin),count(tout),elapsed,safe_label(version))
        else:
            # Suppress all arbitrary provider error text, including reason/body.
            # Keep retry/fallback event classification based on static templates.
            template = str(record.msg)
            event = ('fallback' if 'Plan A' in template or 'Plan B' in template or 'fallback' in template
                     else 'retry' if 'nouvelle tentative' in template else 'provider_diagnostic')
            record.msg = 'event=%s details=withheld'
            record.args = (event,)
        record.exc_info = None
        record.exc_text = None
        record.stack_info = None
        return True


def install():
    logger = logging.getLogger('app.agent.usage')
    if not any(isinstance(f,SafeAgentFilter) for f in logger.filters):
        logger.addFilter(SafeAgentFilter())
