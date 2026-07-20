from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from starlette.middleware.sessions import SessionMiddleware

from authlib.integrations.starlette_client import OAuth

from config import *

app = FastAPI()

app.add_middleware(
    SessionMiddleware,
    secret_key=SESSION_SECRET
)

templates = Jinja2Templates(directory="templates")

oauth = OAuth()

oauth.register(

    name="keycloak",

    client_id=CLIENT_ID,

    client_secret=CLIENT_SECRET,

    server_metadata_url=f"{KEYCLOAK_SERVER}/realms/{REALM}/.well-known/openid-configuration",

    client_kwargs={
        "scope":"openid email profile"
    }

)

@app.get("/", response_class=HTMLResponse)

async def home(request: Request):

    if request.session.get("user"):

        return templates.TemplateResponse(

            "calculator.html",

            {

                "request":request,

                "user":request.session["user"]

            }

        )

    return templates.TemplateResponse(

        "home.html",

        {

            "request":request

        }

    )

@app.get("/login")

async def login(request: Request):

    redirect_uri = REDIRECT_URI

    return await oauth.keycloak.authorize_redirect(

        request,

        redirect_uri

    )

@app.get("/auth")

async def auth(request: Request):

    token = await oauth.keycloak.authorize_access_token(

        request

    )

    user = token["userinfo"]

    request.session["user"] = user["preferred_username"]

    return RedirectResponse("/")

@app.get("/logout")

async def logout(request: Request):

    request.session.clear()

    return RedirectResponse("/")