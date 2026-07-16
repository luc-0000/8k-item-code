import json

def handler(event, context):
    info = {
        'type': str(type(event)),
        'len': len(event) if isinstance(event, (bytes, str)) else 'not-bytes-str',
        'repr': repr(event)[:300]
    }
    try:
        if isinstance(event, bytes):
            s = event.decode('utf-8')
            info['decoded'] = s[:200]
            body = json.loads(s)
            info['parsed'] = str(body)[:200]
    except Exception as e:
        info['parse_error'] = str(e)
    return {'statusCode': 200, 'body': json.dumps(info)}
