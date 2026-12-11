"""Document the existing REST error envelopes instead of FastAPI's default 422."""

ERRORS={401:('AUTH_INVALID_CREDENTIALS','Authentification requise'),403:('AUTH_FORBIDDEN','Accès non autorisé'),404:('NOT_FOUND','Ressource introuvable'),409:('SESSION_ENDED','Session terminée'),422:('VALIDATION_ERROR','Données invalides'),429:('LIMIT_REACHED','Limite atteinte'),503:('AGENT_UNAVAILABLE','Agent IA temporairement indisponible')}
ROUTES={
    ('post','/auth/register'):(403,422,429),('post','/auth/login'):(401,422,429),('get','/auth/me'):(401,),
    ('post','/classes'):(401,403,422),('get','/classes'):(401,),('post','/classes/join'):(401,403,404,422,429),
    ('get','/classes/{id}/students'):(401,403,404),('get','/scenarios'):(401,403,404,422),
    ('post','/scenarios'):(401,403,404,422),('put','/scenarios/{id}'):(401,403,404,422),('delete','/scenarios/{id}'):(401,403,404),
    ('post','/classes/{id}/assignments'):(401,403,404,422),('get','/classes/{id}/assignments'):(401,403,404),('get','/me/assignments'):(401,403),
    ('post','/sessions'):(401,403,404,422,429),('post','/sessions/{id}/messages'):(401,403,404,409,422,429,503),
    ('post','/sessions/{id}/help'):(401,403,404,409,429,503),('post','/sessions/{id}/translate'):(401,403,404,409,422,429,503),
    ('post','/sessions/{id}/end'):(401,403,404,503),('get','/sessions/{id}'):(401,403,404),('get','/me/sessions'):(401,403),
    ('get','/classes/{id}/dashboard'):(401,403,404),('get','/classes/{id}/report.pdf'):(401,403,404),
}

def install(app):
    original=app.openapi
    def schema():
        doc=original()
        for (method,path),statuses in ROUTES.items():
            operation=doc['paths']['/api/v1'+path][method]
            for status in statuses:
                code,example=ERRORS[status]
                response={'description':code,'content':{'application/json':{'schema':{'type':'object','required':['detail','code'],'properties':{'detail':{'type':'string'},'code':{'type':'string','enum':[code]}}},'example':{'detail':example,'code':code}}}}
                if status==429 and path in ('/auth/register','/auth/login','/classes/join','/sessions/{id}/help','/sessions/{id}/translate'):
                    response['headers']={'Retry-After':{'description':'Attente en secondes','schema':{'type':'integer'}}}
                operation['responses'][str(status)]=response
        return doc
    app.openapi=schema
