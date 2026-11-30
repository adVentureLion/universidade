import os
from pymongo import MongoClient
from pymongo.errors import DuplicateKeyError, WriteError
from dotenv import load_dotenv

load_dotenv()

def get_db():
    uri = os.getenv("MONGO_URI")
    if not uri:
        raise EnvironmentError("Variável MONGO_URI ausente no .env")
    client = MongoClient(uri)
    return client[os.getenv("MONGO_DB", "universidade_nosql")]

def _proximo_id(db, colecao, campo_id):
    ultimo = db[colecao].find_one(sort=[(campo_id, -1)])
    return (ultimo[campo_id] + 1) if ultimo and campo_id in ultimo else 1



def _executar_update_dinamico(db, colecao, campo_pk, valor_pk, conversores, **campos):
    dados = {}
    for k, v in campos.items():
        if k in conversores:
            dados[k] = conversores[k](v) if v is not None else None

    if not dados:
        print(f"[AVISO] Nenhum campo válido informado para atualizar em '{colecao}'.")
        return

    res = db[colecao].update_one({campo_pk: valor_pk}, {"$set": dados})
    print(f"[UPDATE] {colecao} ({campo_pk}={valor_pk}) -> modificados: {res.modified_count} | campos: {list(dados.keys())}")



def create_usuario(db, cpf, nome, data_nasc=None, emails=None, telefones=None, login=None, senha=None):
    doc = {
        "cpf": int(cpf),
        "nome": nome,
        "data_nascimento": data_nasc,
        "email": emails,
        "telefone": telefones,
        "login": login,
        "senha": senha
    }
    db.usuario.insert_one(doc)
    print(f"[INSERT] Usuário '{nome}' (CPF: {cpf}) criado.")

def read_usuario(db, cpf=None):
    if cpf is not None:
        doc = db.usuario.find_one({"cpf": int(cpf)}, {"_id": 0})
        print(f"[READ] Usuário: {doc}")
        return doc
    docs = list(db.usuario.find({}, {"_id": 0, "cpf": 1, "nome": 1, "login": 1}))
    print(f"[READ] Total de usuários: {len(docs)}")
    return docs

def update_usuario(db, cpf, **campos):
    conversores = {
        "nome": str,
        "data_nascimento": str,
        "email": list,
        "telefone": list,
        "login": str,
        "senha": str
    }
    _executar_update_dinamico(db, "usuario", "cpf", int(cpf), conversores, **campos)

def delete_usuario(db, cpf):
    cpf = int(cpf)
    db.estudante.update_many({"cpf": cpf}, {"$set": {"cpf": None}})
    db.professor.update_many({"cpf": cpf}, {"$set": {"cpf": None}})
    res = db.usuario.delete_one({"cpf": cpf})
    print(f"[DELETE] Usuário CPF {cpf} removido (deletados: {res.deleted_count}).")



def create_curso(db, nome, turno, grau=None, campus=None, nivel=None, id_curso=None):
    if id_curso is None:
        id_curso = _proximo_id(db, "curso", "idCurso")
    doc = {
        "idCurso": int(id_curso),
        "nome": nome,
        "grau": grau,
        "turno": turno,
        "campus": campus,
        "nivel": nivel
    }
    db.curso.insert_one(doc)
    print(f"[INSERT] Curso '{nome}' (ID: {id_curso}) criado.")
    return id_curso

def read_curso(db, id_curso=None):
    if id_curso is not None:
        doc = db.curso.find_one({"idCurso": int(id_curso)}, {"_id": 0})
        print(f"[READ] Curso: {doc}")
        return doc
    docs = list(db.curso.find({}, {"_id": 0}))
    print(f"[READ] Total de cursos: {len(docs)}")
    return docs

def update_curso(db, id_curso, **campos):
    conversores = {
        "nome": str,
        "grau": str,
        "turno": str,
        "campus": str,
        "nivel": str
    }
    _executar_update_dinamico(db, "curso", "idCurso", int(id_curso), conversores, **campos)

def delete_curso(db, id_curso):
    id_curso = int(id_curso)
    db.vinculo.update_many({"curso": id_curso}, {"$set": {"curso": None}})
    res = db.curso.delete_one({"idCurso": id_curso})
    print(f"[DELETE] Curso ID {id_curso} removido (deletados: {res.deleted_count}).")



