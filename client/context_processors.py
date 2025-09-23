from client.models import Client

def client_secretekey(request):
    secretekey = None
    user = getattr(request, 'user', None)
    if user and user.is_authenticated and getattr(user, 'role', None) == 'client':
        client = Client.objects.filter(email=user.email).first()
        if client:
            secretekey = client.secretekey
    return {'client_secretekey': secretekey}