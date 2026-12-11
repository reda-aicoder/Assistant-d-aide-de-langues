from app.main import app


def test_openapi_contract_documents_real_error_envelopes():
    doc=app.openapi()
    assert sum(1 for p in doc['paths'].values() for method in p if method in ('get','post','put','delete'))==24
    errors=doc['paths']['/api/v1/sessions/{id}/messages']['post']['responses']
    for status,code in [('401','AUTH_INVALID_CREDENTIALS'),('403','AUTH_FORBIDDEN'),('404','NOT_FOUND'),('409','SESSION_ENDED'),('422','VALIDATION_ERROR'),('429','LIMIT_REACHED'),('503','AGENT_UNAVAILABLE')]:
        schema=errors[status]['content']['application/json']['schema']
        assert set(schema['required'])=={'detail','code'}
        assert schema['properties']['code']['enum']==[code]
    assert 'application/pdf' in doc['paths']['/api/v1/classes/{id}/report.pdf']['get']['responses']['200']['content']