def create_estudante(db, mat_estudante, cpf, mc=None, ano_ingresso=None):
    if cpf is not None and not db.usuario.find_one({"cpf": int(cpf)}):
        raise ValueError(f"Integridade Referencial violada: CPF {cpf} não existe em 'usuario'.")

    doc = {
        "mat_estudante": mat_estudante,
        "cpf": int(cpf) if cpf is not None else None,
        "mc": float(mc) if mc is not None else None,
        "ano_ingresso": int(ano_ingresso) if ano_ingresso is not None else None
    }
    db.estudante.insert_one(doc)
    print(f"[INSERT] Estudante '{mat_estudante}' criado.")

def read_estudante(db, mat_estudante=None):
    if mat_estudante is not None:
        pipeline = [
            {"$match": {"mat_estudante": mat_estudante}},
            {"$lookup": {
                "from": "usuario",
                "localField": "cpf",
                "foreignField": "cpf",
                "as": "dados_usuario"
            }},
            {"$project": {"_id": 0, "dados_usuario._id": 0, "dados_usuario.senha": 0}}
        ]
        res = list(db.estudante.aggregate(pipeline))
        doc = res[0] if res else None
        print(f"[READ] Estudante: {doc}")
        return doc
    docs = list(db.estudante.find({}, {"_id": 0}))
    print(f"[READ] Total de estudantes: {len(docs)}")
    return docs

def update_estudante(db, mat_estudante, **campos):
    if "cpf" in campos and campos["cpf"] is not None:
        if not db.usuario.find_one({"cpf": int(campos["cpf"])}):
            raise ValueError(f"Integridade Referencial violada: CPF {campos['cpf']} não existe.")

    conversores = {
        "cpf": int,
        "mc": float,
        "ano_ingresso": int
    }
    _executar_update_dinamico(db, "estudante", "mat_estudante", mat_estudante, conversores, **campos)

def delete_estudante(db, mat_estudante):
    db.vinculo.update_many({"mat_estudante": mat_estudante}, {"$set": {"mat_estudante": None}})
    db.plano.update_many({"mat_estudante": mat_estudante}, {"$set": {"mat_estudante": None}})
    db.cursa.delete_many({"mat_estudante": mat_estudante})
    res = db.estudante.delete_one({"mat_estudante": mat_estudante})
    print(f"[DELETE] Estudante '{mat_estudante}' removido (deletados: {res.deleted_count}).")



def create_vinculo(db, mat_estudante, id_curso, data_entrada=None, status="Ativo", data_saida=None, id_vinculo=None):
    if mat_estudante is not None and not db.estudante.find_one({"mat_estudante": mat_estudante}):
        raise ValueError(f"Integridade Referencial violada: Estudante '{mat_estudante}' não existe.")
    if id_curso is not None and not db.curso.find_one({"idCurso": int(id_curso)}):
        raise ValueError(f"Integridade Referencial violada: Curso ID {id_curso} não existe.")

    if id_vinculo is None:
        id_vinculo = _proximo_id(db, "vinculo", "idVinculo")

    doc = {
        "idVinculo": int(id_vinculo),
        "mat_estudante": mat_estudante,
        "curso": int(id_curso) if id_curso is not None else None,
        "data_entrada": data_entrada,
        "status": status,
        "data_saida": data_saida
    }
    db.vinculo.insert_one(doc)
    print(f"[INSERT] Vínculo ID {id_vinculo} (Estudante {mat_estudante} <-> Curso {id_curso}) criado.")
    return id_vinculo

def read_vinculo(db, id_vinculo=None):
    if id_vinculo is not None:
        doc = db.vinculo.find_one({"idVinculo": int(id_vinculo)}, {"_id": 0})
        print(f"[READ] Vínculo: {doc}")
        return doc
    docs = list(db.vinculo.find({}, {"_id": 0}))
    print(f"[READ] Total de vínculos: {len(docs)}")
    return docs

