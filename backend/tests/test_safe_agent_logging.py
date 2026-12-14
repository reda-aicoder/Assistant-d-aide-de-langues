import logging
from app.safe_agent_logging import SafeAgentFilter, _FORMAT


def test_provider_error_does_not_leak_external_body():
    record=logging.LogRecord('app.agent.usage',logging.WARNING,__file__,1,
        'Plan A indisponible (%s) : tentative du Plan B %s',('private prompt token=TEST_PRIVATE','gemini'),None)
    assert SafeAgentFilter().filter(record)
    assert record.getMessage()=='event=fallback details=withheld'


def test_usage_metrics_keep_safe_labels_and_missing_tokens(monkeypatch):
    monkeypatch.setenv('GEMINI_API_KEY','TEST_PRIVATE_KEY')
    args=('generate_reply','dialogue','n8n','groq:upstream','TEST_PRIVATE_KEY',0,23,12.5,'1.1.0')
    record=logging.LogRecord('app.agent.usage',logging.INFO,__file__,1,_FORMAT,args,None)
    assert SafeAgentFilter().filter(record)
    msg=record.getMessage()
    assert 'provider=n8n' in msg and 'upstream_provider=groq:upstream' in msg
    assert 'model=redacted' in msg and 'TEST_PRIVATE_KEY' not in msg
    assert 'input_tokens=unknown_or_zero' in msg and 'output_tokens=23' in msg
    assert 'latency_ms=12' in msg and 'prompt_version=1.1.0' in msg
