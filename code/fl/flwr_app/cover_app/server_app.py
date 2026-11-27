# Flower checks "module:attribute" statically, so the name must be assigned here (a bare re-export is not seen).
from cover_fl import deploy

server_app = deploy.server_app