def update_vinculo(db, id_vinculo, **campos):
    if "mat_estudante" in campos and campos["mat_estudante"] is not None:
        if not db.estudante.find_one({"mat_estudante": campos["mat_estudante"]}):
            raise ValueError(f"FK inválida: Estudante '{campos['mat_estudante']}' não existe.")
    if "curso" in campos and campos["curso"] is not None:
        if not db.curso.find_one({"idCurso": int(campos["curso"])}):
            raise ValueError(f"FK inválida: Curso {campos['curso']} não existe.")

    conversores = {
        "mat_estudante": str,
        "curso": int,
        "data_entrada": str,
        "status": str,
        "data_saida": str
    }
    _executar_update_dinamico(db, "vinculo", "idVinculo", int(id_vinculo), conversores, **campos)

def delete_vinculo(db, id_vinculo):
    res = db.vinculo.delete_one({"idVinculo": int(id_vinculo)})
    print(f"[DELETE] Vínculo ID {id_vinculo} removido (deletados: {res.deleted_count}).")



if __name__ == "__main__":
    try:
        db = get_db()
        print("Conectado ao MongoDB na AWS:", db.name)

        print("\n1. INSERÇÕES ===")
        create_usuario(db, 33344455500, "Estudante Teste Mongo", "2002-05-12", ["aluno@dcomp.ufs.br"], ["79999991111"], "alunomongo", "senha123")
        create_usuario(db, 44455566600, "Segundo Usuario Mongo", "2001-08-20", ["user2@ufs.br"], ["79988882222"], "user2mongo", "senha456")

        id_curso_1 = create_curso(db, "Ciência de Dados", "Noturno", "Bacharelado", "São Cristóvão", "Graduação")
        id_curso_2 = create_curso(db, "Engenharia de Computação", "Matutino", "Bacharelado", "São Cristóvão", "Graduação")

        create_estudante(db, "E999", 33344455500, 8.8, 2025)
        id_novo_vinculo = create_vinculo(db, "E999", id_curso_1, "2025-03-01", "Ativo", None)
        input("\n>>> Dados inseridos! Pressione ENTER para proxima etapa")

        print("\n2. LEITURAS ===")
        read_usuario(db, 33344455500)
        read_curso(db, id_curso_1)
        read_estudante(db, "E999")
        read_vinculo(db, id_novo_vinculo)
        input("\n>>> Leitura concluída! Pressione ENTER para proxima etapa")

        print("\n3. ATUALIZAÇÕES ===")
        update_usuario(
            db,
            cpf=33344455500,
            nome="Estudante Mongo Atualizado",
            data_nascimento="2002-10-25",
            email=["novo@ufs.br", "contato@dcomp.ufs.br"],
            telefone=["79977776666", "7932120000"],
            login="alunomongo_edit",
            senha="novasenha999"
        )
        update_curso(
            db,
            id_curso=id_curso_1,
            nome="Inteligência Artificial Aplicada",
            grau="Licenciatura Plena",
            turno="Vespertino",
            campus="Itabaiana",
            nivel="Mestrado"
        )
        update_estudante(
            db,
            mat_estudante="E999",
            cpf=44455566600,
            mc=9.6,
            ano_ingresso=2026
        )
        update_vinculo(
            db,
            id_vinculo=id_novo_vinculo,
            mat_estudante="E999",
            curso=id_curso_2,
            data_entrada="2026-02-15",
            status="Graduado",
            data_saida="2026-11-30"
        )

        print("\n--- Conferindo registros após o UPDATE ---")
        read_usuario(db, 33344455500)
        read_curso(db, id_curso_1)
        read_estudante(db, "E999")
        read_vinculo(db, id_novo_vinculo)
        input("\n>>> Dados atualizados! Pressione ENTER para proxima etapa")

        print("\n4. REMOÇÕES ===")
        delete_vinculo(db, id_novo_vinculo)
        delete_estudante(db, "E999")
        delete_curso(db, id_curso_1)
        delete_curso(db, id_curso_2)
        delete_usuario(db, 33344455500)
        delete_usuario(db, 44455566600)
        print("\n>>> Dados removidos! Pressione ENTER para finalizar.")

    except (DuplicateKeyError, WriteError, ValueError, EnvironmentError) as e:
        print(f"Erro de validação/banco: {e}")