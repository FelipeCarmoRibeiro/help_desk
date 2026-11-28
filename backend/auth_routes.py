from fastapi import APIRouter, Depends, HTTPException
from models import User, db, Base
from dependencies import get_sessao
from main import bcrypt_context
from schemas import LoginSchema, UsuarioSchema
from sqlalchemy.orm import Session


Base.metadata.create_all(bind=db)
auth_router = APIRouter(
    prefix="/auth", tags=["auth"]
)
#dominio.com/auth
@auth_router.get("/", summary="Página inicial", description="Retorna uma mensagem de boas-vindas")
async def home():
    return {"message": "Bem-vindo à página inicial"}

#dominio.com/auth/register
@auth_router.post("/register", summary="Cadastro de usuário", description="Realiza o cadastro de um novo usuário no sistema")
async def register(usuario_schema: UsuarioSchema, session: Session = Depends(get_sessao)):
    usuario = session.query(User).filter(User.email==usuario_schema.email).first()
    if usuario:
        raise HTTPException(status_code=400, detail="Usuário já cadastrado")
    else:
        senha_secreta = bcrypt_context.hash(usuario_schema.senha)
        novo_usuario = User(usuario_schema.nome, usuario_schema.email, senha_secreta, usuario_schema.ativo, usuario_schema.admin)
        session.add(novo_usuario)
        session.commit()
        return {"message": f"Usuário cadastrado com sucesso {usuario_schema.email}"}
    
#dominio.com/auth/login
@auth_router.post("/login", summary="Login de usuário", description="Realiza o login de um usuário existente no sistema")
async def login(login_schema: LoginSchema, session: Session = Depends(get_sessao)):
    usuario = session.query(User).filter(User.email==login_schema.email).first()
    if not usuario:
        raise HTTPException(status_code=400, detail="Usuário não encontrado")
    else:
        senha_valida = bcrypt_context.verify(login_schema.senha, usuario.senha)
        if not senha_valida:
            raise HTTPException(status_code=400, detail="Senha incorreta")
        else:
            return {"message": f"Login realizado com sucesso {login_schema.email}"}